"""Lange Aufnahmen und Audiodateien: stückweise erkennen, Text wächst mit.

Grundsätze für die Aufnahme
- Der Ton wird laufend in eine Sicherungsdatei geschrieben. Stürzt die App ab oder fällt der Strom
  aus, ist bis auf den letzten Augenblick alles da und lässt sich beim nächsten Start nachholen.
- Die Sicherungsdatei wird gelöscht, sobald der Text vollständig vorliegt. Sie bleibt nur liegen,
  wenn etwas schiefging (dann steht im Fenster, wo sie liegt).
- Ein einzelnes misslungenes Stück bricht nichts ab; die Stelle wird im Text markiert.
"""
import logging
import queue
import threading
import time
import wave
from pathlib import Path

import numpy as np
from PySide6 import QtCore
from PySide6.QtCore import Signal

from . import config, engine, korrektor, pcton, sprecher

log = logging.getLogger("diktat")


class LongJob(QtCore.QObject):
    """Ein Auftrag: Datei transkribieren oder vom Mikrofon aufnehmen, bis stop_recording() kommt."""
    part = Signal(str, float, float)      # bisheriger Text, Sekunden fertig, Gesamtdauer (-1 = offen)
    glimpse = Signal(str)                 # Vorschau auf die Äußerung, die gerade gesprochen wird (nur live)
    finished = Signal(str, float, str)    # Text, Sekunden Audio, Fehlermeldung

    def __init__(self, ctl):
        super().__init__()
        self.ctl = ctl
        self.level = 0.0
        self.running = False
        self.wav_path = None        # Sicherungsdatei der laufenden oder letzten Aufnahme
        self.kept = None            # Sicherungsdatei, die wegen eines Problems liegen blieb
        self.failed = 0             # Stücke, die nicht erkannt werden konnten
        self.speakers = 0           # erkannte Sprecher im letzten Lauf (nur mit „Sprecher trennen“)
        self.overflows = 0          # vom Audiotreiber gemeldete Aussetzer
        self._cancel = False
        self._queue = None
        self._stream = None
        self._rate = engine.RATE
        self._pc = None             # liest mit, was der PC abspielt (pcton.py), sonst None

    @property
    def hears_pc(self) -> bool:
        """Nimmt gerade auf, was der PC abspielt?"""
        return self._pc is not None

    # ----- Datei
    def start_file(self, path):
        self._begin()
        threading.Thread(target=self._run, args=(lambda: engine.decode_file(str(path)), None),
                         daemon=True).start()

    def start_recovery(self, path):
        """Liegengebliebene Sicherungsdatei nachträglich transkribieren; bei Erfolg wird sie gelöscht."""
        self._begin()
        path = Path(path)
        seconds = max(0, path.stat().st_size - 44) / 2 / engine.RATE
        threading.Thread(target=self._run, args=(lambda: (seconds, engine.recover_wav(path)), path),
                         daemon=True).start()

    # ----- Mikrofon
    def start_recording(self, pc=False):
        """Öffnet das Mikrofon; wirft bei Fehlern sofort (im Hauptthread). pc: auch aufnehmen, was der PC abspielt.
        Gibt Windows diesen Ton nicht her, läuft die Aufnahme mit dem Mikrofon allein."""
        import sounddevice as sd
        self._begin()
        self._live = True
        self._queue = queue.Queue()
        if pc:
            self._pc = pcton.Capture()
            self._pc.start()
        device = engine._device_index(self.ctl.cfg.get("microphone"))
        try:
            try:
                self._open(sd, device, engine.RATE)
            except Exception:
                self._open(sd, device, int(sd.query_devices(device, "input")["default_samplerate"]))
        except Exception:
            self.running = False
            self._pc_off()
            raise
        folder = config.DIR / config.RECORDINGS
        folder.mkdir(parents=True, exist_ok=True)
        self.wav_path = folder / time.strftime("%Y-%m-%d_%H-%M-%S.wav")
        threading.Thread(target=self._run, args=(lambda: (None, self._mic_blocks()), self.wav_path),
                         daemon=True).start()

    def _open(self, sd, device, rate):
        self._rate = rate
        self._stream = sd.InputStream(samplerate=rate, channels=1, dtype="float32", device=device,
                                      blocksize=0, callback=self._callback)
        self._stream.start()

    def _callback(self, indata, frames, t, status):
        if status:
            self.overflows += 1
        mono = indata[:, 0].copy()
        level = float(np.sqrt(np.mean(mono * mono))) if len(mono) else 0.0
        pc = self._pc
        if pc is None:
            self._queue.put(mono)
        else:                        # der Ton des PCs für genau diesen Augenblick, schon in 16 kHz
            extra = pc.take(max(1, int(len(mono) * engine.RATE / self._rate)))
            level = max(level, pc.level)
            self._queue.put((mono, extra))
        self.level = level

    def stop_recording(self):
        """Aufnahme beenden; der Rest wird noch fertig geschrieben."""
        stream, self._stream = self._stream, None
        if stream is not None:
            try:
                stream.stop()
                stream.close()
            except Exception:
                log.exception("Audiostream ließ sich nicht sauber schließen")
        self._pc_off()
        self.level = 0.0
        if self._queue is not None:
            self._queue.put(None)

    def _pc_off(self):
        pc, self._pc = self._pc, None
        if pc is not None:
            try:
                pc.stop()
            except Exception:
                log.exception("PC-Ton ließ sich nicht sauber schließen")

    def _mic_blocks(self):
        """Blöcke vom Mikrofon; schreibt nebenbei die Sicherungsdatei."""
        wav = None
        try:
            wav = wave.open(str(self.wav_path), "wb")
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(engine.RATE)
        except OSError:
            log.exception("Sicherungsdatei nicht anlegbar – Aufnahme läuft ohne Sicherung weiter")
        try:
            while True:
                block = self._queue.get()
                if block is None:
                    return
                block, extra = block if isinstance(block, tuple) else (block, None)
                if self._rate != engine.RATE:
                    n = max(1, int(len(block) * engine.RATE / self._rate))
                    block = np.interp(np.linspace(0, len(block) - 1, n), np.arange(len(block)),
                                      block).astype(np.float32)
                if extra is not None:            # Mikrofon und Ton des PCs zu einem Kanal
                    n = min(len(block), len(extra))
                    block = block.copy()
                    block[:n] += extra[:n]
                    np.clip(block, -1.0, 1.0, out=block)
                if wav is not None:
                    try:
                        wav.writeframes((np.clip(block, -1, 1) * 32767).astype(np.int16).tobytes())
                    except OSError:   # z. B. Datenträger voll: lieber weiter transkribieren als abbrechen
                        log.exception("Sicherungsdatei nicht mehr beschreibbar")
                        wav = None
                yield block
        finally:
            if wav is not None:
                try:
                    wav.close()
                except OSError:
                    log.exception("Sicherungsdatei nicht schließbar")

    # ----- gemeinsam
    def _run(self, open_source, backup):
        """open_source() -> (Dauer oder None, Blockstrom). backup: Datei, die nach Erfolg gelöscht wird."""
        text, error, done, stats = "", "", [0.0], {}
        self.speakers = 0
        if self.ctl.cfg.get("speakers") and sprecher.ready():
            try:                         # Sprecher trennen: hört den Ton mit; dazu jedes Wort mit seinem Zeitpunkt
                stats["turns"], stats["words"] = sprecher.Turns(), []
            except Exception:
                log.exception("Sprechertrennung nicht startbar")
        try:
            total, blocks = open_source()

            def on_part(so_far, secs):
                done[0] = secs
                self.part.emit(so_far, secs, total or -1.0)
            if self._live and self.ctl.cfg.get("live_preview", True):
                text = self.ctl.transcriber.transcribe_stream(blocks, on_part, lambda: self._cancel, stats,
                                                              idle=self._queue.empty, on_glimpse=self.glimpse.emit)
            else:
                text = self.ctl.transcriber.transcribe_stream(blocks, on_part, lambda: self._cancel, stats)
        except Exception as e:
            log.exception("Transkription abgebrochen")
            error = str(e) or type(e).__name__
        self.failed = stats.get("failed", 0)
        if self.overflows:
            log.warning("Audiotreiber meldete %d Aussetzer während der Aufnahme", self.overflows)
        if backup is not None:
            complete = not error and not self.failed
            if complete or self._cancel:
                # Text ist vollständig da (oder die Aufnahme wurde verworfen): Ton wird nicht mehr gebraucht
                try:
                    Path(backup).unlink(missing_ok=True)
                except OSError:
                    log.warning("Sicherungsdatei %s nicht löschbar", backup)
                    self.kept = Path(backup)
            else:
                self.kept = Path(backup)
        if text:
            cfg = {"dictionary": self.ctl.cfg.get("dictionary"), "trailing_space": False,
                   "base_dictionary": self.ctl.cfg.get("base_dictionary", True),
                   "model_choice": self.ctl.cfg.get("model_choice", "de"),
                   "vocabulary": self.ctl.cfg.get("vocabulary")}
            talk = ""
            if stats.get("turns") is not None and stats.get("words") and not self._cancel:
                try:
                    words = stats["words"]
                    labels, step = stats["turns"].finish()
                    who = sprecher.assign(words, labels, step)
                    self.speakers = len(set(who))
                    runs = []            # aufeinanderfolgende Wörter desselben Sprechers bilden einen Abschnitt
                    for (word, _), speaker in zip(words, who):
                        if runs and runs[-1][0] == speaker:
                            runs[-1][1].append(word)
                        else:
                            runs.append((speaker, [word]))
                    talk = sprecher.dialogue([engine.postprocess(" ".join(ws), cfg).strip() for _, ws in runs],
                                             [speaker for speaker, _ in runs])
                except Exception:
                    log.exception("Sprecher konnten nicht getrennt werden")
            text = talk or engine.postprocess(text, cfg)
            if korrektor.enabled(self.ctl.cfg) and not self._cancel:
                # absatzweise, damit das Sprachmodell kurze Texte bekommt und schnell antwortet
                parts = [korrektor.correct(p, self.ctl.cfg["llm"], memory=self.ctl.cfg.get("corrections"))[0] if p.strip() else p for p in text.split("\n")]
                text = "\n".join(parts)
        self.running = False
        self.finished.emit(text, done[0], "" if self._cancel and not error else error)

    def cancel(self):
        self._cancel = True
        self.stop_recording()

    def _begin(self):
        self.running, self._cancel, self._live = True, False, False
        self.wav_path = self.kept = None
        self.failed = self.overflows = 0

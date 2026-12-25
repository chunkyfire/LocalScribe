"""Eingesprochene Wörter am Klang wiederfinden.

Wer ein Wort einspricht, hinterlässt eine Klangvorlage: die Ausgabe der Hörschicht des Sprachmodells für genau
dieses Wort, gesprochen von dieser Stimme (rund zehn Rahmen). Beim Diktat wird jede Vorlage über die Hörschicht der
Äußerung geschoben (Teilfolgen-DTW, rund 0,1 ms je Vorlage). Passt sie irgendwo und steht dort etwas, das kein Wort
ergibt, tritt das eingesprochene Wort an die Stelle. Ein zusätzliches Modell braucht es nicht.

Die wichtigste Regel: Was schon Sinn ergibt, bleibt stehen. Am Klang allein sind Hypertonie und Hypotonie kaum zu
unterscheiden (Ähnlichkeit 0,81, gemessen). Ersetzt wird deshalb nie ein echtes Wort, ein Fachbegriff, eine Zahl oder
eine Einheit. Einzige Ausnahme: ein Alltagswort, das die Erkennung beim Einsprechen genau für dieses Wort geschrieben
hat („Disney“ für „Dyspnoe“), und auch das nur, wenn der Klang deutlich passt.

Aufgehoben wird die eingesprochene Aufnahme (ein vorgegebener Satz, nie ein Diktat) bei den Stimmaufnahmen des
Profils; die Vorlagen entstehen daraus beim Start neu.
"""
import json
import logging
import re
import wave
from pathlib import Path

import numpy as np

log = logging.getLogger("diktat")
SENTENCE = "Das Wort lautet {}."     # im Satz gesprochen klingt ein Wort wie im Diktat; allein gesprochen passt es schlechter
CUE = "laute"                        # nach diesem Wort beginnt die Vorlage
FOLDER = "begriffe"
LISTS = Path(__file__).with_name("einsprechen.json")  # schwere Wörter je Fachrichtung (werkzeug/einsprechen/)
MEAN = Path(__file__).with_name("klangmitte.npy")     # mittlere Ausgabe der Hörschicht, gemessen an künstlichen Stimmen
SLIP = 0.15          # Abzug, wenn ein Rahmen gedehnt oder übersprungen wird
LOW = 0.60           # so ähnlich muss der Klang sein, damit Unleserliches ersetzt wird …
SURE = 0.65          # … und so ähnlich, damit ein beim Einsprechen verhörtes Alltagswort ersetzt wird
ALIKE = 0.50         # so ähnlich muss auch die Schreibung klingen (Lautschlüssel)
SPAN = 3             # höchstens so viele geschriebene Wörter stehen für ein eingesprochenes
SHORT, LONG = 4, 40  # Länge einer Vorlage in Rahmen (je 80 ms)
_mean = None


def unit(frames):
    """Rahmen der Hörschicht vergleichbar machen: Mitte abziehen, auf Länge eins bringen."""
    global _mean
    if _mean is None:
        _mean = np.load(MEAN).astype(np.float32)
    x = np.asarray(frames, np.float32) - _mean
    return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-9)


def match(template, x):
    """Wo in x passt die Vorlage am besten? Gibt (Ähnlichkeit, erster Rahmen, letzter Rahmen) zurück."""
    sim = template @ x.T
    m, n = sim.shape
    at = np.arange(n)
    best, start = sim[0].copy(), at.copy()
    for i in range(1, m):
        step, origin = np.full((3, n), -np.inf, np.float32), np.tile(at, (3, 1))
        step[0, 1:], origin[0, 1:] = best[:-1], start[:-1]                   # beide einen Rahmen weiter
        step[1], origin[1] = best - SLIP, start                              # im Diktat schneller gesprochen
        if n > 2:
            step[2, 2:], origin[2, 2:] = best[:-2] - SLIP, start[:-2]        # langsamer gesprochen
        way = step.argmax(axis=0)
        best, start = sim[i] + step[way, at], origin[way, at]
    end = int(best.argmax())
    return float(best[end] / m), int(start[end]), end


def words(vocab, tokens, times):
    """Wortstücke zu Wörtern: [Text, erster Rahmen, erstes Wortstück, letztes + 1]."""
    out = []
    for i, (token, at) in enumerate(zip(tokens, times)):
        piece = vocab[int(token)]
        if piece.startswith(" ") or not out:
            out.append([piece.strip(), int(at), i, i + 1])
        else:
            out[-1][0] += piece
            out[-1][3] = i + 1
    return out


def spell(vocab, text):
    """Text in Wortstücke des Modells zerlegen (immer das längste passende). None, wenn ein Zeichen fehlt."""
    table = getattr(spell, "table", None)
    if table is None or spell.owner is not vocab:
        table = spell.table = {piece: number for number, piece in vocab.items()}
        spell.owner, spell.longest = vocab, max(map(len, table))
    text, out, pos = " " + text, [], 0
    while pos < len(text):
        for size in range(min(spell.longest, len(text) - pos), 0, -1):
            number = table.get(text[pos:pos + size])
            if number is not None:
                out.append(number)
                pos += size
                break
        else:
            return None
    return out


def _bare(text):
    return re.sub(r"[^\wäöüÄÖÜß -]", "", text).strip()


def _common(word):
    """Alltagswort, kein Fachbegriff?"""
    from . import fach
    low = word.lower()
    return low not in fach.load()[0] and low not in {t.lower() for t in fach._kern}


def _real(word):
    """Echtes Wort, auch eines, das nur zusammengesetzt vorkommt (Bandscheibenvorwölbung)?"""
    from . import fach, training
    return training._real(word) or fach._compound(word.lower(), fach.near()[0])


def makes_sense(text, word):
    """Ergibt das Geschriebene schon Sinn? Dann bleibt es stehen, auch wenn der Klang zu word passt."""
    from . import engine, fach
    text = _bare(text)
    if len(text) < 4 or re.search(r"\d", text):
        return True                                       # Zahlen, Zeichen und Einheiten nie anfassen
    if all(_real(p) for p in re.split(r"[\s-]+", text)):
        return True
    fixed = _bare(fach.correct(engine.apply_base(text)))  # macht die Nachbearbeitung daraus einen anderen Fachbegriff?
    return fixed.lower() not in (text.lower(), word.lower()) and all(_real(p) for p in re.split(r"[\s-]+", fixed))


class Sounds:
    """Die Klangvorlagen eines Profils. entries: [(Wort, Vorlage, {beim Einsprechen Gehörtes})]"""

    def __init__(self, entries=()):
        self.entries = list(entries)

    def __len__(self):
        return len(self.entries)

    def hits(self, x):
        found = []
        for word, template, heard in self.entries:
            if len(template) <= len(x) + SHORT:
                score, first, last = match(template, x)
                if score >= LOW:
                    found.append((score, first, last, word, heard))
        found.sort(key=lambda h: -h[0])
        out = []
        for h in found:
            if all(h[2] < o[1] or h[1] > o[2] for o in out):
                out.append(h)
        return out

    def place(self, spoken, hit):
        """Welche geschriebenen Wörter stehen an der Stelle des Treffers? (von, bis) oder None: nichts zu ersetzen."""
        from . import training
        score, first, last, word, heard = hit
        until = [w[1] for w in spoken[1:]] + [spoken[-1][1] + 8] if spoken else []
        here = [i for i, w in enumerate(spoken) if w[1] <= last and until[i] > first + 1]
        best = None
        for i in here:
            for j in here:
                if i <= j < i + max(SPAN, len(word.split()) + 1):
                    text = _bare(" ".join(spoken[k][0] for k in range(i, j + 1)))
                    alike = training._sound(text, word) if text else 0.0
                    if best is None or alike > best[0] + 0.03:
                        best = (alike, i, j, text)
        if best is None or word.lower() in best[3].lower().replace(" ", ""):
            return None
        alike, i, j, text = best
        if re.search(r"\d", text) or len(text) < 4:
            return None                                   # Zahlen und Einheiten nie anfassen
        if text.lower() in heard and score >= SURE and all(_common(p) for p in text.split()):
            return i, j
        return (i, j) if alike >= ALIKE and not makes_sense(text, word) else None

    def apply(self, vocab, tokens, times, frames):
        """Erkannte Wortstücke gegen die Vorlagen prüfen. Gibt (Wortstücke, Zeitpunkte) zurück, meist unverändert."""
        if not self.entries or not len(tokens):
            return tokens, times
        tokens, times = [int(t) for t in tokens], [int(t) for t in times]
        spoken, changes = words(vocab, tokens, times), []
        for hit in self.hits(unit(frames)):
            at = self.place(spoken, hit)
            if at is None or any(at[0] <= c[1] and c[0] <= at[1] for c in changes):
                continue
            tail = re.search(r"[.,;:!?]*$", spoken[at[1]][0]).group()
            pieces = spell(vocab, hit[3] + tail)
            if pieces:
                changes.append((*at, pieces))
        for i, j, pieces in sorted(changes, reverse=True):
            a, b = spoken[i][2], spoken[j][3]
            tokens[a:b], times[a:b] = pieces, [spoken[i][1]] * len(pieces)
        return tokens, times


def cut(vocab, tokens, times, frames, speech_end=None):
    """Aus dem gesprochenen Satz („Das Wort lautet …“) die Vorlage des Worts schneiden. None: Satz nicht erkannt."""
    spoken = words(vocab, tokens, times)
    cue = next((i for i, w in enumerate(spoken) if w[0].lower().startswith(CUE)), None)
    if cue is None or cue + 1 >= len(spoken):
        return None
    first = spoken[cue + 1][1]
    last = len(frames) if speech_end is None else min(len(frames), speech_end)
    return unit(frames)[first:last] if SHORT <= last - first <= LONG else None


# ---------- Einsprechen: Wortlisten und was davon erledigt ist ----------
def lists() -> dict:
    """Fachrichtung -> schwere Wörter, die wichtigsten zuerst."""
    if not hasattr(lists, "data"):
        lists.data = json.loads(LISTS.read_text(encoding="utf-8"))["listen"]
    return lists.data


def open_words(cfg, name) -> list:
    """Wörter der Liste, die noch nicht dran waren (eingesprochen, schon gekonnt oder übersprungen)."""
    done = set(cfg.get("say_done") or ())
    return [w for w in lists().get(name, ()) if w.lower() not in done]


def tick(cfg, word):
    done = cfg.get("say_done") or []
    if word.lower() not in done:
        cfg["say_done"] = done + [word.lower()]


def untick(cfg, words):
    gone = {w.lower() for w in words}
    cfg["say_done"] = [w for w in cfg.get("say_done") or [] if w not in gone]


def outcome(word, result) -> str:
    """Was hat das Einsprechen gebracht? "known": Das Wort ging schon. "new": gelernt, mit Wortschatz und Klangvorlage
    steht es jetzt richtig da. "open": gelernt, aber noch nicht richtig. "": Der Satz war nicht zu verstehen."""
    if isinstance(result, str) or (result["template"] is None and not result["right"]):
        return ""
    if result["right"]:
        return "known"
    now, want = (re.sub(r"[\s-]", "", t.lower()) for t in (result["now"], word))       # „Baker Zyste“ ist gelernt genug
    return "new" if now == want else "open"


# ---------- Einsprechen: aufnehmen, prüfen, aufheben ----------
def store() -> Path:
    from . import config
    return config.voice_dir() / FOLDER


def _entries() -> list:
    """Verzeichnis der eingesprochenen Wörter; je Wort zählt die letzte Aufnahme."""
    out = {}
    try:
        for line in open(store() / "index.jsonl", encoding="utf-8"):
            try:
                r = json.loads(line)
                out[r["word"].lower()] = r
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    except OSError:
        pass
    return [r for r in out.values() if (store() / r["audio"]).exists()]


def stamp() -> tuple:
    """Ändert sich, sobald ein Wort dazukommt oder wegfällt oder das Profil wechselt."""
    path = store() / "index.jsonl"
    try:
        info = path.stat()
        return str(path), info.st_mtime_ns, info.st_size
    except OSError:
        return str(path), 0, 0


def known() -> set:
    """Wörter mit Aufnahme, klein geschrieben."""
    return {r["word"].lower() for r in _entries()}


def count() -> int:
    return len(_entries())


def _speech(audio):
    """Anfang und Ende der Sprache in Samples (None: niemand spricht)."""
    from .vad import FRAME, Vad
    vad = Vad()
    loud = [i for i in range(len(audio) // FRAME) if vad(audio[i * FRAME:(i + 1) * FRAME]) >= 0.35]
    return (loud[0] * FRAME, (loud[-1] + 1) * FRAME) if len(loud) >= 5 else None


def listen(transcriber, audio, word) -> dict:
    """Den gesprochenen Satz SENTENCE mit dem Wort auswerten. Gibt zurück:
    heard: was die Erkennung bisher daraus macht, right: ob das schon stimmt, template: die Klangvorlage (None: Satz
    nicht erkannt), audio: der Ton ohne Stille am Rand, now: was die Erkennung mit Wortschatz und Vorlage schreibt."""
    from . import beam, engine, wortschatz
    audio = np.asarray(audio, np.float32)
    span = _speech(audio)
    if span is None:
        return {"heard": "", "right": False, "template": None, "audio": audio, "now": ""}
    pad = int(0.2 * engine.RATE)
    audio = audio[max(0, span[0] - pad): span[1] + pad]
    cfg = transcriber.cfg
    plain = dict(cfg, dictionary={}, commands={}, spoken_punctuation=False, trailing_space=False)
    plain.pop("snippets", None)
    with transcriber.lock:
        frames = transcriber.frames(audio)
        asr = beam._inner(transcriber.model)
        width = max(2, int(cfg.get("beam") or 8))
        before = beam.decode(asr, frames, width, beam.Bias(asr._vocab, wortschatz.terms(cfg)))[0]
        bias = beam.Bias(asr._vocab, wortschatz.terms(cfg) + [word])
        after = beam.decode(asr, frames, width, bias)[0]
    end = len(frames) - 2                                   # der Nachlauf von 0,2 s gehört nicht zum Wort
    template = cut(asr._vocab, after[0], after[1], frames, end)

    def said(tokens, times):
        spoken = words(asr._vocab, tokens, times)
        cue = next((i for i, w in enumerate(spoken) if w[0].lower().startswith(CUE)), -1)
        return " ".join(w[0] for w in spoken[cue + 1:]).strip()

    heard = said(before[0], before[1])
    shown = _bare(engine.postprocess(heard, plain)) if heard else ""
    now = after
    if template is not None:
        now = Sounds([(word, template, {_bare(heard).lower(), shown.lower()} - {""})]).apply(asr._vocab, after[0], after[1], frames)
    final = _bare(engine.postprocess(said(now[0], now[1]) or " ", dict(plain, vocabulary=list(cfg.get("vocabulary") or []) + [word])))
    return {"heard": shown, "raw": _bare(heard), "right": shown.lower() == word.lower(), "template": template, "audio": audio, "now": final}


def keep(word, result):
    """Aufnahme, Vorlage und Verhörtes aufheben. Eine frühere Aufnahme desselben Worts fällt weg."""
    from . import training
    forget([word])
    path = training.keep(result["audio"], SENTENCE.format(word), folder=store(),
                         extra={"word": word, "heard": sorted({result["heard"].lower(), result.get("raw", "").lower()} - {"", word.lower()})})
    np.save(path.with_suffix(".npy"), result["template"].astype(np.float16))


def forget(gone=None, wanted=None):
    """Aufnahmen löschen: die der Wörter in gone oder alle, die nicht in wanted stehen."""
    folder = store()
    entries = _entries()
    if not entries:
        return
    gone = {w.lower() for w in gone or ()}
    wanted = None if wanted is None else {w.lower() for w in wanted}
    left = [r for r in entries if r["word"].lower() not in gone and (wanted is None or r["word"].lower() in wanted)]
    if len(left) == len(entries):
        return
    names = {r["audio"] for r in left}
    try:
        (folder / "index.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in left), encoding="utf-8")
        for path in list(folder.glob("*.wav")):
            if path.name not in names:
                path.unlink(missing_ok=True)
                path.with_suffix(".npy").unlink(missing_ok=True)
    except OSError:
        log.exception("Eingesprochenes Wort nicht löschbar")


def load(cfg, build=None):
    """Vorlagen des gewählten Profils laden. Es zählen nur Wörter, die noch im Wortschatz stehen. Fehlt eine Vorlage
    (Profil von einem anderen Rechner, neues Sprachmodell), rechnet build(audio, word) sie aus der Aufnahme neu.
    Gibt (Sounds, Zahl der fehlenden) zurück."""
    wanted = {w.lower() for w in cfg.get("vocabulary") or []}
    out, missing = [], 0
    for r in _entries():
        if r["word"].lower() not in wanted:
            continue
        path = store() / r["audio"]
        try:
            template = np.load(path.with_suffix(".npy")).astype(np.float32)
        except (OSError, ValueError):
            if build is None:
                missing += 1
                continue
            try:
                with wave.open(str(path)) as w:
                    audio = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
                template = build(audio, r["word"])
                if template is None:
                    continue
                np.save(path.with_suffix(".npy"), template.astype(np.float16))
            except Exception:
                log.exception("Klangvorlage nicht neu berechenbar")
                continue
        out.append((r["word"], template, set(r.get("heard") or ())))
    return Sounds(out), missing

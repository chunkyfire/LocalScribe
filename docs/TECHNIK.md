# LocalScribe – Technische Dokumentation

Stand: Version 2.3.2. Für Betrieb, IT und alle, die den Code lesen oder prüfen wollen. Die Bedienung steht im
[Handbuch](LocalScribe-Handbuch.pdf), die Messwerte mit Methode in [`werkzeug/messen/ERGEBNIS.md`](../werkzeug/messen/ERGEBNIS.md).

## 1. Was die App ist

LocalScribe ist ein Diktierprogramm für Windows. Taste halten, sprechen, loslassen: Der Text steht dort, wo der
Cursor ist. Die Spracherkennung läuft vollständig auf dem Prozessor des Rechners; Ton verlässt den Rechner nicht.
Es gibt kein Installationsprogramm, keinen Dienst, keinen Treiber und keinen Bedarf an Adminrechten.

LocalScribe ist ein Dokumentationswerkzeug und kein Medizinprodukt im Sinne der Verordnung (EU) 2017/745. Es
stellt keine Diagnosen, gibt keine Therapieempfehlungen und trägt kein CE-Zeichen. Funktionen, die Modelle
vergleichen oder Texte von einem Sprachmodell bearbeiten lassen, dienen Forschung, Lehre und Benchmarking. Jeder
Text ist vor der Verwendung zu lesen.

Eine Ausnahme in der Sache ist der Bereich „Visite & Übergabe“ (`diktat/visite.py`), eine klinische
Entscheidungsunterstützung im Versuchsstadium: Ein Sprachmodell erzeugt aus einem Fall Hinweise auf Risiken und
gezielte Rückfragen, zieht also medizinische Schlüsse. In der Versorgung eingesetzt wäre das Software mit
medizinischer Zweckbestimmung (MDCG 2019-11, Regel 11, mindestens Klasse IIa). Der Bereich ist deshalb ein
**experimenteller Modus für Benchmarking**: Er soll Messwerte liefern, mit denen ein Haus entscheiden kann, ob sich
eine eigene Entwicklung unter der Inhouse-Ausnahme (Art. 5 Abs. 5 MDR, mit Qualitätsmanagement und Dokumentation)
lohnt. Bis dahin fließen seine Ausgaben in keine Behandlungsentscheidung. Für eine Pilotphase bietet sich als
Risikobegrenzung an, ihn nur Fachärztinnen und Fachärzten zu geben, die jede Ausgabe selbst beurteilen können.

## 2. Systemvoraussetzungen

| | |
|---|---|
| Betriebssystem | Windows 10 oder 11, 64 Bit |
| Prozessor | x86-64 mit AVX2; getestet auf Intel Core i7-13700KF |
| Arbeitsspeicher | rund 1,5 GB für die App mit geladenem Modell |
| Platte | 250 MB entpackt (Download 101 MB), dazu 910 MB Sprachmodell |
| Rechte | normale Benutzerrechte; geschrieben wird nur unter `%LOCALAPPDATA%\LocalScribe` |
| Netz | nur für den einmaligen Download des Sprachmodells; danach läuft alles ohne Netz |

## 3. Installation und Verteilung

Einzelner Rechner:

1. Auf <https://github.com/chunkyfire/LocalScribe/releases/latest> eines der beiden Pakete laden:
   `LocalScribe-<Version>-windows-komplett.zip` (rund 1,3 GB; Sprachmodell, Stimmmodell für die Sprechertrennung und
   Namenserkennung für den Schutz vor dem Versand liegen bei, kein Internet nötig) oder
   `LocalScribe-<Version>-windows.zip` (rund 100 MB, lädt das Sprachmodell beim ersten Start).
2. Entpacken (Rechtsklick, „Alle extrahieren“), zum Beispiel nach `Dokumente\LocalScribe`.
3. `LocalScribe.exe` starten. Die Datei ist nicht signiert; Windows SmartScreen fragt beim ersten Mal nach:
   „Weitere Informationen“, dann „Trotzdem ausführen“.
4. Das kleine Paket lädt beim ersten Start das Sprachmodell (910 MB) und zeigt dabei einen Fortschrittsbalken.
   Beim Komplettpaket entfällt das. Danach erscheint das Symbol neben der Uhr; steht dort „Bereit“, kann diktiert
   werden.

Klinikrechner, Rechner ohne Internet, Verteilung an viele Rechner: das Komplettpaket. Das Modell liegt dort im
Ordner `modelle` neben `LocalScribe.exe`; die App sucht es zuerst dort (`diktat/modelle.py`) und lädt dann nichts.
Der Programmordner darf auf einem Netzlaufwerk liegen und von mehreren Konten gestartet werden, er wird nur
gelesen. Er lässt sich kopieren oder per Softwareverteilung ausrollen.

Mehrere Personen, viele Programmordner: Die Modelle müssen nicht in jedem Ordner liegen. Die App sucht sie in
dieser Reihenfolge (`modelle.places`): `modelle` neben `LocalScribe.exe`; der in den Einstellungen angegebene
Modellordner (`model_dir`); `modelle` eine Ebene über dem Programmordner; der Datenordner; zuletzt die
Modellordner, die ein anderer Programmordner desselben Windows-Kontos schon benutzt hat. Jeder Programmordner trägt
den Ordner, in dem er ein Modell gefunden hat, dafür in `modellorte.txt` im Datenordner ein (höchstens acht; ein
gerade nicht erreichbarer Ordner wird zwei Minuten lang übersprungen). Ein Ordner `modelle` aus dem Komplettpaket,
einmal neben die Programmordner gelegt, versorgt also alle, die daneben das kleine Paket entpackt haben, und eine
zweite Kopie von LocalScribe lädt nichts noch einmal.

Die Namenserkennung für den Schutz vor dem Versand (293 MB) liegt im Komplettpaket bei. Fehlt sie und ist ein
Server außerhalb des Rechners mit eingeschaltetem Schutz eingestellt, lädt die App sie nach dem Start von selbst
(`app.shield_start`), sichtbar unten links; Prompts, die darauf warten, laufen danach weiter (`hub.shield_wait`).
Bis sie da ist, geht nichts an diesen Server.

Scheitert der Download des Modells (Proxy, Firewall), zeigt das Fenster den Grund im Klartext, dazu die Knöpfe
„Erneut versuchen“, „Komplettpaket herunterladen“ und „Protokoll öffnen“.

Aktualisieren: Unten links im Fenster steht die laufende Fassung (`Hub.update_idle`); ein Klick dort oder auf
**Nach Updates suchen** (Einstellungen, ganz unten) fragt nach, der Knopf wird zu „Update <Nummer>“, lädt auf den
nächsten Klick und heißt danach „Neu starten“. Liegt eine neuere Fassung schon im Programmordner (eingerichtet an
einem anderen Rechner am selben Ordner), erscheint „Neu starten“ ohne Nachfrage im Netz (`pflege.pending`, alle
zehn Minuten). Zwei Wege in den Einstellungen. **Nach Updates suchen**: Auf Klick fragt die App bei
`github.com` nach der neuesten Fassung (`pflege.latest`, die Weiterleitung von `…/releases/latest` nennt die Nummer).
Gibt es eine neuere, liest sie das Inhaltsverzeichnis des kleinen Pakets über HTTP-Range-Anfragen, daraus die Datei
`NEUES.txt` („Was ist neu“), vergleicht Größe und CRC-32 jeder Datei mit der laufenden Fassung, kopiert Unverändertes
von dort und lädt nur die geänderten Dateien (`pflege.fetch`); beim Entpacken prüft sie deren Prüfsummen. Von 0.15.2
auf 1.0.0 waren das 4 Dateien, rund 12 statt 112 MB. Von selbst fragt die App nur im Netz nach, wenn „Einmal am
Tag von selbst nach Updates fragen“ eingeschaltet ist (`update_check`, ab Werk aus): dann einmal je 23 Stunden,
dieselbe Anfrage wie beim Klick, ohne Meldung, wenn es nichts Neues gibt oder das Netz fehlt.
**Aus ZIP-Datei aktualisieren**: für Rechner, die GitHub nicht erreichen; die App entpackt das gewählte Paket.

Ab 1.2.0 ersetzt ein Update nichts mehr (`diktat/ort.py`, `diktat/pflege.py`):

```
LocalScribe\LocalScribe.exe          die einmal entpackte Fassung; sie startet immer
LocalScribe\aktuell.txt              Nummer der Fassung, die laufen soll
LocalScribe\fassungen\1.2.1\…       jede spätere Fassung vollständig in einem eigenen Ordner
LocalScribe\modelle, …\daten        gehören allen Fassungen
```

Beide Update-Wege legen `fassungen\<Nummer>` an, schreiben zuletzt die Markierung `.vollstaendig` hinein und danach
`aktuell.txt`. `LocalScribe.exe` im Programmordner liest beim Start `aktuell.txt`; nennt sie eine vollständige,
neuere Fassung, startet sie deren `LocalScribe.exe` und beendet sich (`ort.handover`, vor allen schweren Importen).
Verknüpfungen und Autostart zeigen deshalb immer auf die EXE im Programmordner. Folgen:

- Keine Datei, die gerade jemand benutzt, wird angefasst. Ein Update geht, während LocalScribe läuft, auf demselben
  Rechner und auf beliebig vielen anderen, die aus demselben Ordner eines gemeinsamen Laufwerks arbeiten.
- Gebraucht wird nur das Recht, im Programmordner Ordner und Dateien anzulegen; umbenannt oder gelöscht wird für das
  Update nichts. Wer das Recht nicht hat, sieht „wird zentral gepflegt“ und kann nichts ändern.
- Jede laufende App liest alle zehn Minuten `aktuell.txt` (eine kleine Datei im Programmordner, keine Netzabfrage
  nach außen). Liegt eine neuere Fassung bereit, steht im Fenster eine Leiste mit „Was ist neu“ und „Jetzt neu
  starten“, im Menü neben der Uhr „Fassung … starten“. Nichts springt auf. Ohne Klick gilt die neue Fassung ab dem
  nächsten Start, in Kliniken also meist am nächsten Morgen.
- Ältere Ordner unter `fassungen` löscht die App beim Start, wenn niemand mehr daraus arbeitet. Probe ist das
  Umbenennen des Ordners: Solange irgendwo eine `LocalScribe.exe` daraus läuft, verweigert Windows das. Erlaubt das
  Laufwerk kein Löschen, bleiben die Ordner liegen (je rund 300 MB) und können von Hand entfernt werden.
- Zurück: `aktuell.txt` löschen (dann läuft die Fassung im Programmordner) oder eine ältere, noch vorhandene Nummer
  hineinschreiben, die neuer ist als die Fassung im Programmordner.
- Zentral verteilen ohne Klick in der App: neues Paket nach `fassungen\<Nummer>` entpacken (Inhalt des Ordners
  `LocalScribe` aus der ZIP, ohne `modelle`), darin eine Datei `.vollstaendig` anlegen, die Nummer in `aktuell.txt`
  schreiben.

Wer von einer Fassung vor 1.2.0 kommt, aktualisiert einmal auf dem alten Weg (die App beendet sich, ein Skript
tauscht den Ordner); auf einem gemeinsamen Laufwerk müssen dafür einmal alle LocalScribe beenden, oder man entpackt
1.2.0 in einen neuen Ordner. Einstellungen, Verlauf und Modell im Benutzerkonto bleiben bei jedem Update erhalten.

Entfernen: Einstellungen, „LocalScribe entfernen“. Löscht die Verknüpfungen, den Autostart-Eintrag und den
Programmordner, auf Wunsch auch `%LOCALAPPDATA%\LocalScribe` und die Schlüssel in der Anmeldeinformationsverwaltung.
Von Hand: App beenden, Programmordner und `%LOCALAPPDATA%\LocalScribe` löschen. Lässt sich der Ordner nicht löschen
oder erscheint `LocalScribe.exe` auf einem Netzlaufwerk nach dem Löschen wieder, läuft das Programm noch aus diesem
Ordner: Das Fenster zu schließen beendet es nicht (es bleibt im Infobereich), und ein Server gibt eine geöffnete
Datei erst frei, wenn der Prozess endet. Beenden über das Symbol neben der Uhr oder im Task-Manager (Details,
`LocalScribe.exe`). Beobachtet auf einem
Klinik-Netzlaufwerk: Auch danach blieben die Ordner gesperrt und ließen sich erst unmittelbar nach einem Neustart des
Rechners löschen. Welcher Prozess die Dateien dort nach der Anmeldung wieder öffnete (Autostart der App, Virenscanner
oder Indexdienst), ist nicht geklärt. Abhilfe: „Mit Windows starten“ ausschalten, neu starten, gleich löschen.

Eine Fassung je Sitzung: Startet jemand LocalScribe aus einem zweiten Ordner, während es aus einem anderen läuft,
fragt die App, welche bleiben soll, und beendet auf Wunsch die andere (`winio.others`, `winio.end`). Vorher ging
still das Fenster der laufenden Fassung auf, und deren Ordner blieb gesperrt. Autostart-Eintrag und vorhandene
Verknüpfungen zieht die App beim Start auf den Ordner nach, aus dem sie läuft (`winio.follow`).

Prüfsumme: Beim Bau entsteht `dist\SHA256SUMS.txt` mit den SHA-256-Summen beider ZIP-Dateien.

## 4. Aufbau

Python 3.11, Oberfläche mit PySide6 (Qt), Spracherkennung mit ONNX Runtime auf der CPU über `onnx-asr`.
Gepackt mit PyInstaller zu einem Ordner mit `LocalScribe.exe`; `build.ps1` streicht dabei ungenutzte Qt-Teile.

| Modul | Aufgabe |
|---|---|
| `run.pyw` | Start; ein Absturz beim Start landet in `absturz.log`. Mit `--stumm-waechter` startet nur der Wächter für „Andere Töne stumm“ (Abschnitt 5) |
| `diktat/app.py` | Ablauf: Tastenkürzel, Aufnahme, Erkennung, Nachbearbeitung, Einfügen |
| `diktat/engine.py` | Mikrofon, Pausenerkennung, Laden und Aufruf des Sprachmodells, regelbasierte Nachbearbeitung |
| `diktat/beam.py` | Dekodieren mit mehreren Lesarten und Wortschatz-Bonus |
| `diktat/wortschatz.py` | Wortschatz dafür: Kernliste, Grundwortschatz, eigene Begriffe, gelernte Fachwörter |
| `diktat/alltag.py` | Grundwortschatz außerhalb der Medizin-Kernliste (`grundwortschatz.json`, 635 Begriffe): Bonus beim Dekodieren, feste Schreibweise in der Nachbearbeitung |
| `diktat/fach.py` | Fachbegriffe am Klang reparieren (Lexikon mit 39.600 Begriffen, Wirkstoffendungen) |
| `diktat/training.py` | Stimmtraining: Übungs- und Prüfsätze je Fachrichtung, Lernen aus vorgelesenen Sätzen und aus Aufnahmen mit Transkript, Wortfehler einer Messung |
| `werkzeug/lesetexte/` | Quelltexte der Übungssätze je Fachrichtung und `bauen.py`, das sie prüft, ordnet und `diktat/lesetexte.json` schreibt |
| `diktat/visite.py` | Visite & Übergabe: Fall auswerten lassen (Arztbrief-Entwurf, Sicherheitsnetz, Rückfragen), Ablage der Aufnahmen und Fälle mit Papierkorb. Seit 2.2.0 ist die Übergabe eine Auswahl auf der Seite Aufnahme (`hub.VisitPage._handover`); `visite.adopt` holt beim ersten Start die Fälle der früheren Seite Übergabe aus `visite.sqlite` nach `aufnahme.sqlite` |
| `diktat/jev.py` | Jev (TypeSafe): je Rahmen ein fester Fragesatz in einer Anfrage, Antworten als Wahrscheinlichkeiten. Notaufnahme: 17 Fragen aus WacheNG (Ersteinschätzung). Station: 17, Intensiv: 19 Fragen (Tages-Check: Lage und „heute prüfen“) |
| `diktat/sprecher.py` | Sprecher trennen: pyannote-Segmentierung und WeSpeaker-Stimmabdrücke (ONNX, CPU) |
| `diktat/vad.py` | Sprache oder Stille (Silero VAD) |
| `diktat/longform.py` | lange Aufnahmen und Tondateien stückweise |
| `diktat/modelle.py` | Sprachmodelle finden, einmal laden, Fortschritt melden |
| `diktat/llm.py`, `korrektor.py` | optionale Nachbearbeitung und Fachkorrektur über eine OpenAI-kompatible Schnittstelle |
| `diktat/schutz.py` | Namen, Daten, Orte, Nummern ersetzen, bevor Text an einen fremden Server geht |
| `diktat/handy.py` | Handy als Mikrofon: HTTPS-Seite im eigenen Netz |
| `diktat/winio.py` | Windows: globale Tasten, Einfügen, Zielfenster, Autostart |
| `diktat/nachlernen.py` | Aus Verbesserungen lernen: liest nach einem Diktat das Feld mit dem Cursor über die Bedienungshilfen von Windows und merkt sich berichtigte Wörter |
| `diktat/stille.py` | Andere Töne stumm, solange aufgenommen wird: Audiositzungen von Windows, Wächterprozess gegen Absturz |
| `diktat/hub.py`, `ui.py` | Fenster, Statusleiste, Tray-Symbol, Verlauf. Vier Seiten: Verlauf, Aufnahme, Wortschatz, Einstellungen; alle Blöcke einer Seite enden an derselben Kante, der Rollbalken steht in einem Streifen daneben (`Page.GUTTER`). `hub.Check` ist ein Ankreuzfeld, dessen Text umbricht; `tests/test_fenster.py` prüft, dass keine Seite breiter ist als ihr Fenster (1000 × 680 und 860 × 560) |
| `diktat/config.py` | Einstellungen und Ablageorte |

## 5. Vom Ton zum Text

1. **Aufnahme** mit 16 kHz mono (`sounddevice`). Der Ton liegt nur im Arbeitsspeicher.
2. **Stücke**: Die Pausenerkennung teilt an Sprechpausen (ab 0,3 Sekunden) in Stücke von höchstens 12 Sekunden.
   Auf der Seite Aufnahme kommt eine **Vorschau** dazu: Solange jemand spricht, liest die App die laufende
   Äußerung etwa jede Sekunde schnell mit (einfaches Dekodieren, `Transcriber.glimpse`) und zeigt das Ergebnis
   grau an. Der gültige Text entsteht weiter aus der ganzen Äußerung; das Endergebnis ist mit und ohne Vorschau
   dasselbe. Die Vorschau entfällt von selbst, wenn der Rechner mit dem Ton nicht nachkommt, und ist mit
   `"live_preview": false` abschaltbar.
   Beim Diktat per Taste läuft seit 2.4.0 eine **Vorarbeit** (`engine.Ahead`): Ein eigener Faden holt die Blöcke des
   Mikrofons schon während der Aufnahme, teilt sie mit derselben Pausenerkennung und erkennt jede fertige Äußerung
   sofort. Nach dem Loslassen fehlt nur noch die letzte; die Wartezeit wächst nicht mehr mit der Länge des Diktats.
   Die Pausenerkennung arbeitet unabhängig von der Blockgröße, die Stücke und damit der Text sind dieselben wie
   ohne Vorarbeit (gemessen an fünf Diktaten von 32 bis 91 Sekunden: Texte gleich, Wartezeit 0,06 bis 0,29 statt
   1,2 bis 3,4 Sekunden auf einem i7-13700KF). `finish()` vergleicht das Gehörte mit dem fertigen Ton; passt es
   nicht, scheitert ein Stück oder liefert das Mikrofon kein 16 kHz, wird wie bisher der ganze Ton nach dem
   Loslassen erkannt. Abschaltbar mit `"ahead": false`.
3. **Sprachmodell**: primeline-Parakeet (NVIDIA Parakeet TDT 0.6B, auf Deutsch nachtrainiert, CC BY 4.0) als ONNX.
   Der Encoder ist auf 8 Bit gekürzt (je Kanal, 840 MB), Decoder und Joint 69 MB.
4. **Dekodieren** (`beam.py`): Acht Lesarten laufen nebeneinander. Eine Lesart, deren entstehendes Wort der Anfang
   eines Begriffs aus dem Wortschatz ist, bekommt je Wortstück einen Bonus; er wird abgezogen, wenn am Wortende
   kein ganzer Begriff dasteht. Liefert die Suche deutlich weniger Wörter als das einfache Dekodieren, gilt das
   einfache. Abschaltbar mit `"beam": 0`.
5. **Nachbearbeitung** ohne Sprachmodell (`engine.postprocess`): persönliches Wörterbuch, Basiswörterbuch bekannter
   Fehlschreibungen, feste Schreibweise für den Grundwortschatz (`alltag.correct`), Reparatur am Klang gegen das Fachlexikon (`fach.correct`), diktierte Satzzeichen, Leerzeichen.
6. **Optional**: Fachkorrektur oder Umformulieren durch ein Sprachmodell (siehe 8). Ab Werk aus.
7. **Einfügen** über die Zwischenablage in das aktive oder das gemerkte Zielfenster; die vorherige Zwischenablage
   wird wiederhergestellt, der Eintrag ist vom Windows-Zwischenablageverlauf ausgenommen.

**Sprecher trennen** (`sprecher.py`, nur Seiten Aufnahme und Datei): Der Ton läuft parallel durch das
Segmentierungsmodell von pyannote (segmentation-3.0 als ONNX, 6 MB, im Programm enthalten): Fenster von zehn
Sekunden im Abstand von fünf, je Rahmen von 17 ms die Aussage, welche von bis zu drei Stimmen spricht. Jede
Stimme eines Fensters bekommt je drei Sekunden, die sie allein spricht, einen Stimmabdruck (WeSpeaker ResNet34,
26 MB); die kurzen Abschnitte fangen Wechsel zwischen ähnlichen Stimmen auf, die die Segmentierung überhört. Am Ende werden die Abdrücke gruppiert (immer die zwei ähnlichsten Gruppen, bis die Ähnlichkeit unter 0,42
fällt; wer unter drei Sekunden oder zwei Prozent der Redezeit bleibt, zählt nicht als eigener Sprecher) und zu einer Zeitleiste „wer spricht wann“ zusammengesetzt. Die Spracherkennung liefert für jedes Wort den
Zeitpunkt; das Wort bekommt den Sprecher der Zeitleiste. So kann der Wechsel mitten in einer Äußerung liegen. Liegt
ein Wechsel höchstens zwei Wörter neben einem Satzende, rückt er dorthin. Das
ist der Aufbau von pyannote.audio 3.1, aber ohne PyTorch. Im Speicher liegt nie mehr als ein Fenster Ton.

**Grundwortschatz (seit 2.3.1)** (`alltag.py`, `grundwortschatz.json`): 635 von Hand gewählte Begriffe außerhalb der
Medizin-Kernliste in vier Gruppen: IT und KI (178), Büro und Besprechung (115), Krankenhaus und Verwaltung (157) und
Klinik außerhalb der Kernliste (185: Notaufnahme, Chirurgie, Neurologie, Anästhesie, Psychiatrie, Radiologie), dazu
105 bekannte Fehlschreibungen. Sie wirken an drei Stellen: Beim Dekodieren bekommen sie denselben Bonus wie die
Kernliste; die Klangsuche des Fachlexikons lässt sie in Ruhe; in der Nachbearbeitung bekommen sie ihre feste
Schreibweise (Fehlschreibungen und auseinander Geschriebenes, Groß- und Kleinschreibung wie bei GitHub, und unbekannte
Wörter ab fünf Buchstaben, die genauso klingen wie genau ein Begriff). Die Liste bleibt klein: Ein großes allgemeines
Lexikon verschlechtert das Dekodieren (`ERGEBNIS.md`). Geändert wird sie nur über
`werkzeug/woerterbuch/grundwortschatz.py` und danach mit `werkzeug/messen/alltag/` gegengemessen.

**Andere Töne stumm (seit 2.3.1)** (`stille.py`, Einstellung `mute_others`, ab Werk aus): Windows führt für jedes
Programm, das Ton ausgibt, eine Audiositzung mit eigenem Stummschalter; es sind dieselben Schalter wie im
Lautstärkemixer. Beginnt eine Aufnahme (Diktat per Taste oder Seite Aufnahme), schaltet LocalScribe auf jedem
Wiedergabegerät jede Sitzung stumm, die nicht schon stumm ist und nicht zu LocalScribe gehört; Sitzungen, die während
der Aufnahme dazukommen, ebenso. Nach dem Stopp hebt es genau diese Stummschaltungen wieder auf. Die Lautstärke wird
nicht verändert, die eigenen Töne laufen weiter. Gegen Absturz und Abbruch steht jede Sitzung in `stumm.json`, bevor
sie stumm wird, und ein Wächterprozess wartet auf das Ende von LocalScribe: dieselbe `LocalScribe.exe` mit
`--stumm-waechter`, ohne Fenster, ohne Qt und ohne Sprachmodell. Er startet mit der ersten Stummschaltung, hebt nach
dem Ende von LocalScribe auf, was in der Datei steht, und endet dann. Im Task-Manager erscheint er als zweiter
Prozess `LocalScribe.exe`. Der nächste Start räumt ebenso auf. Ist ein Programm beim Aufräumen schon beendet, bleibt
sein Eintrag zwei Tage stehen und wird aufgehoben, sobald es wieder Ton ausgibt, denn Windows merkt sich die
Stummschaltung je Programm. Verwendet werden nur die Core-Audio-Schnittstellen von Windows
(`IAudioSessionManager2`, `ISimpleAudioVolume`), kein Treiber und keine Adminrechte.

Geschwindigkeit (i7-13700KF, 45 Sekunden Diktat): rund 2 Sekunden mit Wortschatz, 1,4 Sekunden ohne. Wichtig dafür
ist `session.intra_op.allow_spinning = 0` für beide ONNX-Sitzungen; sonst bremsen sich die Rechen-Threads von
Encoder und Decoder gegenseitig (vorher 6 Sekunden).

## 6. Lernen

Nichts davon verändert das Sprachmodell; gelernt wird in Wörterbuch und Wortschatz, beides in der Einstellungsdatei.

| Weg | Was gelernt wird |
|---|---|
| Diktieren | Fachwörter aus dem Lexikon, die im fertigen Text stehen, kommen in den Wortschatz (`learn_terms`) |
| Stimmtraining, Sätze vorlesen | Verhörer: „was die Erkennung schrieb“ → „was dastand“, wenn es ähnlich klingt und kein echtes Wort ist |
| Stimmtraining, Aufnahme mit Transkript | beides: Verhörer aus dem Vergleich, Fachwörter aus dem Transkript |
| Stimmtraining, eigene Texte | Fachwörter aus Briefen oder Befunden (docx, odt, txt, rtf, html) |
| Wörterbuch, Wort einsprechen und Einträge „(am Klang)“ | einzelne Begriffe von Hand |
| Aus Korrektur lernen | Verhörer aus dem berichtigten letzten Diktat |
| Verbesserungen im eingefügten Text (seit 2.3.1) | berichtigte Wörter, die ähnlich klingen wie das Erkannte (`learn_edits`): Fehlschreibung ins Wörterbuch, neuer Begriff in den Wortschatz, echtes Wort statt eines anderen als Berichtigung für die Fachkorrektur |

In den Wortschatz kommen nur einzelne Wörter, die im mitgelieferten Lexikon stehen, höchstens 4.000. Sätze und
Namen von Patienten können so nicht hineingeraten. Tondateien werden beim Lernen nur gelesen.

**Aus Verbesserungen lernen (seit 2.3.1)** (`nachlernen.py`, Einstellung `learn_edits`, ab Werk an). Nach einem
Diktat per Taste ohne Prompt liest LocalScribe das Feld, in dem der Cursor steht, über die Bedienungshilfen von
Windows (UI Automation: Textmuster, sonst Wertmuster), sucht darin den eben eingefügten Text und sieht 90 Sekunden
lang alle anderthalb Sekunden nach, ob sich diese Stelle geändert hat; das nächste Diktat beendet die Beobachtung.
Steht eine Änderung drei Sekunden still, wird sie mit dem Eingefügten verglichen. Gelernt wird nur ein Wort, das
ähnlich klingt wie das, was dastand (`training.learn`, hier strenger, weil niemand gefragt wird): Umformulieren,
Ergänzen, Löschen und bloßes Beugen lehren nichts, und mehr als vier Berichtigungen in einem Diktat gelten als
Umschreiben. Eingetragen wird in die persönlichen Einstellungen, mit gewähltem Profil ins Profil: eine
Fehlschreibung ins Wörterbuch, ein neuer Begriff in den eigenen Wortschatz, ein echtes Wort statt eines anderen als
Berichtigung für die Fachkorrektur. Eine Meldung am rechten Bildschirmrand nennt das Gelernte acht Sekunden lang;
„Rückgängig“ nimmt genau diese Einträge wieder heraus. Die Meldung nimmt nie den Fokus.

Was dabei nicht geschieht: Der gelesene Text wird nicht gespeichert, nicht protokolliert und verlässt den Rechner
nicht; er liegt nur für den Vergleich im Arbeitsspeicher, höchstens 60.000 Zeichen je Feld. Kennwortfelder und die
eigenen Fenster werden nicht gelesen. Ein Wort, das die Namenserkennung für einen Namen hält, wird nicht gelernt;
ist deren Erkennungsmodell noch nicht geladen, gelten nur die Regeln, und ein Name ohne Anrede kann durchrutschen.
Findet sich der eingefügte Text im Feld nicht wieder (Programm ohne Bedienungshilfen, sehr langes Dokument), wird
nichts beobachtet. Es entsteht keine Netzwerkverbindung. Geprüft ist das Lesen mit Word und dem Editor von
Windows (`RichEdit`); Browser, Mailprogramme und Krankenhausinformationssysteme sind nicht geprüft. Für eine
zentrale Vorgabe: `"learn_edits": false` in `config.json`.

**Übungssätze (seit 1.6.0).** `diktat/lesetexte.json` entsteht aus `werkzeug/lesetexte/*.txt`: je Fachrichtung
eine Datei, jede Zeile ein Satz in Sprechform (Zahlen als Wörter) mit einer Art davor: `A|` Ärztin oder Arzt diktiert
oder übergibt, `P|` Gespräch mit Patientin oder Patient, `O|` Organisation, `T|` Prüfsatz. `bauen.py` prüft Länge
(6 bis 30 Wörter), Satzende, Dubletten und dass kein Prüfsatz einem Übungssatz gleicht, und ordnet die Übungssätze
gierig: Der nächste Satz ist der, der die meisten neuen Lautfolgen und Fachwörter bringt, die Arten gemischt. Wer
nach zehn Minuten aufhört, hat deshalb das meiste schon abgedeckt. Enthalten sind der Grundstock (90 Sätze, etwa
9 Minuten), Notfallmedizin (284 Sätze, 32 Minuten) und Innere Medizin und Nephrologie (284 Sätze, 31 Minuten); eine
Fachrichtung wird immer nach dem Grundstock gelesen. Die 19 früheren Themen bleiben wählbar. Eine weitere
Fachrichtung ist eine weitere Textdatei.

**Messung.** Je Fachrichtung liegen 24 Prüfsätze bei, zum Grundstock 16; das Training zeigt sie nie. „Messen …“
lässt sie vorlesen und rechnet die Wortfehlerquote (`training.score`): Beide Seiten werden vorher gleich
geschrieben (`training.plain`: Zahlwörter zu Ziffern, Einheiten kurz, Satzzeichen weg), damit „zwölf Milligramm“
und „12 mg“ nicht als Fehler zählen. Das Ergebnis steht mit Datum und den bis dahin gelesenen Minuten in
`training_scores`. Die Messung lernt nichts ins Wörterbuch.

**Material für ein Nachtraining.** Das Stimmtraining hebt die vorgelesenen, erfundenen Sätze als WAV mit Text in
`training\` auf (Prüfsätze in `training\pruef\`), nie Diktate oder eingelesene Aufnahmen; seit 1.6.0 ohne
Schalter im Fenster (`training_keep`, ab Werk an). Ob ein Nachtraining des Sprachmodells auf die eigene Stimme die
Erkennung verbessert, ist an einer echten Stimme noch nicht gemessen. Das Training läuft außerhalb der App und
braucht eine Grafikkarte: `werkzeug/training/stimme.py <training-Ordner> <Arbeitsordner>` trainiert nur den kleinen
Schreibteil des Modells (69 MB) in Stufen (5, 10, 20, 40 Minuten Vorlesen), `stimme_messen.py` misst jede Stufe
über den Weg der App an den Prüfsätzen und, wenn gewünscht, an freien Diktaten. Nichts wird hochgeladen. Probelauf
mit einer künstlichen Stimme: `ERGEBNIS.md`.

**Alle Einstellungen sichern (seit 1.6.0, bis 2.3.2 „Profil sichern“).** „Alle Einstellungen sichern …“ unter
Einstellungen, Profile, schreibt eine Datei `.lsprofil`: ein
ZIP-Archiv mit `einstellungen.json` (wie die bisherige Sicherung, ohne Schlüssel und ohne Verlauf) und dem Ordner
`training\`. „Sicherung zurückholen …“ liest `.lsprofil` oder eine frühere `.json`; Stimmaufnahmen werden ergänzt,
vorhandene nicht überschrieben (`config.export`, `config.restore`). Diktate, Fälle und der Schlüssel für ein
Sprachmodell-Konto sind nicht enthalten.

**Profile (seit 1.7.0).** Für mehrere Personen an einem Programmordner, typisch ein Netzlaufwerk, aus dem viele
Rechner starten. Ein Profil ist ein Ordner `profile\<Name>` neben `LocalScribe.exe` mit `profil.json` (die
persönlichen Einstellungen, `config.PERSONAL`: Wörterbuch, Wortschatz, gelernte Wörter, Berichtigungen,
Textbausteine, Befehle, Prompts, Tasten, Satzzeichen-Schalter, Fachrichtung, Fortschritt und Messungen des
Stimmtrainings) und `training\` (Stimmaufnahmen). Seit 2.4.0 sind Profile immer da (`config.profiles_on` gilt,
sobald es einen Programmordner gibt); das Einschalten entfällt. Das erste Profil ist das Profil dieses Rechners:
Es liegt wie bisher in `config.json` im Windows-Konto, heißt wie das Konto (`config.local_name`) und lässt sich
umbenennen (`profile_label`). Weitere Profile brauchen Schreibrecht im Programmordner; das erste legt den Ordner
`profile` an. Welches Profil gilt, steht je Windows-Konto in `config.json` (`profile_name`); dort bleiben auch
die Einstellungen des Geräts (Mikrofon, Modellordner, Server, Verlauf). Geschrieben wird mit Zusammenführen (`config._merge`): Die App merkt sich den Stand beim letzten
Lesen; was nur eine Seite geändert hat, gilt, bei Wörterbuch und Listen Eintrag für Eintrag, im echten Konflikt
gewinnt der schreibende Rechner. Ist der Programmordner nicht erreichbar, gilt die Kopie unter
`profil-kopie\<Name>.json` im Datenordner des Rechners, Aufnahmen sammeln sich daneben und wandern beim nächsten
Kontakt ins Profil. Es gibt kein Passwort und keine Rollen: Zugriffsschutz ist die Windows-Anmeldung und das
Recht auf den Programmordner. Verlauf, Fälle, Protokoll und Schlüssel liegen nie im Profil.

**Profil exportieren und importieren (seit 2.4.0).** „Exportieren“ schreibt ein Profil als `.lsprofil` mit
`profil.json` (nur `config.PERSONAL`) und `training\` (`config.profile_export`); vom Gerät steht nichts darin.
„Profil importieren …“ liest die Datei (`profile_peek`) und bietet drei Wege: als neues Profil anlegen
(`profile_import_new`), nur Neues in das gewählte Profil einfügen (`profile_merge`; importierte Prompts kommen ohne
Taste und nicht angepinnt an) oder das gewählte ersetzen (`profile_replace`). Vor dem Einfügen, dem Ersetzen und
dem Löschen eines Profils (`profile_delete`) legt die App eine Sicherung im Ordner `sicherung` ab; scheitert sie,
wird nicht gelöscht.

**Einstellungen in fünf Reitern (seit 2.4.0).** Diktat (`SettingsPage`), Profile (`ProfilePage`), KI (`LlmPage`),
Prompts (`PromptPage`) und App (`AppPage`). Schalter, Tasten und Auswahlfelder schreiben sofort
(`apply_cfg`). Seiten mit Textfeldern zeigen eine Leiste „Ungespeicherte Änderungen“ (`Page.unsaved`), der Reiter
trägt so lange einen Punkt (`Tabs.mark`); nur das Sprachmodell wechselt erst mit „Übernehmen“.

## 7. Daten auf dem Rechner

Alles Eigene, auch der gelernte Wortschatz, liegt unter `%LOCALAPPDATA%\LocalScribe`, also je Windows-Konto
(nicht im Roaming-Profil, wandert also nicht durchs Firmennetz). Ausnahme auf Wunsch: Gibt es neben
`LocalScribe.exe` einen Ordner `daten`, liegt alles dort (Einstellungen, „Daten in diesem Programmordner ablegen“).
So hat jede Person mit eigenem Programmordner ihre eigene Fassung mit eigenem Wortschatz und Verlauf, auch auf einem
Sammelkonto. Das gehört nur in einen Ordner, den sonst niemand lesen kann. Der Ordner gehört allen Fassungen und bleibt
bei Updates, wo er ist. Ohne diesen Ordner gilt:
Die Daten, auch das Protokoll, bleiben im Konto, selbst wenn das Programm auf einem Netzlaufwerk liegt: Der Programmordner
wird oft von mehreren geteilt und ist häufig schreibgeschützt, Verlauf und Protokoll gehören dort nicht hin. Bei
einem Sammelkonto teilen sich alle, die es benutzen, dieselben Einstellungen und denselben Verlauf. Lässt sich
`%LOCALAPPDATA%` ausnahmsweise nicht beschreiben, weicht die App auf `%APPDATA%`, das Benutzerverzeichnis und
zuletzt `%TEMP%` aus (`config._dir`).

| Datei oder Ordner | Inhalt |
|---|---|
| `config.json` | Einstellungen, Wörterbuch, Wortschatz, Textbausteine. Keine Schlüssel. |
| `sicherung\einstellungen-….json` | Kopien von `config.json`: vor jedem Wechsel der Fassung und vor dem Zurückholen, die letzten zehn (`config.backup`). Zurückholen und in eine Datei sichern: Einstellungen, „Einstellungen sichern“. |
| `verlauf.sqlite` | Verlauf der Diktate als Text, mit einstellbarer Aufbewahrungsfrist; abschaltbar |
| `profil-kopie\` | nur mit gewähltem Profil: dessen letzte Kopie für den Fall, dass der Programmordner fehlt |
| `modelle\` | Sprachmodell, Stimmmodell für die Sprechertrennung |
| `diktat.log`, `absturz.log` | Betriebsmeldungen: Dauer, Zeichenzahl, Fehler. Kein diktierter Text. |
| `aufnahmen\` | Sicherung einer laufenden langen Aufnahme; wird gelöscht, sobald der Text fertig ist |
| `aufnahme.sqlite` | Aufnahmen der Seite Aufnahme: Transkript, Ergebnisse der Prompts und der Übergabe als Text, mit Papierkorb |
| `visite.sqlite` | bis 2.1.3 die Fälle der Seite Übergabe. 2.2.0 übernimmt sie einmal nach `aufnahme.sqlite`; die Datei bleibt liegen und trägt danach den Vermerk `uebernommen` |
| `stumm.json` | nur mit „Andere Töne stumm“: welche Programme LocalScribe gerade stumm geschaltet hat, damit das nach einem Absturz wieder aufgehoben wird. Kein Ton, kein Text. |
| `training\` | vorgelesene Übungssätze des Stimmtrainings als Ton mit Text (`index.jsonl`), Prüfsätze in `pruef\`; nie Diktate |

Der Schlüssel für ein Sprachmodell-Konto liegt in der Windows-Anmeldeinformationsverwaltung (`keyring`), nicht in
einer Datei. Ton aus Diktaten per Taste wird nie auf die Platte geschrieben.

## 8. Netzwerkverbindungen

Von sich aus baut die App genau eine Art von Verbindung auf: den einmaligen Download der Modelle. Dazu kommt die
Frage nach einer neuen Fassung: nur auf Klick, oder einmal am Tag, wenn das in den Einstellungen eingeschaltet ist.

| Ziel | Wann | Was geht hinaus |
|---|---|---|
| `github.com` (Release `modell-primeline-1`) | erster Start | nichts außer der Anfrage |
| `huggingface.co` | Ausweichquelle für das Modell; Stimmmodell beim ersten Einschalten der Sprechertrennung | nichts außer der Anfrage |
| `github.com` (Releases) | auf Klick (unten links im Fenster oder „Nach Updates suchen“) und beim Laden der geänderten Dateien; einmal am Tag nur mit `update_check` (ab Werk aus) | nichts außer der Anfrage |
| selbst eingetragener Sprachmodell-Server | nur wenn KI-Nachbearbeitung oder Fachkorrektur eingeschaltet sind oder auf der Seite Aufnahme eine Übergabe gewählt wird | der diktierte Text bzw. der Fall, nach dem Schutz aus `schutz.py` |
| selbst eingetragener Sprachmodell-Server, `/models` | auf Klick „Modelle abrufen“, nach dem Speichern eines neuen Schlüssels und nach der Wahl eines Servers, zu dem schon ein Schlüssel gespeichert ist (lokale Server und OpenRouter auch ohne); gewählt wird in der einen Liste „Anbieter“ | nichts außer der Anfrage; ein gespeicherter Schlüssel geht nur an den Server, zu dem er gehört |
| `api.noirdoc.de/v1/prices` | einmal je Programmlauf, zusammen mit der Modellliste von Noirdoc | nichts außer der Anfrage, ohne Schlüssel; daraus liest die App, welcher Anbieter ein Modell ausliefert (`llm.noirdoc_out`) |
| `openrouter.ai/api/v1/systemone` (Jev) | nur bei einer Übergabe (Seite Aufnahme) und nur, wenn OpenRouter der eingetragene Server ist | der Fall nach dem Schutz aus `schutz.py`, dazu die festen Fragen und, falls eingetragen, die Hausregeln |
| eigenes Netz, Port 8765 | nur wenn „Handy als Mikrofon“ eingeschaltet ist | nichts; das Telefon schickt Ton an den Rechner |

Telemetrie, Lizenzabfragen oder Updates ohne Klick gibt es nicht. Für eine Firewall genügt es, nach dem ersten
Start alles zu sperren.

Ist ein Sprachmodell-Server außerhalb des Rechners eingetragen, ersetzt `schutz.py` vor dem Versand Namen,
Geburts- und andere Daten, Orte, Nummern und Kontaktangaben durch Platzhalter und setzt sie in der Antwort wieder
ein. Zwei Stufen: Regeln (Daten, Nummern, Kontaktdaten, Anschriften, Namen hinter Anrede oder Titel) und ein
Erkennungsmodell für Namen, Orte und Einrichtungen (GLiNER multi PII als ONNX, 293 MB, CPU; im Komplettpaket, sonst
per Knopf geladen). Funde des Modells, die niemanden erkennbar machen, verwirft `schutz._plain` (seit 2.4.1): Pronomen
(„ich“, „mich“), „E-Mail“ ohne @, eine Telefonnummer ohne Ziffer und ein einzelnes Gattungswort als Ort oder
Einrichtung („Team“, „Stationszimmer“, „Personalabteilung“, „Radiologie“). Vorher schrieb das Sprachmodell nach einem
ersetzten „ich“ etwa „Ich schlägt vor“. **Fehlt das Erkennungsmodell, wird nichts gesendet** (`schutz.blocked`): Nachbearbeitung und
„Visite & Übergabe“ melden das, die Fachkorrektur lässt den Text unverändert. Der Schutz gilt für alle drei Wege und
lässt sich je Anbieter abschalten; für Server im eigenen Netz (localhost, private Adressen) gilt er nicht.

Gemessen (`werkzeug/messen/schutz.py`, 17 erfundene klinische Sätze mit 34 persönlichen Angaben): Regeln allein
ersetzen 20, beide Stufen zusammen alle 34; Fachbegriffe wie Parkinson und Messwerte bleiben stehen. Sechs
Alltagssätze ohne persönliche Angaben (Pronomen, Abteilungen, „E-Mail“) prüfen das Gegenteil: vor 2.4.1 ersetzte das
Modell darin 10 Wörter fälschlich, seitdem keines. Das ist eine
kleine Stichprobe. Was die Erkennung übersieht oder die Spracherkennung falsch schreibt, geht lesbar hinaus, und
auch der ersetzte Text bleibt klinischer Text über eine Person (pseudonymisiert, nicht anonym). Das senkt das Risiko,
ersetzt aber keine Vereinbarung zur Auftragsverarbeitung; ob klinischer Text an einen solchen Server gehen darf,
entscheidet der Betreiber.

**Sprachmodell im eigenen Haus:** Die Schnittstelle ist OpenAI-kompatibel. Damit lässt sich jedes lokal betriebene
Sprachmodell anschließen: auf dem eigenen Rechner oder auf einem Rechner mit Grafikkarte im Kliniknetz, zum Beispiel
über Ollama, LM Studio, llama.cpp oder vLLM. Der eigene Rechner und private IP-Adressen (10.x, 172.16–31.x, 192.168.x) gelten als lokal;
Fachkorrektur und „Visite & Übergabe“ arbeiten dann, ohne dass Text das Haus verlässt, und ohne Kosten je Anfrage.

Handy als Mikrofon: Die App öffnet einen HTTPS-Server mit eigenem Zertifikat im lokalen Netz. Zugang nur mit einem
zufälligen Schlüssel aus dem QR-Code. Ab Werk aus.

## 9. Einstellungen

`config.json`, die wichtigsten Schlüssel (alle über die Oberfläche erreichbar, außer den markierten):

| Schlüssel | Bedeutung | ab Werk |
|---|---|---|
| `hotkey_hold`, `hotkey_lock`, `hotkey_paste_last`, `hotkey_target`, `hotkey_next_field` | Tasten | Strg+Win, Leertaste, Umschalt+F7, F9, F8 |
| `model_choice` | `de` (primeline-Parakeet) oder `multi` (Parakeet v3, 25 Sprachen). Das frühere `genau` (NVIDIA Canary 1B v2) wird beim Laden zu `de` | `de` |
| `beam` (nur Datei) | Zahl der Lesarten beim Dekodieren; 0 schaltet den Wortschatz-Bonus ab | 8 |
| `learn_terms`, `learned` | Wortschatz aus Diktaten mitlernen; die gelernten Wörter | an, leer |
| `vocabulary`, `dictionary` | eigene Begriffe (im Wörterbuch als „(am Klang)“); Wörterbuch „falsch → richtig“ | leer |
| `base_dictionary` | mitgeliefertes medizinisches Wörterbuch und Lexikon anwenden | an |
| `speakers` | Sprecher trennen bei Aufnahme und Datei; bei nur einer Stimme bleibt der Text unverändert. Einstellbar unter Einstellungen, Diktat | an (mit 2.1.1 einmal überall wieder eingeschaltet) |
| `handover_frame` | zuletzt gewählter Bereich der Übergabe: `zna`, `station` oder `its` | `zna` |
| `handover_ack` | der einmalige Hinweis „Experimentell, kein Medizinprodukt“ vor der ersten Übergabe ist bestätigt (`hub.VisitPage._ack`) | aus |
| `menu_hidden` | enthält `Übergabe`, wenn die Auswahl Übergabe auf der Seite Aufnahme abgewählt ist (Einstellungen, Reiter Prompts). Abgewählte Menüpunkte aus Fassungen bis 2.4.0 zählen nicht mehr: Die Leiste zeigt seit 2.4.1 immer alle Seiten | leer |
| `spoken_punctuation` | „Punkt“, „Komma“, „neue Zeile“ als Zeichen schreiben | aus |
| `mute_others` | andere Töne am PC stumm schalten, solange aufgenommen wird (Abschnitt 5). Einstellbar unter Einstellungen, Diktat | aus |
| `ahead` | Diktat per Taste: fertige Äußerungen schon beim Sprechen erkennen (Abschnitt 5; kein Schalter im Fenster) | an |
| `learn_edits` | aus Verbesserungen im eingefügten Text lernen; liest dafür nach einem Diktat das Feld mit dem Cursor (Abschnitt 6). Einstellbar unter Einstellungen, Diktat, und im Wörterbuch | an |
| `llm`, `llm_fix` | Sprachmodell-Server und Fachkorrektur. Die Fachkorrektur nimmt bei OpenRouter und Noirdoc das schnelle Modell aus `llm.QUICK`, sonst das gewählte. Sie fragt nur an, wenn der Text ein unbekanntes Wort, eine eigene Berichtigung oder Fachsprache enthält (`korrektor.clinical`): Alltagstext wie eine Mail geht nicht hinaus und wartet nicht. Beim Start lädt `korrektor.warm` im Hintergrund Lexikon und Namenserkennung, damit das erste Diktat nicht darauf wartet. Den API-Schlüssel liest `llm.get_key` je Programmlauf einmal aus dem Schlüsselspeicher | aus |
| `llm_profiles`, `llm_models` | gespeicherte Anbieter (Name, Adresse, Modell; der Schlüssel liegt im Windows-Schlüsselspeicher) und eigene Modellnamen je Server. Die kurze Liste je Anbieter steht in `llm.PICKS`, das erste ist die Vorgabe | leer |
| `prompts` | Prompts an das Sprachmodell: Name, Anweisung, Taste, `record` (Knopf auf der Seite Aufnahme), `list` (in der Auswahlliste „Meine Prompts“; ohne Angabe alles, was kein Knopf ist) und `pin` (eigener Menüpunkt links; nach dem Stopp läuft der Prompt von selbst). Das Zeichen neben „Eigener Prompt“ formuliert eine kurze Eingabe mit `config.SPARK` und dem schnellen Modell des Anbieters aus; das Sprachmodell sieht dazu Eingabe und Anfang des Transkripts nach dem Schutz. Mitgeliefert seit 2.4.1: Glätten, E-Mail, Protokoll, Arztbrief, Visite (SOAP), Pflegebericht (bis 2.4.0 acht; Stichpunkte und Zusammenfassung gehen im Protokoll auf). Glätten, E-Mail und Protokoll (`config.SMOOTH`, `EMAIL`, `PROTOCOL`) sind am 14.12.2026 an neun erfundenen Diktaten gegen die alten Texte geprüft. Beim Wechsel auf 2.4.1 (Version 11 der Einstellungen) fasst `config._prompts_v11` nur Prompts an, die ab Werk unverändert sind: Glätten und E-Mail bekommen den neuen Text, Meeting-Protokoll wird zum Protokoll, Stichpunkte und Zusammenfassung fallen weg; mit Taste, angepinnt, als Knopf gewählt oder als `auto_prompt` eingestellt bleibt ein Prompt, auch in Profilen und Sicherungen (`PROMPTS_V10` hält die alten Texte für die früheren Umstellungen). Visite, Arztbrief und Pflegebericht sind für die Akte eines Krankenhauses geschrieben (`config.SOAP`, `LETTER`, `NURSING`): immer ein Eintrag, nur Gesagtes, genannte Verneinungen bleiben; am Ende nennen sie in Zeilen, die mit `config.NOTES` beginnen („Nicht diktiert:“, „Zusätzlich dokumentieren:“), was im Diktat gefehlt hat. `llm.split` trennt diese Hinweise ab: Die Seite Aufnahme zeigt sie unter dem Ergebnis, kopiert und eingefügt wird nur der Eintrag. Beim Wechsel auf 2.1.0 ersetzt `config._prompts_v9` die Texte ab Werk, die nie geändert wurden (Prüfsummen in `OLD_V9`); eigene Texte bleiben. Im Reiter Prompts formuliert das Zeichen neben der Anweisung Stichworte aus oder verbessert einen Prompt (`config.POLISH`, eingestelltes Modell; hinaus gehen Name und Anweisung nach dem Schutz). Beim Wechsel auf 1.7.1 kommen die zwei neuen einmal dazu; die Zeile der Aufnahme wird nur umgestellt, wenn sie noch der Vorgabe entsprach (`config._prompts_v8`) | Aufnahme zeigt Visite, Meeting-Protokoll, Arztbrief, Pflegebericht |
| `visite_prompt` | eigene Anweisung für den Rahmen Notaufnahme; leer = die mitgelieferte. Normalstation und Intensivstation haben feste Prompts (`visite.STATION`, `visite.ITS`) | leer |
| `visite_model`, `visite_jev`, `visite_rules` | Modell für Arztbrief, Visiteneintrag und Übergabe (leer: bei OpenRouter `google/gemini-3.8-flash@low`, sonst das LLM-Modell; der Zusatz `@low` geht bei OpenRouter als `reasoning.effort` hinaus, bei jedem anderen Server als `reasoning_effort`, und einmal ohne, wenn der Server die Angabe ablehnt: `llm.model_of`, `llm._ask`), Jev-Modell (leer: `~typesafe/jev-latest`), Hausregeln für Jev | leer |
| `update_check` | einmal am Tag von selbst bei GitHub nach einer neueren Fassung fragen | aus |
| `profile_name`, `profile_label` | gewähltes Profil am Programmordner (leer = das Profil dieses Rechners) und der eigene Name dieses Profils (leer = Name des Windows-Kontos) | leer |
| `training_keep` | vorgelesene Übungs- und Prüfsätze als Ton aufheben (kein Schalter im Fenster; für eine zentrale Vorgabe) | an (seit 1.6.0) |
| `field`, `training_scores` | Fachrichtung im Stimmtraining; Messungen mit Prüfsätzen (Zeitpunkt, Wortfehler, Trainingsminuten) | leer |
| `phone` | Handy als Mikrofon | aus |
| `model_dir` | eigener Ordner mit den Sprachmodellen, zum Beispiel ein Netzlaufwerk | leer |
| `live_preview` (nur Datei) | Vorschau auf die laufende Äußerung in der Aufnahme | an |
| `threads` (nur Datei) | Zahl der Rechen-Threads; 0 überlässt es der Laufzeit | 0 |

## 10. Bauen und Prüfen

Bauen: `build.ps1` (braucht `uv`, keine Adminrechte) erzeugt `dist\LocalScribe\` und den ZIP samt Prüfsumme.
Abhängigkeiten stehen in `requirements.txt`, Lizenzen in `THIRD_PARTY.md`.

Prüfen:

| | |
|---|---|
| `tests/test_neu.py` | Einheiten: Nachbearbeitung, Wörterbuch, Schutz, Wortschatz, Training, Visite, Handy-Server, Einstellungen |
| `tests/test_woerterbuch.py` | Fachlexikon: was repariert wird und was unangetastet bleiben muss |
| `tests/test_flow.py` | Ablauf mit Oberfläche: Diktat, Einfügen, Verlauf, Nachbearbeitung |
| `tests/test_download.py`, `test_long.py`, `test_llm.py`, `test_hotkey.py` | Modell-Download, lange Aufnahmen, Sprachmodell-Anbindung, Tasten |
| `tests/test_stille.py`, `test_alltag.py`, `test_lernen.py` | Stummschalten und Aufheben, auch nach hartem Abbruch; Grundwortschatz; Lernen aus Verbesserungen |
| `LocalScribe.exe --selftest <wav>` | die gepackte App erkennt eine Datei und meldet Dauer und Text |

Messwerkzeuge liegen in `werkzeug/messen` (Wortfehlerrate an eigenen Diktaten, Corti Med-Dictate, GraSCCo,
MultiMed; Sprechertrennung; Geschwindigkeit), das Werkzeug zum Kürzen des Modells in `werkzeug/modell`, der Bau
des Lexikons in `werkzeug/woerterbuch`, die Versuche zum Nachtraining in `werkzeug/training`.

## 11. Benchmark-Ergebnisse

Wortfehlerrate nach der Nachbearbeitung, ohne Sprachmodell-Korrektur. Methode, Einzelwerte und Einschränkungen in
`ERGEBNIS.md`.

| Material | LocalScribe | zum Vergleich |
|---|---|---|
| fünf eigene ärztliche Diktate (412 Wörter, ein Sprecher) | 8,3 % | Drei Cloud-Dienste für ärztliche Dokumentation: 8,3 %, 9,7 %, 9,7 %. Lokal: Whisper Large v3 Turbo Deutsch mit Wortliste 14,1 %, VibeVoice 16,3 % |
| Corti Med-Dictate, neun echte Diktate, 33 Minuten | 15,4 % mit Kernliste; 11,1 % mit dem Wortschatz aus den eigenen Texten | 16,6 % ohne Wortschatz beim Dekodieren |
| dieselben mit Fachkorrektur durch ein Sprachmodell (älterer Stand, ohne Wortschatz beim Dekodieren) | 7,5 % und 13,7 % | – |
| 60 erfundene Sätze aus Büro, Verwaltung, IT und Klinik, vier künstliche Stimmen (seit 2.3.1) | 7,1 % mit Grundwortschatz | 12,5 % ohne |

| Weitere Größen | Wert |
|---|---|
| Rechenzeit für 45 s Diktat (i7-13700KF, nur Prozessor) | 2,0 s mit Wortschatz, 1,4 s ohne |
| allererster Start mit Modell-Download (910 MB) | 61 s; jeder weitere Start 2 s |
| Sprechertrennung | 92,7 % richtig zugeordnete Sprechzeit bei Interviews (Sprecherzahl richtig bei 8 von 10), 81,3 % am Telefon (10 von 12); nicht erkannte Sprache zählt als falsch. Bisheriges Verfahren: 88,6 % (5 von 10) und 75,4 % (8 von 12). Deutsches Gespräch aus zwei ähnlichen Stimmen ohne Pause zwischen den Redebeiträgen: 94 % der Wörter beim richtigen Sprecher, mit 0,15 s Pause 100 % |
| Arbeitsspeicher im Betrieb | rund 1,4 GB |

Modellgröße: Der Encoder mit 8 Bit je Kanal hat 841 MB. Geprüft und verworfen sind die verbreitete Fassung mit
654 MB (eigene Diktate 18,0 % statt 14,3 % vor dem Wörterbuch-Ausbau) und eine 4-Bit-Fassung der Matrizen mit
655 MB (eigene Diktate 10,0 % statt 9,0 %, Corti 17,4 % statt 16,6 %, dazu 1,8-mal so lange Rechenzeit).

## 12. Bekannte Grenzen

- Der Wortschatz-Bonus hilft nur für Wörter, die im Wortschatz stehen. Am ersten Tag ist das die Kernliste.
- Aus Verbesserungen lernt LocalScribe nur in Programmen, die ihren Text den Bedienungshilfen von Windows zeigen.
  Geprüft sind Word und der Editor von Windows.
- Abkürzungen aus einzelnen Buchstaben (GOÄ, NIHSS) und gleich klingende echte Wörter erkennt auch der
  Grundwortschatz schlecht.
- Die Programmdatei ist nicht signiert; SmartScreen warnt beim ersten Start.
- Nur Windows. Keine Anbindung an ein Krankenhausinformationssystem; der Text wird wie getippt eingefügt.
- Dialekt, laute Umgebung und mehrere gleichzeitig Sprechende sind nicht gemessen.
- Ein Nachtraining des Sprachmodells auf die eigene Stimme ist nicht eingebaut und nicht gemessen; die App kann nur
  das Material dafür sammeln. Versuche mit künstlichen Stimmen brachten an echten Stimmen keinen Gewinn.
- „Visite & Übergabe“ ist so gut wie die Modelle dahinter. Die Ausgaben sind ungeprüfte Entwürfe, die Werte von Jev
  Wahrscheinlichkeiten ohne Begründung. Gemessen an erfundenen Fällen: Jev antwortet in 0,4 bis 4 Sekunden, der
  Arztbrief mit dem Standardmodell (Gemini 3.8 Flash, wenig Nachdenken) braucht 10 bis 24 Sekunden. Die Fragesätze für
  Station und Intensiv sind an sechs erfundenen Fällen auf Plausibilität angesehen, nicht ausgewertet. Eine Auswertung
  der Treffsicherheit gibt es nicht.
- Echte Wörter, die das Sprachmodell für einen Fachbegriff setzt („Disney“ für „Dyspnoe“ bei einem Sprecher), fängt die
  Klangsuche nicht, weil es das Wort gibt. `fach.MISHEARD` ersetzt solche Wörter nur im klinischen Satz; aufgenommen
  ist bisher dieses eine beobachtete Paar. An den neun Diktaten echter Sprecher (Corti) wurde „Dyspnoe“ richtig erkannt.
- Die Seite für das Handy als Mikrofon ist bisher nur mit simuliertem Mikrofon geprüft.

## 13. Lizenz

GPL-3.0-or-later. Sprachmodell primeline-Parakeet (CC BY 4.0), Stimmmodell WeSpeaker (CC BY 4.0), Silero VAD (MIT);
alle Bestandteile in `THIRD_PARTY.md`.

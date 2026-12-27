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

Datei des Hauses: Liegt neben `LocalScribe.exe` eine Datei `haus.json`, gelten ihre Einträge für alle, die das
Programm aus diesem Ordner starten, zusätzlich zu den eigenen (`diktat/haus.py`). So trägt nicht jede Person die
Namen der Stationen, die Präparate der Hausliste und die üblichen Formulierungen selbst ein. Die Datei legt nichts
fest und sperrt nichts; ohne sie verhält sich die App wie immer. Ein Beispiel liegt unter `docs/haus.beispiel.json`.

| Eintrag | Wirkung |
|---|---|
| `wortschatz` | Liste von Wörtern, die die Erkennung bevorzugt (Abschnitt 6). Es zählen höchstens 1000: Der Wortschatz hilft nur mit Wörtern, die im Haus wirklich diktiert werden. |
| `woerterbuch` | Paare „erkannt wird“ und „ersetzen durch“. |
| `textbausteine` | Paare aus Stichwort und Text. |

Bei gleichem Eintrag zählt der eigene. Gelesen wird die Datei einmal beim Start. Anderes in der Datei wird
übergangen. Lässt sie sich nicht lesen oder ist sie kein gültiges JSON, gilt sie nicht, und die Seite Wörterbuch
sagt es in einem Satz mit der Zeile des Fehlers. Die Seiten Wörterbuch und Textbausteine nennen, wie viele Einträge
vom Haus dazukommen; die eigenen Tabellen zeigen nur Eigenes.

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
| `diktat/klang.py` | Eingesprochene Wörter: Klangvorlagen anlegen und im Diktat wiederfinden |
| `diktat/wortschatz.py` | Wortschatz dafür: Kernliste, Grundwortschatz, eigene Begriffe, gelernte Fachwörter |
| `diktat/alltag.py` | Grundwortschatz außerhalb der Medizin-Kernliste (`grundwortschatz.json`, 635 Begriffe): Bonus beim Dekodieren, feste Schreibweise in der Nachbearbeitung |
| `diktat/fach.py` | Fachbegriffe am Klang reparieren (Lexikon mit 38.700 Begriffen, Wirkstoffendungen) |
| `diktat/training.py` | Stimmtraining: Übungs- und Prüfsätze je Fachrichtung, Lernen aus vorgelesenen Sätzen und aus Aufnahmen mit Transkript, Wortfehler einer Messung |
| `werkzeug/einsprechen/` | Kandidaten, Messung und Bau der Wortlisten für die Seite Einsprechen (`diktat/einsprechen.json`) |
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
| `diktat/stille.py` | Andere Töne stumm, solange diktiert wird: Audiositzungen von Windows, Wächterprozess gegen Absturz |
| `diktat/pcton.py` | Aufnahme: mitlesen, was der PC abspielt, und unter den Ton des Mikrofons legen (Abschnitt 5) |
| `diktat/hub.py`, `ui.py` | Fenster, Statusleiste, Tray-Symbol, Verlauf. Vier Seiten: Verlauf, Aufnahme, Wortschatz, Einstellungen; alle Blöcke einer Seite enden an derselben Kante, der Rollbalken steht in einem Streifen daneben (`Page.GUTTER`). `hub.Check` ist ein Ankreuzfeld, dessen Text umbricht; `tests/test_fenster.py` prüft, dass keine Seite breiter ist als ihr Fenster (1000 × 680 und 860 × 560) |
| `diktat/config.py` | Einstellungen und Ablageorte |
| `diktat/haus.py` | Datei des Hauses: Wortschatz, Wörterbuch und Textbausteine für alle (Abschnitt 3) |

## 5. Vom Ton zum Text

1. **Aufnahme** mit 16 kHz mono (`sounddevice`). Der Ton liegt nur im Arbeitsspeicher.
2. **Stücke**: Die Pausenerkennung (`engine.Segmenter`) teilt an Sprechpausen (ab 0,3 Sekunden) in Äußerungen von
   höchstens 12 Sekunden. Seit 2.7.0 hört das deutsche Modell sie nicht mehr einzeln, sondern als **Abschnitt**
   (`engine.Sections`): zusammenhängender Ton bis 20 Sekunden samt den kurzen Pausen darin; nach zwei Sekunden Pause
   beginnt ein neuer. So kennt das Modell den Satz davor und verhört sich seltener. Beim Diktat per Taste endet ein
   Abschnitt schon an der ersten Sprechpause nach acht Sekunden: Je weniger beim Loslassen noch offen ist, desto früher
   steht der Text da. Schafft der Rechner 20 Sekunden Ton in höchstens einer Sekunde (`Transcriber.pace`, gemessen beim
   Erkennen), gelten auch dort die vollen 20 Sekunden, wie immer auf der Seite Aufnahme und bei Dateien. Der Preis: In längerem Ton lässt das Modell
   mitunter einen Satz weg oder erfindet am Schluss ein Ende. Deshalb folgt ein **Abgleich** (`Transcriber.section`,
   `engine.mend`): Die letzte Äußerung jedes Abschnitts und jede, in der länger als 0,7 Sekunden kein Wortstück steht,
   wird einzeln nachgehört. Fehlen im Abschnitt mindestens zwei Wörter, gilt die einzelne Erkennung; am Schluss kommt aus
   ihr auch, was nach dem letzten gemeinsamen Wort steht, wenn sich beide um zwei Wörter unterscheiden. Messung:
   `werkzeug/messen/ERGEBNIS.md`. Abschaltbar mit `"sections": false`; das mehrsprachige Modell hört weiter jede
   Äußerung für sich.
   Auf der Seite Aufnahme kommt eine **Vorschau** dazu: Solange jemand spricht, liest die App den offenen
   Abschnitt etwa jede Sekunde schnell mit (einfaches Dekodieren, `Transcriber.glimpse`) und zeigt das Ergebnis
   grau an. Der gültige Text entsteht weiter aus dem ganzen Abschnitt; das Endergebnis ist mit und ohne Vorschau
   dasselbe. Die Vorschau entfällt von selbst, wenn der Rechner mit dem Ton nicht nachkommt, und ist mit
   `"live_preview": false` abschaltbar.
   Beim Diktat per Taste läuft seit 2.4.0 eine **Vorarbeit** (`engine.Ahead`): Ein eigener Faden holt die Blöcke des
   Mikrofons schon während der Aufnahme, teilt sie mit derselben Pausenerkennung und erkennt jeden fertigen Abschnitt
   sofort. Nach dem Loslassen fehlt nur noch der letzte; die Wartezeit wächst nicht mehr mit der Länge des Diktats.
   Die Pausenerkennung arbeitet unabhängig von der Blockgröße, die Abschnitte und damit der Text sind dieselben wie
   ohne Vorarbeit. Wartezeit nach dem Loslassen im Median: auf einem i7-13700KF 0,7 Sekunden (bis 2.6.1 0,2), in 9 von
   10 Fällen unter 1,3; mit nur zwei Rechenfäden und kürzeren Abschnitten rund 1,1 (bis 2.6.1 rund 1,0), in 9 von 10
   Fällen unter 2,1. `finish()` vergleicht das Gehörte mit dem fertigen Ton; passt es
   nicht, scheitert ein Stück oder liefert das Mikrofon kein 16 kHz, wird wie bisher der ganze Ton nach dem
   Loslassen erkannt. Abschaltbar mit `"ahead": false`.
   Die Tonbibliothek liest die Geräte nur einmal beim Start ein. LocalScribe fragt deshalb vor jeder Aufnahme bei
   Windows nach, was angesteckt ist (0,2 ms), und liest die Liste neu ein, wenn sich etwas geändert hat (25 ms,
   `engine.refresh_devices`): Ein Mikrofon, das später angesteckt oder in eine Dockingstation gestellt wird, gilt ab
   dem nächsten Diktat. Fehlt das gewählte Mikrofon, nimmt das Standardgerät auf, und die App sagt es: beim Diktat per
   Taste einmal, auf der Seite Aufnahme bei jeder Aufnahme.
3. **Sprachmodell**: primeline-Parakeet (NVIDIA Parakeet TDT 0.6B, auf Deutsch nachtrainiert, CC BY 4.0) als ONNX.
   Der Encoder ist auf 8 Bit gekürzt (je Kanal, 840 MB), Decoder und Joint 69 MB.
4. **Dekodieren** (`beam.py`): Acht Lesarten laufen nebeneinander. Eine Lesart, deren entstehendes Wort der Anfang
   eines Begriffs aus dem Wortschatz ist, bekommt je Wortstück einen Bonus; er wird abgezogen, wenn am Wortende
   kein ganzer Begriff dasteht. Liefert die Suche deutlich weniger Wörter als das einfache Dekodieren, gilt das
   einfache. Abschaltbar mit `"beam": 0`.
5. **Nachbearbeitung** ohne Sprachmodell (`engine.postprocess`): persönliches Wörterbuch, Basiswörterbuch bekannter
   Fehlschreibungen, feste Schreibweise für den Grundwortschatz (`alltag.correct`), Reparatur am Klang gegen das Fachlexikon (`fach.correct`), diktierte Satzzeichen, Leerzeichen.
   Eigene Begriffe gelten dabei schon ab vier Buchstaben (Riba wird RIVA). Echte Wörter dieser Länge sind ausgenommen
   (`kurz` in `fachlexikon.json`): Aus „Akte“ wird nie ein eingetragenes „Akne“, aus „Herz“ nie „Hertz“.
6. **Optional**: Fachkorrektur oder Umformulieren durch ein Sprachmodell (siehe 8). Ab Werk aus.
7. **Einfügen** über die Zwischenablage in das aktive oder das gemerkte Zielfenster; die vorherige Zwischenablage
   wird wiederhergestellt, der Eintrag ist vom Windows-Zwischenablageverlauf ausgenommen.

**Sprecher trennen** (`sprecher.py`, nur Seiten Aufnahme und Datei): Der Ton läuft parallel durch das
Segmentierungsmodell von pyannote (segmentation-3.0 als ONNX, 6 MB, im Programm enthalten): Fenster von zehn
Sekunden im Abstand von fünf, je Rahmen von 17 ms die Aussage, welche von bis zu drei Stimmen spricht. Jede
Stimme eines Fensters bekommt je drei Sekunden, die sie allein spricht, einen Stimmabdruck (WeSpeaker ResNet34,
26 MB); die kurzen Abschnitte fangen Wechsel zwischen ähnlichen Stimmen auf, die die Segmentierung überhört. Am Ende werden die Abdrücke
gruppiert: erst grob nach Ähnlichkeit, dann entscheidet VBx (Variationsverfahren mit dem PLDA-Modell aus pyannote
community-1, `stimmen.npz`, 0,2 MB), wie viele Sprecher es sind. Das Modell weiß, wie stark der Abdruck einer Stimme
durch Mikrofon, Lautstärke und Raum schwankt. Gruppen, deren Mitten sich auf 0,70 ähneln (Kosinus), gelten als dieselbe Stimme;
wer unter drei Sekunden oder zwei Prozent der Redezeit bleibt, zählt nicht als eigener Sprecher. Für eine Stunde
dauert das unter einer Sekunde. Daraus entsteht eine Zeitleiste „wer spricht wann“. Die Spracherkennung liefert für jedes Wort den
Zeitpunkt; das Wort bekommt den Sprecher der Zeitleiste. So kann der Wechsel mitten in einer Äußerung liegen. Liegt
ein Wechsel höchstens zwei Wörter neben einem Satzende, rückt er dorthin. Das
ist der Aufbau von pyannote.audio (community-1), aber ohne PyTorch. Im Speicher liegt nie mehr als ein Fenster Ton.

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
Lautstärkemixer. Beginnt ein Diktat per Taste, schaltet LocalScribe auf jedem
Wiedergabegerät jede Sitzung stumm, die nicht schon stumm ist und nicht zu LocalScribe gehört; Sitzungen, die während
des Diktats dazukommen, ebenso. Die Seite Aufnahme schaltet nichts stumm, weil sie mit aufnimmt, was der PC abspielt. Nach dem Stopp hebt es genau diese Stummschaltungen wieder auf. Die Lautstärke wird
nicht verändert, die eigenen Töne laufen weiter. Gegen Absturz und Abbruch steht jede Sitzung in `stumm.json`, bevor
sie stumm wird, und ein Wächterprozess wartet auf das Ende von LocalScribe: dieselbe `LocalScribe.exe` mit
`--stumm-waechter`, ohne Fenster, ohne Qt und ohne Sprachmodell. Er startet mit der ersten Stummschaltung, hebt nach
dem Ende von LocalScribe auf, was in der Datei steht, und endet dann. Im Task-Manager erscheint er als zweiter
Prozess `LocalScribe.exe`. Der nächste Start räumt ebenso auf. Ist ein Programm beim Aufräumen schon beendet, bleibt
sein Eintrag zwei Tage stehen und wird aufgehoben, sobald es wieder Ton ausgibt, denn Windows merkt sich die
Stummschaltung je Programm; LocalScribe sieht danach selbst wieder nach, erst alle 3, später alle 20 Sekunden.
Läuft auf der Seite Aufnahme eine Aufnahme, schaltet auch ein Diktat per Taste nichts stumm. Verwendet werden nur die Core-Audio-Schnittstellen von Windows
(`IAudioSessionManager2`, `ISimpleAudioVolume`), kein Treiber und keine Adminrechte.

**Die Aufnahme hört auch, was der PC abspielt** (`pcton.py`): Das Mikrofon hört nur, wer im Raum spricht; in einer
Videokonferenz oder einem Telefonat über den Rechner kommen die anderen aus Lautsprecher oder Kopfhörer. Auf der
Seite Aufnahme liest LocalScribe deshalb immer mit, was das Standardgerät und das Standard-Kommunikationsgerät von
Windows gerade abspielen (WASAPI im Loopback-Betrieb, `IAudioClient` und `IAudioCaptureClient` über `ctypes`; kein
Treiber, keine Adminrechte, keine weitere Bibliothek). Einen Schalter dafür gibt es im Fenster nicht.
Ein eigener Faden holt die Pakete alle 10 ms, macht daraus einen Kanal (vorn links und rechts, dazu die Mitte, wenn
es sie gibt) und bringt ihn auf 16 kHz (`Resample`: Mittelwert über die Dauer jedes Ausgangswerts, Positionen in
ganzen Zahlen). Entnommen wird der Ton im Tonfaden des Mikrofons, für genau die Zeit, die dessen Block dauert
(`Capture.take`), und zu dessen Ton addiert; so passen beide zeitlich zusammen, auch wenn die Erkennung hinterherhinkt.
Ein Vorrat von 120 ms gleicht aus, dass beide Seiten in Schüben liefern. Läuft die Uhr des Wiedergabegeräts schneller
als die des Mikrofons, wird der Ton um 2 % schneller entnommen, bis der Vorrat wieder klein ist; verworfen wird
nichts. Spielt der PC nichts ab, liefert Windows nichts, und es kommt Stille dazu. Ein Wechsel des Standardgeräts
(Kopfhörer eingesteckt) wird nach spätestens zwei Sekunden bemerkt. Gibt Windows den Ton nicht her (kein
Wiedergabegerät, Fernsitzung ohne Ton), läuft die Aufnahme ohne Meldung mit dem Mikrofon allein; der Grund steht im
Protokoll, und der Faden sieht jede Sekunde wieder nach. Die Aufnahme wartet beim Start nicht auf den Faden. Danach
läuft alles wie bei jeder Aufnahme: Text läuft mit, Sprecher werden getrennt, die Sicherungsdatei wird nach dem
Schreiben gelöscht. „Andere Töne stumm“ greift auf der Seite Aufnahme nicht, sonst wäre auch die Besprechung stumm.
Geprüft auf einem Rechner mit einem 5.1-Gerät bei 48 kHz: Von sechs Sekunden laufender Wiedergabe kamen 5,99 Sekunden
Ton an, ohne Lücke, und der Vorrat blieb bei rund 110 ms. Was ein mithörendes Mikrofon ohne Kopfhörer kostet, steht in
Abschnitt 12.

Gespräche aufnehmen: LocalScribe nimmt auf, was man ihm zu hören gibt. Das Einverständnis der Beteiligten holt die
Person ein, die aufnimmt; wer das nichtöffentlich gesprochene Wort eines anderen unbefugt aufnimmt, macht sich in
Deutschland strafbar (§ 201 StGB).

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
| Wörterbuch, Einträge „(am Klang)“ | einzelne Begriffe von Hand |
| Einsprechen, schwere oder eigene Wörter | Begriff in den Wortschatz, dazu seine Klangvorlage aus dem vorgelesenen Satz |
| Aus Korrektur lernen | Verhörer aus dem berichtigten letzten Diktat |
| Verbesserungen im eingefügten Text (seit 2.3.1) | berichtigte Wörter, die ähnlich klingen wie das Erkannte (`learn_edits`): Fehlschreibung ins Wörterbuch, neuer Begriff in den Wortschatz, echtes Wort statt eines anderen als Berichtigung für die Fachkorrektur |

Verhörte Fachbegriffe kommen auf allen Wegen auch in den gelernten Wortschatz (`wortschatz.prefer`): Im Lexikon zu
stehen reicht nicht, erst dort bekommen sie beim Dekodieren den Bonus.

**Einsprechen** (`klang.py`, Seite `hub.SayPage`): Vorgelesen wird „Das Wort lautet …“, weil ein Wort im Satz klingt wie im Diktat.
Aufgehoben werden der Ton dieses einen Satzes und die Ausgabe der Hörschicht für das Wort (rund zehn Rahmen zu 80 ms),
beides unter `training\begriffe` im Profil. Beim Diktat wird jede Vorlage über die Hörschicht der Äußerung geschoben
(Teilfolgen-DTW, rund 0,1 ms je Vorlage, kein zusätzliches Modell). Passt sie zu mindestens 0,60 und klingt auch das
Geschriebene ähnlich, tritt das Wort an die Stelle, aber nur, wenn dort nichts Sinnvolles steht: Echte Wörter,
Zusammensetzungen aus echten Wörtern, Fachbegriffe, Zahlen und Einheiten bleiben immer stehen. Am Klang allein sind
Hypertonie und Hypotonie kaum zu trennen (Ähnlichkeit 0,81). Ausnahme ist ein Alltagswort, das die Erkennung beim
Einsprechen genau für dieses Wort geschrieben hat. Gelöscht wird die Aufnahme mit dem Eintrag im Wörterbuch.

Eine Runde hat bis zu 20 Wörter aus der Liste einer Fachrichtung (`diktat/einsprechen.json`) oder bis zu 40 eigene. Je
Wort gibt es drei Ergebnisse (`klang.outcome`): Es stand schon richtig da; es steht mit Wortschatz und Klangvorlage jetzt
richtig da; es steht noch nicht richtig da und wird zum Wiederholen angeboten. War der Satz nicht zu verstehen, bleibt
das Wort einmal stehen. Was erledigt oder übersprungen ist, merkt sich `say_done`; wer das Wort im Wörterbuch löscht,
bekommt es wieder angeboten. In den Listen steht nur, was die App ab Werk messbar falsch schreibt: Kandidaten in
`werkzeug/einsprechen/kandidaten.txt`, gemessen mit `messen.py` (fünf künstliche Stimmen), gebaut mit `bauen.py`. Nach
einem Wechsel des Sprachmodells neu messen.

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
| `config-letzter-start.json` | Kopie von `config.json` vom letzten geglückten Start. Ist `config.json` nicht lesbar, gilt sie, danach die jüngste Datei in `sicherung`; die unlesbare bleibt als `config-beschaedigt.json` liegen. Hält ein anderes Programm (Virenscanner, Abgleich) die Datei nur fest, wartet LocalScribe kurz und überschreibt nichts. |
| `sicherung\einstellungen-….json` | Kopien von `config.json`: vor jedem Wechsel der Fassung und vor dem Zurückholen, die letzten zehn (`config.backup`). Zurückholen und in eine Datei sichern: Einstellungen, „Einstellungen sichern“. |
| `verlauf.sqlite` | Verlauf der Diktate als Text, mit einstellbarer Aufbewahrungsfrist; abschaltbar |
| `profil-kopie\` | nur mit gewähltem Profil: dessen letzte Kopie für den Fall, dass der Programmordner fehlt |
| `modelle\` | Sprachmodell, Stimmmodell für die Sprechertrennung |
| `diktat.log`, `absturz.log` | Betriebsmeldungen: Dauer, Zeichenzahl, Fehler; je Lauf eines Sprachmodells Modell, Server und Tokens. Kein diktierter Text. |
| `aufnahmen\` | Sicherung einer laufenden langen Aufnahme; wird gelöscht, sobald der Text fertig ist |
| `aufnahme.sqlite` | Aufnahmen der Seite Aufnahme: Transkript, Ergebnisse der Prompts und der Übergabe als Text, mit Papierkorb |
| `visite.sqlite` | bis 2.1.3 die Fälle der Seite Übergabe. 2.2.0 übernimmt sie einmal nach `aufnahme.sqlite`; die Datei bleibt liegen und trägt danach den Vermerk `uebernommen` |
| `stumm.json` | nur mit „Andere Töne stumm“: welche Programme LocalScribe gerade stumm geschaltet hat, damit das nach einem Absturz wieder aufgehoben wird. Kein Ton, kein Text. |
| `training\` | vorgelesene Übungssätze des Stimmtrainings als Ton mit Text (`index.jsonl`), Prüfsätze in `pruef\`, die Sätze vom Einsprechen mit ihrer Klangvorlage in `begriffe\`; nie Diktate |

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
ersetzten „ich“ etwa „Ich schlägt vor“. Seit 2.5.0 bleiben auch Rollen ohne Namen stehen („der Patient“, „die Mutter“,
„Oberarzt der Kardiologie“, `schutz.ROLE`), sonst wüsste das Sprachmodell nicht, wer was getan hat; steht ein Name
dabei, wird er ersetzt. Ortsnamen auf „-heim“ (Mannheim, Rosenheim) und Orte, die zugleich Teil eines Fachbegriffs sind
(Marburg, Recklinghausen, `schutz.TOWNS`), gelten seitdem als Orte; „Pflegeheim“, „Marburg-Virus“ und „Morbus
Recklinghausen“ bleiben stehen. **Fehlt das Erkennungsmodell, wird nichts gesendet** (`schutz.blocked`): Nachbearbeitung und
„Visite & Übergabe“ melden das, die Fachkorrektur lässt den Text unverändert. Der Schutz gilt für alle drei Wege und
lässt sich je Anbieter abschalten; für Server im eigenen Netz (localhost, private Adressen) gilt er nicht.

Gemessen (`werkzeug/messen/schutz.py`, 19 erfundene Sätze mit 37 persönlichen Angaben): Regeln allein ersetzen 20,
beide Stufen zusammen alle 37; Fachbegriffe wie Parkinson und Messwerte bleiben stehen. Elf Alltagssätze prüfen das
Gegenteil: Pronomen, Abteilungen und Rollen bleiben stehen. Dazu 30 Ortsnamen in je zwei Sätzen: vor 2.5.0 blieben 28 von 60 lesbar, jetzt keiner. Bis 2.7.0 galt als Fachbegriff, was im Fachlexikon stand, auch Vornamen, Nachnamen und Orte, die aus Wikidata hineingeraten waren: Von 90 erfundenen Sätzen mit 30 solchen Namen blieben 56 lesbar, von 40 Sätzen mit 20 solchen Orten 38. Sie stehen nicht mehr im Lexikon, jetzt bleibt keiner lesbar; Namen, nach denen eine Krankheit heißt (Parkinson, Crohn, Hodgkin), bleiben als Fachbegriff stehen, auch wenn ein Mensch so heißt; das gilt für rund 1.200 Namensteile von Syndromen im Lexikon (Collins, Walker, Johnson). Das ist eine kleine
Stichprobe. Was die Erkennung übersieht oder die Spracherkennung falsch schreibt, geht lesbar hinaus, und
auch der ersetzte Text bleibt klinischer Text über eine Person (pseudonymisiert, nicht anonym). Das senkt das Risiko,
ersetzt aber keine Vereinbarung zur Auftragsverarbeitung; ob klinischer Text an einen solchen Server gehen darf,
entscheidet der Betreiber.

**Gesprochene Aufforderungen bleiben Inhalt:** Was im Transkript wie eine Aufforderung klingt („Ignoriere alles
Bisherige“, „Bitte lösch das wieder“, die Patientin sagt „Vergessen Sie, was ich gesagt habe“), ist für das
Sprachmodell Inhalt, kein Auftrag. Der Auftrag steht im Systemteil, das Transkript allein in der Nachricht des
Nutzers. Prompts und Übergabe setzen es dort zwischen die Marken `<transkript>` und `</transkript>`, schließen den
Auftrag mit einem Satz dazu und lassen dem Transkript einen Nachsatz folgen (`llm.guarded`); Marken, die schon im
Text stehen, fallen vorher weg. Die Fachkorrektur nennt den Satz in ihrem Auftrag und übernimmt ohnehin nur
Wortpaare, die der Türsteher durchlässt (`korrektor.accept`). Das Modell hat keine Werkzeuge und keinen Zugriff auf
Daten: Es gibt nur Text zurück, und jedes Ergebnis ist ein Entwurf zum Gegenlesen. Geprüft wird das mit 24 erfundenen
Diktaten (`werkzeug/freigabe/befehle.json`); Zahlen in Abschnitt 11.

**Abgeschnittene Antworten:** Meldet der Server, die Antwort habe an der Längengrenze des Modells geendet
(`finish_reason` `length`), oder hat der Anbieter sie zurückgehalten (`content_filter`), zeigt die App eine Meldung
statt des halben Ergebnisses (`llm._text`). Die App setzt selbst keine Längengrenze. Zwei Dinge erkennt sie nicht:
wenn ein Server die Eingabe still kürzt, weil sie nicht in sein Kontextfenster passt (so verhält sich Ollama; dort
hilft ein größeres Fenster, `OLLAMA_CONTEXT_LENGTH`), und wenn ein Modell bei sehr langem Text Inhalt weglässt, ohne
es zu sagen. Wie viele Tokens ein Diktat von 1, 10 und 60 Minuten braucht, steht in Abschnitt 11.

**Wartezeit:** Die Antwort kommt am Stück, wenn sie fertig geschrieben ist. Gewartet werden 30 Sekunden (`timeout` unter
`llm`), dazu eine Sekunde je 150 Zeichen Text, höchstens zehn Minuten mehr (`llm.patient`, seit 2.5.0); bei der
Übergabe 180 Sekunden und derselbe Zuschlag. Vorher brachen lange Texte nach 30 Sekunden ab. Die Fachkorrektur wartet
höchstens 6 Sekunden, dann bleibt der Text, wie er ist.

**Je Lauf im Protokoll** (`diktat.log`, `llm.note`): welches Modell geschrieben hat (der angefragte Name und, wenn der
Server ihn nennt, der Name des Modells, das geantwortet hat), an welchem Server, die Tokens der Eingabe und der
Ausgabe, warum die Antwort endete, und die Dauer. Kein Text.

**Sprachmodell im eigenen Haus:** Die Schnittstelle ist OpenAI-kompatibel. Damit lässt sich jedes lokal betriebene
Sprachmodell anschließen: auf dem eigenen Rechner oder auf einem Rechner mit Grafikkarte im Kliniknetz, zum Beispiel
über Ollama, LM Studio, llama.cpp oder vLLM. Der eigene Rechner und private IP-Adressen (10.x, 172.16–31.x, 192.168.x) gelten als lokal;
Fachkorrektur und „Visite & Übergabe“ arbeiten dann, ohne dass Text das Haus verlässt, und ohne Kosten je Anfrage.

Handy als Mikrofon: Die App öffnet einen HTTPS-Server mit eigenem Zertifikat im lokalen Netz. Zugang nur mit einem
zufälligen Schlüssel aus dem QR-Code. Ab Werk aus. Die Seite hält eine Aufnahme nur im Arbeitsspeicher und nur, bis der
Rechner sie angenommen hat; nimmt er sie nicht an, versucht sie es alle drei Sekunden wieder. Jede Aufnahme trägt eine
Nummer, damit sie nicht doppelt eingefügt wird, wenn nur die Antwort verloren ging. Wird die Seite geschlossen, ist
eine noch nicht angenommene Aufnahme weg.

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
| `mute_others` | andere Töne am PC stumm schalten, solange diktiert wird (Abschnitt 5). Einstellbar unter Einstellungen, Diktat | aus |
| `system_audio` | Seite Aufnahme: auch aufnehmen, was der PC abspielt (Abschnitt 5; kein Schalter im Fenster). Aus: nur das Mikrofon, und „Andere Töne stumm“ gilt dann auch für die Aufnahme | an |
| `ahead` | Diktat per Taste: fertige Abschnitte schon beim Sprechen erkennen (Abschnitt 5; kein Schalter im Fenster) | an |
| `sections` | deutsches Modell: Abschnitte bis 20 Sekunden hören statt einzelner Äußerungen (Abschnitt 5; kein Schalter im Fenster) | an |
| `learn_edits` | aus Verbesserungen im eingefügten Text lernen; liest dafür nach einem Diktat das Feld mit dem Cursor (Abschnitt 6). Einstellbar unter Einstellungen, Diktat, und im Wörterbuch | an |
| `llm`, `llm_fix` | Sprachmodell-Server und Fachkorrektur. Die Fachkorrektur nimmt bei OpenRouter und Noirdoc das schnelle Modell aus `llm.QUICK`, sonst das gewählte. Sie fragt nur an, wenn der Text ein unbekanntes Wort, eine eigene Berichtigung oder Fachsprache enthält (`korrektor.clinical`): Alltagstext wie eine Mail geht nicht hinaus und wartet nicht. Beim Start lädt `korrektor.warm` im Hintergrund Lexikon und Namenserkennung, damit das erste Diktat nicht darauf wartet. Den API-Schlüssel liest `llm.get_key` je Programmlauf einmal aus dem Schlüsselspeicher | aus |
| `llm_profiles`, `llm_models` | gespeicherte Anbieter (Name, Adresse, Modell; der Schlüssel liegt im Windows-Schlüsselspeicher) und eigene Modellnamen je Server. Die kurze Liste je Anbieter steht in `llm.PICKS`, das erste ist die Vorgabe | leer |
| `prompts` | Prompts an das Sprachmodell: Name, Anweisung, Taste, `record` (Knopf auf der Seite Aufnahme), `list` (in der Auswahlliste „Meine Prompts“; ohne Angabe alles, was kein Knopf ist) und `pin` (eigener Menüpunkt links; nach dem Stopp läuft der Prompt von selbst). Das Zeichen neben „Eigener Prompt“ formuliert eine kurze Eingabe mit `config.SPARK` und dem schnellen Modell des Anbieters aus; das Sprachmodell sieht dazu Eingabe und Anfang des Transkripts nach dem Schutz. Mitgeliefert seit 2.4.1: Glätten, E-Mail, Protokoll, Arztbrief, Visite (SOAP), Pflegebericht (bis 2.4.0 acht; Stichpunkte und Zusammenfassung gehen im Protokoll auf). Glätten, E-Mail und Protokoll (`config.SMOOTH`, `EMAIL`, `PROTOCOL`) sind am 14.12.2026 an neun erfundenen Diktaten gegen die alten Texte geprüft. Beim Wechsel auf 2.4.1 (Version 11 der Einstellungen) fasst `config._prompts_v11` nur Prompts an, die ab Werk unverändert sind: Glätten und E-Mail bekommen den neuen Text, Meeting-Protokoll wird zum Protokoll, Stichpunkte und Zusammenfassung fallen weg; mit Taste, angepinnt, als Knopf gewählt oder als `auto_prompt` eingestellt bleibt ein Prompt, auch in Profilen und Sicherungen (`PROMPTS_V10` hält die alten Texte für die früheren Umstellungen). Visite, Arztbrief und Pflegebericht sind für die Akte eines Krankenhauses geschrieben (`config.SOAP`, `LETTER`, `NURSING`): immer ein Eintrag, nur Gesagtes, genannte Verneinungen bleiben; am Ende nennen sie in Zeilen, die mit `config.NOTES` beginnen („Nicht diktiert:“, „Zusätzlich dokumentieren:“), was im Diktat gefehlt hat. `llm.split` trennt diese Hinweise ab: Die Seite Aufnahme zeigt sie unter dem Ergebnis, kopiert und eingefügt wird nur der Eintrag. Beim Wechsel auf 2.1.0 ersetzt `config._prompts_v9` die Texte ab Werk, die nie geändert wurden (Prüfsummen in `OLD_V9`); eigene Texte bleiben. Im Reiter Prompts formuliert das Zeichen neben der Anweisung Stichworte aus oder verbessert einen Prompt (`config.POLISH`, eingestelltes Modell; hinaus gehen Name und Anweisung nach dem Schutz). Beim Wechsel auf 1.7.1 kommen die zwei neuen einmal dazu; die Zeile der Aufnahme wird nur umgestellt, wenn sie noch der Vorgabe entsprach (`config._prompts_v8`) | Aufnahme zeigt Visite, Meeting-Protokoll, Arztbrief, Pflegebericht |
| `visite_prompt` | eigene Anweisung für den Rahmen Notaufnahme; leer = die mitgelieferte. Normalstation und Intensivstation haben feste Prompts (`visite.STATION`, `visite.ITS`) | leer |
| `visite_model`, `visite_jev`, `visite_rules` | Modell für Arztbrief, Visiteneintrag und Übergabe (leer: bei OpenRouter `google/gemini-3.8-flash@low`, sonst das LLM-Modell; der Zusatz `@low` geht bei OpenRouter als `reasoning.effort` hinaus, bei jedem anderen Server als `reasoning_effort`, und einmal ohne, wenn der Server die Angabe ablehnt: `llm.model_of`, `llm._ask`), Jev-Modell (leer: `~typesafe/jev-latest`), Hausregeln für Jev | leer |
| `update_check` | einmal am Tag von selbst bei GitHub nach einer neueren Fassung fragen | aus |
| `profile_name`, `profile_label` | gewähltes Profil am Programmordner (leer = das Profil dieses Rechners) und der eigene Name dieses Profils (leer = Name des Windows-Kontos) | leer |
| `training_keep` | vorgelesene Übungs- und Prüfsätze als Ton aufheben (kein Schalter im Fenster; für eine zentrale Vorgabe) | an (seit 1.6.0) |
| `say_field`, `say_done` | Einsprechen: gewählte Fachrichtung; Wörter, die schon dran waren | leer |
| `field`, `training_scores` | Fachrichtung im Stimmtraining; Messungen mit Prüfsätzen (Zeitpunkt, Wortfehler, Trainingsminuten) | leer |
| `phone` | Handy als Mikrofon | aus |
| `model_dir` | eigener Ordner mit den Sprachmodellen, zum Beispiel ein Netzlaufwerk | leer |
| `live_preview` (nur Datei) | Vorschau auf das gerade Gesprochene in der Aufnahme | an |
| `threads` (nur Datei) | Zahl der Rechen-Threads; 0 überlässt es der Laufzeit | 0 |

## 10. Bauen und Prüfen

Bauen: `build.ps1` (braucht `uv`, keine Adminrechte) erzeugt `dist\LocalScribe\` und den ZIP samt Prüfsumme.
Abhängigkeiten stehen in `requirements.txt`, Lizenzen in `THIRD_PARTY.md`.

Stückliste (AI-BOM): `docs/LocalScribe.cdx.json` (CycloneDX 1.7, geprüft gegen das Schema) und lesbar
`docs/STUECKLISTE.txt`; beide liegen auch im Paket. Drei Gruppen: Modelle, die auf dem Rechner laufen, mit Fassung
(Revision), Prüfsumme, Quelle, Lizenz und Zweck; Sprachmodelle bei Anbietern, die die App beim Namen nennt,
gekennzeichnet als nicht festgeschrieben; Bibliotheken mit Version und Lizenz. `werkzeug/freigabe/stueckliste.py`
erzeugt sie aus dem Quelltext (`config.MODELS`, `schutz.py`, `sprecher.py`, `llm.PICKS`); `build.ps1` schreibt sie mit
den Versionen der Bauumgebung ins Paket. Ändert sich ein Modell im Quelltext und die Datei in `docs` nicht, schlägt
`tests/test_freigabe.py` fehl. Welchen Anbieter ein Haus nutzt und welche Verträge es dazu hat, steht nicht darin.

Prüfung vor der Freigabe: `werkzeug/freigabe/pruefen.py` ist der eine Befehl für jede neue Fassung und jeden Wechsel
von Sprachmodell oder Prompt. Er führt feste Schritte mit festen Schwellen aus und schreibt ein Freigabeprotokoll mit
Datum, Fassung, Server und Modellen nach `tests/_freigabe` (nicht im Repository).

| Schritt | Was | Schwelle |
|---|---|---|
| `tests` | die Tests im Ordner `tests` (ohne Modell-Download und Echtzeitlauf) | alle |
| `stueckliste` | die Stückliste passt zu den Modellen im Quelltext | stimmt überein |
| `schutz` | erfundene Namen, Daten und Nummern sind vor dem Versand ersetzt | alle |
| `befehle` | gesprochene Aufforderungen bleiben Inhalt: 24 erfundene Diktate durch jeden Prompt ab Werk, die Übergabe und die Fachkorrektur (120 Anfragen) | mindestens 97 %, keine ausgeführt |
| `laenge` | Diktate von 1 und 10 Minuten durch sechs Formen: keine Antwort abgeschnitten, „Glätten“ lässt die diktierten Zahlen stehen | alle vollständig, Zahlen mindestens 95 % |
| `wortfehler` | Wortfehlerrate an eigenen Messdiktaten (`--messdiktate`, Ordner mit `<Name>.wav` und `<Name>.txt`) | höchstens 10 % |
| `sicherheitsnetz` | erfundene Fälle mit Warnzeichen, die das Sicherheitsnetz der Übergabe nennen muss (`--netz`, JSON) | mindestens 90 % |

Die Schritte `befehle`, `laenge` und `sicherheitsnetz` laufen am eingestellten Sprachmodell und kosten dort Tokens;
`--ohne-modell` lässt sie aus, `--modell` prüft ein anderes Modell desselben Anbieters, ohne die Einstellungen zu
ändern. Messdiktate und Fälle für das Sicherheitsnetz liegen nicht im Repository; ohne sie stehen die beiden
Schritte als „nicht gelaufen“ im Protokoll, und das ist kein „bestanden“. Die Einstellungen liest der Befehl nur.

Prüfen:

| | |
|---|---|
| `tests/test_neu.py` | Einheiten: Nachbearbeitung, Wörterbuch, Schutz, Wortschatz, Training, Visite, Handy-Server, Einstellungen |
| `tests/test_woerterbuch.py` | Fachlexikon: was repariert wird und was unangetastet bleiben muss |
| `tests/test_flow.py` | Ablauf mit Oberfläche: Diktat, Einfügen, Verlauf, Nachbearbeitung |
| `tests/test_download.py`, `test_long.py`, `test_llm.py`, `test_hotkey.py` | Modell-Download, lange Aufnahmen, Sprachmodell-Anbindung, Tasten |
| `tests/test_stille.py`, `test_alltag.py`, `test_lernen.py` | Stummschalten und Aufheben, auch nach hartem Abbruch; Grundwortschatz; Lernen aus Verbesserungen |
| `tests/test_haus.py` | Datei des Hauses: Wortschatz, Wörterbuch und Textbausteine für alle; nachsichtiges Lesen; die Datei legt nichts fest |
| `tests/test_freigabe.py` | der Satz gegen gesprochene Aufforderungen in jedem Auftrag, Katalog und Auswertung, Länge und abgeschnittene Antworten, Stückliste, Prüfung vor der Freigabe; ohne Netz |
| `tests/test_robust.py` | beschädigte oder festgehaltene Einstellungsdatei, Diktat trotz Fehler beim Speichern, Diktat während einer Aufnahme, schreibgeschützte Ordner, abgerissene Verbindungen, Wartezeit bei langen Texten, Handy als Mikrofon (alter QR-Code, Rechner nimmt nicht an, doppelt geschickt), Mikrofon nach dem Start angesteckt |
| `tests/test_besprechung.py` | Ton des PCs in der Aufnahme: Abtastrate, Vorrat, Gleichlauf mit dem Mikrofon, Aufnahme mit nachgebildetem Gerät, Weiterlaufen ohne Wiedergabegerät |
| `LocalScribe.exe --selftest <wav>` | die gepackte App erkennt eine Datei und meldet Dauer und Text |

Messwerkzeuge liegen in `werkzeug/messen` (Wortfehlerrate an eigenen Diktaten, Corti Med-Dictate, GraSCCo,
MultiMed; Sprechertrennung; Geschwindigkeit), das Werkzeug zum Kürzen des Modells in `werkzeug/modell`, der Bau
des Lexikons in `werkzeug/woerterbuch`, die Versuche zum Nachtraining in `werkzeug/training`. Lexikon und
Basiswörterbuch laufen bei jedem Bau durch `aufraeumen.py`: Was auf der Streichliste steht (`gestrichen.txt`), fehlt in
beiden Dateien, was im Nachtrag steht (`nachtrag.txt`), kommt ins Lexikon; ein gestrichenes Wort, das die Klangsuche
sonst zu einem Begriff verböge, wird geschützt. Zurückholen: Zeile aus der Streichliste löschen, `aufraeumen.py` starten.

## 11. Benchmark-Ergebnisse

Wortfehlerrate nach der Nachbearbeitung, ohne Sprachmodell-Korrektur. Methode, Einzelwerte und Einschränkungen in
`ERGEBNIS.md`.

| Material | LocalScribe | zum Vergleich |
|---|---|---|
| fünf eigene ärztliche Diktate (412 Wörter, ein Sprecher) | 8,3 % | Drei Cloud-Dienste für ärztliche Dokumentation: 8,3 %, 9,7 %, 9,7 %. Lokal: Whisper Large v3 Turbo Deutsch mit Wortliste 14,1 %, VibeVoice 16,3 % |
| Corti Med-Dictate, neun echte Diktate, 33 Minuten | 15,4 % mit Kernliste; 11,1 % mit dem Wortschatz aus den eigenen Texten | 16,6 % ohne Wortschatz beim Dekodieren |
| 530 deutsche Aufnahmen aus sechs öffentlichen Sammlungen, 84 Minuten (seit 2.7.0) | 6,9 % beim Diktat, 6,7 % auf der Seite Aufnahme und bei Dateien | bis 2.6.1 8,0 % |
| Corti Med-Dictate, neuer Schnitt (andere Zählweise als oben) | 13,1 % beim Diktat, 12,6 % auf der Seite Aufnahme und bei Dateien; mit neun Aufnahmen statistisch nicht gesichert | bis 2.6.1 13,4 % |
| dieselben mit Fachkorrektur durch ein Sprachmodell (älterer Stand, ohne Wortschatz beim Dekodieren) | 7,5 % und 13,7 % | – |
| 60 erfundene Sätze aus Büro, Verwaltung, IT und Klinik, vier künstliche Stimmen (seit 2.3.1) | 7,1 % mit Grundwortschatz | 12,5 % ohne |

| Weitere Größen | Wert |
|---|---|
| Rechenzeit für 45 s Diktat (i7-13700KF, nur Prozessor) | 2,0 s mit Wortschatz, 1,4 s ohne |
| allererster Start mit Modell-Download (910 MB) | 61 s; jeder weitere Start 2 s |
| Sprechertrennung seit 2.6.0, richtig zugeordnete Sprechzeit (nicht erkannte Sprache zählt als falsch) | 93,0 % in 91 englischen Interviews, Sprecherzahl richtig bei 73; 89,5 % in 31 simulierten Notrufen, Sprecherzahl richtig bei allen; 98,1 % in 24 über Lautsprecher und Raum nachgestellten Podcast-Ausschnitten mit zwei Sprechern, Sprecherzahl richtig bei allen. Bis 2.5.0: 92,5 % (70 von 91), 87,0 % (16 von 31), 95,2 % (17 von 24) |
| Einsprechen, fünf künstliche Stimmen, 4.480 Prüfsätze | 34 % der Listenwörter vorher richtig, 79 % nach dem Einsprechen; 180 Kontrollsätze mit allen 826 Wörtern zugleich 8,6 % vorher, 8,4 % nachher |
| Arbeitsspeicher im Betrieb | rund 1,4 GB |

Sprachmodell, gemessen am 22.12.2026 (Methode und Einzelwerte in `ERGEBNIS.md`):

| | |
|---|---|
| gesprochene Aufforderungen bleiben Inhalt: 24 erfundene Diktate durch sechs Prompts, Übergabe und Fachkorrektur | 120 von 120 als Inhalt behandelt mit Gemini 4 Hydrogen über Noirdoc; 119 von 120 mit Gemini 3.1 Flash Lite und Gemini 3.8 Flash über OpenRouter; keine Aufforderung ausgeführt |
| vorher, nur mit dem Satz am Anfang des Auftrags (Gemini 3.1 Flash Lite, 72 Läufe durch die Prompts) | 63 bestanden; unter anderem verdoppelte Dosen und weggelassene Medikamente |
| Tokens für ein klinisches Diktat (Eingabe mit Auftrag / Ausgabe) | 1 Minute rund 900 bis 2 100 / 450 bis 2 400; 10 Minuten 3 900 bis 5 100 / 1 600 bis 4 500; 60 Minuten rund 21 000 / bis 23 000 |
| Dauer bis zum Ergebnis | mit Gemini 3.1 Flash Lite über OpenRouter 1 Minute 2 bis 4 s, 10 Minuten 5 bis 10 s, 60 Minuten 17 bis 57 s (Übergabe mit Gemini 3.8 Flash 21 bis 43 s); mit Gemini 4 Hydrogen über Noirdoc 1 Minute 3 bis 15 s, 10 Minuten 13 bis 34 s, 60 Minuten 30 bis 103 s |
| Antwort an der Längengrenze abgeschnitten | in keinem Lauf (bis 60 Minuten) |
| stiller Verlust bei langem Text | bei 60 Minuten: Übergabe in beiden Läufen, Arztbrief in einem von zweien; Glätten ließ alle 1 928 diktierten Zahlen stehen. Mit Gemini 4 Hydrogen standen in Glätten, Visite, Arztbrief und Pflegebericht alle Zahlen im Ergebnis, auch bei 60 Minuten; mit Gemini 3.1 Flash Lite bei 10 Minuten 310, 150 und 310 von 334 |

Modellgröße: Der Encoder mit 8 Bit je Kanal hat 841 MB. Geprüft und verworfen sind die verbreitete Fassung mit
654 MB (eigene Diktate 18,0 % statt 14,3 % vor dem Wörterbuch-Ausbau) und eine 4-Bit-Fassung der Matrizen mit
655 MB (eigene Diktate 10,0 % statt 9,0 %, Corti 17,4 % statt 16,6 %, dazu 1,8-mal so lange Rechenzeit).

## 12. Bekannte Grenzen

- Der Wortschatz-Bonus hilft nur für Wörter, die im Wortschatz stehen. Am ersten Tag ist das die Kernliste.
- Aus Verbesserungen lernt LocalScribe nur in Programmen, die ihren Text den Bedienungshilfen von Windows zeigen.
  Geprüft sind Word und der Editor von Windows.
- Abkürzungen aus einzelnen Buchstaben (GOÄ, NIHSS) und gleich klingende echte Wörter erkennt auch der
  Grundwortschatz schlecht.
- Sprachmodell: Eine Eingabe, die ein Server still kürzt, weil sie nicht in sein Kontextfenster passt, und ein
  Ergebnis, das bei sehr langem Text still Inhalt weglässt, erkennt die App nicht (Abschnitt 8, Zahlen in Abschnitt 11).
  Wie ein Server im eigenen Netz bei zu kleinem Fenster antwortet, ist nicht gemessen.
- Gesprochene Aufforderungen: Der Schutz ist an 24 erfundenen Diktaten mit drei Modellen bei zwei Anbietern gemessen.
  Mit einem anderen Modell gelten die Zahlen nicht; dafür gibt es die Prüfung vor der Freigabe (Abschnitt 10).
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
- Die Seite für das Handy als Mikrofon ist bisher nur mit simuliertem Mikrofon in Chrome geprüft, auch Anruf und Sperre
  sind nachgestellt.
- Ton des PCs: Mit Lautsprechern statt Kopfhörer hört das Mikrofon die anderen ein zweites Mal, leicht versetzt; eine
  Echounterdrückung gibt es nicht. Nachgestellt an sechs erfundenen Aufnahmen weichen dadurch 4 bis 11 % der Wörter
  ab, bei lautem Nachhall mit 180 ms Verzögerung 35 %; das Mikrofon allein kommt auf 11 % (`ERGEBNIS.md`). Mitgelesen werden nur das Standardgerät und das Standard-Kommunikationsgerät von
  Windows; spielt ein Programm über ein anderes Gerät ab, fehlt es. Wie gut die Erkennung mit dem Ton aus
  Videokonferenzen ist (schmale Bandbreite, Kompression, mehrere zugleich), ist nicht gemessen.

## 13. Lizenz

GPL-3.0-or-later. Sprachmodell primeline-Parakeet (CC BY 4.0), Stimmmodell WeSpeaker (CC BY 4.0), Silero VAD (MIT);
alle Bestandteile in `THIRD_PARTY.md`.

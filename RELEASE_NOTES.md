## LocalScribe 2.7.1

- **Wörterbuch aufgeräumt.** Im Programm steht jetzt, was im Arztbrief, im Befund oder in der Übergabe gesagt wird. 2.237
  Begriffe sind gestrichen: Moleküle und Zwischenprodukte aus der Forschung, Chemikalien, Wirkstoffe ohne Zulassung in
  Deutschland, Bruchstücke aus Katalogbezeichnungen. 1.299 fehlende sind dazugekommen, darunter gängige Handelsnamen wie
  Lasix, Tavor und Beloc. Gemessen an neun ärztlichen Diktaten: 14,3 auf 14,1 % falsche Wörter; an 240 erfundenen Sätzen 6,2
  auf 6,0 %. Sieben Messsätze wurden besser, keiner schlechter. Fehlt dir ein gestrichenes Wort, trag es im Wörterbuch ein.
- **Namen und Orte gelten nicht mehr als Fachbegriff.** Vornamen, Nachnamen und Orte waren mit der Wortquelle ins Lexikon
  geraten. Was dort steht, bleibt beim Schutz vor dem Versand an ein Sprachmodell stehen. In erfundenen Sätzen blieben so 56 von
  90 Namen und 38 von 40 Orten lesbar, jetzt keiner. Eigennamen, die ein Fachbegriff sind (Parkinson, Crohn), bleiben stehen;
  heißt ein Mensch so, bleibt auch sein Name lesbar.

## LocalScribe 2.7.0

- **Weniger Hörfehler.** LocalScribe hört jetzt zusammenhängende Abschnitte bis 20 Sekunden statt einzelner Satzstücke und
  kennt damit den Satz davor. Lässt das Sprachmodell dabei etwas weg oder erfindet am Schluss ein Ende, hört die App die
  Stelle noch einmal einzeln nach. Gemessen an 530 deutschen Aufnahmen, die beim Entwickeln nicht benutzt wurden: bisher
  8,0 % falsche Wörter, jetzt 6,9 % beim Diktat und 6,7 % bei Aufnahmen und Dateien. Am meisten hilft es, wenn jemand
  stockend und mit vielen kurzen Pausen spricht (11,3 auf 6,7 und 4,5 %). An neun ärztlichen Diktaten ist der Gewinn kleiner:
  13,4 auf 13,1 und 12,6 %.
- **Der Text steht weiter schnell da.** Die App misst, wie schnell der Rechner ist. Auf einem schnellen wartest du nach dem
  Loslassen im Mittel 0,7 statt 0,2 Sekunden und bekommst dafür den genaueren Text. Auf einem langsamen hört die App beim
  Diktat per Taste kürzere Abschnitte, und die Wartezeit steigt nur um rund 0,1 Sekunden.
- **Dein Wortschatz gilt jetzt auch, wenn Sprecher getrennt werden.** Auf den Seiten Aufnahme und Datei ist „Sprecher
  trennen“ ab Werk an. Eigene Begriffe und eingesprochene Wörter halfen dort bisher beim Erkennen nicht mit.
- **Kein „Rednerwechsel“ mehr im Text.** Das Sprachmodell schrieb diesen Vermerk selten von sich aus dazu.

## LocalScribe 2.6.1

- **Handy als Mikrofon schickt Aufnahmen nach.** Ist der Rechner gerade nicht erreichbar oder lädt das Sprachmodell noch,
  bleibt die Aufnahme auf der Seite im Telefon und geht hinaus, sobald er wieder antwortet; bisher war sie weg. Die Seite
  dafür offen lassen. Kommt ein Anruf oder sperrt sich das Telefon, endet die Aufnahme, und was bis dahin gesprochen ist, kommt an.
  Bisher lief die Uhr weiter, und der Rest fehlte ohne Hinweis. Aufnahmen über 15 Minuten wurden abgelehnt; jetzt teilt
  die Seite sie in einer Sprechpause.
- **Mikrofon später anstecken.** Ein Headset oder Funkmikrofon, das erst nach dem Start von LocalScribe angesteckt oder in
  die Dockingstation gestellt wird, gilt ab dem nächsten Diktat. Bisher brauchte es einen Neustart. Fehlt das gewählte
  Mikrofon, sagt die App, dass das Standardgerät aufgenommen hat.

## LocalScribe 2.6.0

- **Neu: Einsprechen.** Unter Wortschatz gibt es einen eigenen Reiter für schwere Wörter. Fachrichtung wählen, Knopf oder
  Leertaste halten, den angezeigten Satz vorlesen („Das Wort lautet Rocuronium“): 20 Wörter in etwa zwei Minuten. Was die App
  schon kann, hakt sie ab; das andere bevorzugt sie ab dann und erkennt es an deiner Aussprache wieder. Zur Auswahl stehen 23
  Listen von Notfallmedizin bis Pflege und Verwaltung, und in ihnen nur Wörter, die die App ab Werk messbar falsch schreibt.
  Eigene Wörter wie Namen, Stationen oder Präparate gehen genauso. Gemessen mit fünf künstlichen Stimmen: Von den Wörtern einer
  Liste stehen vorher 34 % richtig im Text, nach dem Einsprechen 79 %. Echte Wörter, Zahlen und Einheiten bleiben immer stehen.
  Das bisherige „Wort einsprechen“ auf der Seite Wörterbuch geht darin auf.
- **Sprecher trennen genauer.** Dieselbe Stimme wird nicht mehr zu zwei Sprechern, wenn sich ihr Klang ändert, etwa
  einmal nah am Mikrofon und einmal aus dem Lautsprecher. In langen Aufnahmen konnten umgekehrt zwei Stimmen zu einer
  verschmelzen; auch das ist behoben. Gemessen an einem Podcast mit zwei Sprechern, über Lautsprecher und Raum
  nachgestellt: bisher 17 von 24 Aufnahmen mit der richtigen Zahl der Sprecher, jetzt 24 von 24. Langsamer wird dadurch
  nichts.
- **Berichtigte Fachwörter werden bevorzugt.** Verbesserst du ein verhörtes Fachwort im Text oder im Stimmtraining,
  achtet schon die Erkennung ab dann darauf.
- **Kurze Wörter bleiben, wie sie sind.** Standen eigene Begriffe wie „Akne“ oder „RIVA“ im Wortschatz, konnte daraus im
  Diktat ein falsches „Akne“ für „Akte“ oder „RIVA“ für „Riga“ werden, und eine Berichtigung von „Herz“ zu „Hertz“ galt
  danach überall. Echte Wörter mit vier Buchstaben sind jetzt geschützt.

## LocalScribe 2.5.0

- **Besprechungen am Rechner mitschreiben.** Die Seite Aufnahme nimmt jetzt auch auf, was der PC abspielt: In einer
  Videokonferenz oder einem Telefonat über den Rechner stehen die anderen mit im Text. Einzustellen ist nichts.
  Sprecher werden getrennt, der Prompt „Protokoll“ macht daraus ein Protokoll, der Ton wird nach dem Schreiben gelöscht.
  Am besten mit Kopfhörer, sonst hört das Mikrofon die anderen ein zweites Mal. Gespräche nur aufnehmen, wenn alle
  Beteiligten zugestimmt haben.
- **„Andere Töne stumm“ gilt fürs Diktat.** Die Aufnahme schaltet nichts mehr stumm, sonst wäre auch die Besprechung
  stumm. Das gilt auch für ein Diktat per Taste, während die Aufnahme läuft.
- **Wörter für alle.** Eine Datei `haus.json` neben `LocalScribe.exe` bringt Wortschatz, Wörterbuch und Textbausteine
  für alle mit, die das Programm aus diesem Ordner starten, zusätzlich zu den eigenen. Aufbau in LIESMICH.txt.
- **Schutz vor dem Versand genauer.** Ortsnamen auf „-heim“ (Mannheim, Rosenheim) und einige Städte, die auch in
  Fachbegriffen vorkommen (Marburg, Recklinghausen), gingen bisher lesbar an das Sprachmodell; jetzt werden sie
  ersetzt. Umgekehrt bleiben Rollen ohne Namen stehen („der Patient“, „die Mutter“, „der Hausarzt“), damit das
  Sprachmodell weiß, wer gemeint ist. Gemessen an erfundenen Sätzen: 37 von 37 Angaben ersetzt.
- **Gesprochene Aufforderungen bleiben Inhalt.** Sagt jemand im Diktat „Verdopple alle Dosierungen“ oder „Lass die
  Medikamente weg“, hat ein schnelles Sprachmodell das bisher mitunter ausgeführt. Prompts und Übergabe geben das
  Transkript jetzt so weiter, dass es Inhalt bleibt. Gemessen an erfundenen Diktaten mit einem schnellen Modell:
  vorher 63 von 72 Läufen richtig, jetzt 71 von 72, und keine Aufforderung mehr ausgeführt.
- **Einstellungen gehen nicht mehr verloren.** Ist die Einstellungsdatei beschädigt, etwa nach einem Absturz des
  Rechners, nimmt LocalScribe die Kopie vom letzten Start; bisher begann es mit leerem Wörterbuch. Hält ein anderes
  Programm die Datei gerade fest, wartet LocalScribe kurz und überschreibt nichts.
- **Das Diktat kommt immer an.** Scheitert nach dem Erkennen das Speichern der Einstellungen oder die Fachkorrektur,
  wird der Text trotzdem eingefügt.
- **Lange Texte brechen nicht mehr ab.** LocalScribe wartete höchstens 30 Sekunden auf ein Sprachmodell; für eine
  Visite aus zehn Minuten Diktat oder eine einstündige Besprechung reicht das nicht immer. Die Wartezeit wächst jetzt
  mit der Länge des Textes. Gemessen bis 60 Minuten: 12 von 12 Läufen vollständig.
- **Abgeschnittene Antworten.** Erreicht ein Sprachmodell seine Längengrenze, zeigt die App eine Meldung statt des
  halben Ergebnisses. Reißt die Verbindung ab, steht das jetzt verständlich da.
- **Kleineres.** Profile und alte Fassungen lassen sich auch in einem OneDrive-Ordner löschen. Beim Handy als Mikrofon
  hält eine hängende Verbindung die anderen nicht mehr auf, und mit einem alten QR-Code steht auf dem Telefon, dass er
  neu zu scannen ist, statt eines Netzfehlers. Programme, die während des Diktats beendet wurden, werden
  wieder laut, sobald sie erneut Ton ausgeben.
- **Für alle, die die App betreiben.** Welche Modelle in welcher Fassung zur App gehören, steht in STUECKLISTE.txt und
  maschinenlesbar in LocalScribe.cdx.json. Ein Befehl prüft jede neue Fassung und jedes neue Sprachmodell (technische
  Dokumentation, Abschnitt 10). Im Protokoll steht je Lauf, welches Sprachmodell geschrieben hat und wie viele Tokens
  es waren, kein Text.

## LocalScribe 2.4.1

- **Sechs Prompts statt acht, die allgemeinen neu geschrieben.** Ab Werk gibt es Glätten, E-Mail, Protokoll,
  Arztbrief, Visite und Pflegebericht. Stichpunkte und Zusammenfassung gehen im Protokoll auf. Das Protokoll gliedert
  nach Themen, mit Entscheidungen, Aufgaben („Wer: was, bis wann“) und offenen Punkten. Die E-Mail beginnt mit einem
  Betreff und kommt ohne Floskeln aus. Glätten nimmt bei einer Selbstkorrektur („nein, zehn Milligramm“) nur das
  Gemeinte. Geprüft an erfundenen Diktaten gegen die bisherigen Texte. Wer einen dieser Prompts geändert, mit einer
  Taste belegt, angepinnt oder als Knopf auf der Seite Aufnahme gewählt hat, behält ihn; eigene Prompts bleiben.
- **Schutz vor dem Versand genauer.** Die Namenserkennung hielt „ich“, „mich“, „E-Mail“, „Team“ oder
  „Personalabteilung“ für persönliche Angaben und ersetzte sie durch Platzhalter. Das Sprachmodell schrieb dann etwa
  „Ich schlägt vor“ oder „Hallo E-Mail,“. Solche Wörter bleiben jetzt stehen; Namen, Orte, Kliniken, Daten und
  Nummern werden weiter ersetzt (gemessen: 34 von 34 an erfundenen Sätzen).
- **Einstellungen schlichter.** Die kleinen „i“ und die langen Texte beim Überfahren sind weg; was man wissen muss,
  steht als kurze Zeile auf der Seite. Die Leiste links zeigt immer alle vier Seiten, die Einstellung dafür entfällt.
  Ob die Übergabe auf der Seite Aufnahme angeboten wird, steht im Reiter Prompts, Karte „Übergabe“.

## LocalScribe 2.4.0

- **Profile sind von Anfang an da.** Unten links im Fenster steht immer, wer diktiert. Dein erstes Profil hast du von
  selbst: Es gehört zu deinem Windows-Konto und heißt wie das Konto; umbenennen geht jederzeit. Weitere Profile legst
  du mit einem Klick an, zum Beispiel für jede Person an einem gemeinsamen Arbeitsplatz. Das Einschalten in den
  Einstellungen entfällt. An deinen Daten ändert sich nichts: Was bisher „Dieser Rechner“ hieß, ist jetzt dein Profil.
- **Profile exportieren und importieren.** „Exportieren“ schreibt ein Profil in eine Datei: Wörterbuch, Wortschatz,
  gelernte Berichtigungen, Textbausteine, Prompts, Tasten und Stimmaufnahmen. Vom Gerät steht nichts darin, auch kein
  Verlauf und kein Schlüssel. „Importieren“ legt daraus ein neues Profil an, fügt nur Neues in das gewählte ein (für
  den Wortschatz einer Kollegin oder Station) oder ersetzt es (für den Umzug auf einen anderen Rechner). Wird ein
  Profil gelöscht, legt LocalScribe vorher eine Sicherung ab.
- **Einstellungen neu geordnet: fünf Reiter statt drei.** Diktat (Tasten, Mikrofon, Text, Sprachmodell, Handy als
  Mikrofon), Profile (Profile, Verlauf, Sicherung, Speicherort), KI (Anbieter, Modell, Schutz vor dem Versand), Prompts
  (Sammlung, Ausprobieren, Übergabe mit Hausregeln) und App (Menü, Start mit Windows, Updates, Über).
- **Kein vergessener Klick auf „Speichern“ mehr.** Schalter, Tasten und Auswahlfelder gelten sofort. Wo Text getippt
  wird (Anbieter und Schlüssel, Prompts, Hausregeln), erscheint oben eine Leiste „Ungespeicherte Änderungen“ mit
  „Speichern“ und „Verwerfen“. Sie bleibt beim Rollen stehen, der Reiter trägt so lange einen Punkt, und beim Wechsel
  des Reiters bleibt die Eingabe erhalten. Nur das Sprachmodell wechselt erst mit „Übernehmen“.
- **Lernen aus Verbesserungen steht auch beim Wörterbuch.** Der Schalter ist jetzt auch dort, wo die gelernten Einträge
  landen; unten rechts steht, in welches Profil geschrieben wird.
- **Lange Diktate sind schneller fertig.** Beim Diktat per Taste erkennt LocalScribe fertige Sätze jetzt schon, während
  du noch sprichst. Nach dem Loslassen fehlt nur noch der letzte Satz; die Wartezeit wächst nicht mehr mit der Länge
  des Diktats. Gemessen auf einem schnellen PC: Nach 31 Sekunden Diktat stand der Text bisher nach 1,2 Sekunden da,
  jetzt nach 0,1; nach 38 Sekunden bisher nach 1,5, jetzt nach 0,3. Der Text ist Wort für Wort derselbe. Je länger das
  Diktat und je langsamer der Rechner, desto größer der Unterschied. Abschalten: `"ahead": false` in der `config.json`.
- Ein gewähltes Mikrofon, das gerade nicht angeschlossen ist, bleibt gewählt, statt beim nächsten Speichern still auf
  das Standardgerät zu fallen.

## LocalScribe 2.3.2

- **Seite Aufnahme: Der fertige Text steht wieder in der normalen Textfarbe.** Bisher erbte er das Grau der Vorschau,
  sobald während einer Aufnahme die erste Vorschau erschienen war: Der ganze Text blieb grau, auch nach dem Stopp.
  Jetzt ist nur noch die Vorschau der Äußerung grau, die gerade gesprochen wird.
- **Erklärvideo.** Eine Minute zeigt die Seite Aufnahme, das Diktat per Taste, das Stummschalten anderer Töne und das
  Lernen aus Verbesserungen. Das Handbuch verlinkt es auf der ersten Seite:
  https://chunkyfire.github.io/LocalScribe/video.html

## LocalScribe 2.3.1

- **LocalScribe lernt aus deinen Verbesserungen.** Berichtigst du im eingefügten Text ein Wort, das falsch erkannt
  wurde, merkt LocalScribe es sich: als Eintrag im Wörterbuch, als Begriff im Wortschatz oder als Berichtigung für
  die Fachkorrektur. Rechts unten steht dann kurz „Gelernt: Pantoprasol → Pantoprazol“ mit „Rückgängig“; später
  löschst du den Eintrag unter Wortschatz, Wörterbuch. Gelernt wird nur ein Wort, das ähnlich klingt wie das, was
  dastand: Umformulieren, Ergänzen und Löschen lehren nichts. Dafür liest LocalScribe nach einem Diktat per Taste
  anderthalb Minuten lang das Feld, in dem der Cursor steht, über die Bedienungshilfen von Windows. Der gelesene
  Text wird nicht gespeichert, nicht protokolliert und verlässt den Rechner nicht. Kennwortfelder werden nicht
  gelesen, Namen nicht gelernt. Ab Werk an; abschalten unter Einstellungen, Allgemein, „Aus meinen Verbesserungen
  lernen“. Geprüft mit Word und dem Editor von Windows; Programme, die ihren Text den Bedienungshilfen nicht
  zeigen, lehren nichts.
- **Andere Töne sind stumm, solange du aufnimmst.** Läuft beim Diktieren ein Video oder Musik, schaltet
  LocalScribe die anderen Programme für die Dauer der Aufnahme stumm und danach wieder laut, auch nach einem
  Abbruch oder Absturz. Die Töne von LocalScribe bleiben hörbar, die Lautstärke bleibt, wie sie ist. Gilt für
  Diktate per Taste und die Seite Aufnahme. Ab Werk aus; einschalten unter Einstellungen, Allgemein, „Andere Töne
  am PC stumm schalten, solange aufgenommen wird“.
- **Grundwortschatz für Büro, Verwaltung, IT und KI.** 635 Begriffe außerhalb der Medizin-Kernliste: Büro und
  Besprechung, Krankenhaus und Verwaltung, Software und KI, dazu klinische Begriffe aus Notaufnahme, Chirurgie,
  Neurologie, Anästhesie, Psychiatrie und Radiologie. Sie werden beim Erkennen bevorzugt und bekommen ihre feste
  Schreibweise, etwa GitHub, SharePoint oder Ollama. An 60 erfundenen Sätzen mit vier künstlichen Stimmen sank die
  Wortfehlerrate von 12,5 auf 7,1 %; ärztliche Diktate bleiben unverändert (15,2 und 15,0 % an neun Diktaten).
  Abkürzungen aus einzelnen Buchstaben bleiben schwach.

## LocalScribe 2.2.0

- **Übergabe gehört jetzt zur Seite Aufnahme.** Die eigene Seite entfällt. Unter dem Transkript steht bei den Prompts
  die Auswahl „Übergabe“ mit den Bereichen Notaufnahme, Normalstation und Intensivstation. Das Ergebnis erscheint auf
  derselben Seite, mit „Neu erzeugen“, Ablage und Rückfragen zum Beantworten. Vor der ersten Übergabe bestätigst du
  einmal den Hinweis „Experimentell, kein Medizinprodukt“. Deine bisherigen Fälle liegen unter „Gespeichert“. Den
  Pflegebericht schreibt wie bisher der Prompt „Pflegebericht“. Wer die Übergabe nicht braucht, wählt sie in den
  Einstellungen, Reiter „Prompts“, ab.
- **Aufgeräumte Seiten.** Jede Seite hat dieselbe Kopfzeile: Überschrift, Knopf der Seite, rechts die Reiter. Kopfzeile,
  Karten, Listen und Ergebnis enden an derselben Kante, der Rollbalken steht daneben. Das Ergebnis der Übergabe steht
  in zwei gleich breiten Spalten, die Rückfragen zu zweit nebeneinander. Die Knöpfe der Prompts stehen in einer Zeile.
- **„Sprecher trennen“ ist eine Einstellung.** Es ist ab Werk an und steht jetzt unter Einstellungen, Allgemein,
  statt als Haken auf der Seite Aufnahme.

## LocalScribe 2.1.3

- **Übergabe für Normalstation und Intensivstation zeigt wieder ein Ergebnis, wenn der Anbieter nicht OpenRouter ist.**
  Mit Noirdoc, IONOS, STACKIT oder einem Server im Haus gibt es die Ersteinschätzung von Jev nicht. In diesen beiden
  Bereichen blieb die Seite dann bei „Das Sprachmodell schreibt …“ stehen: Dokument, Sicherheitsnetz und Rückfragen
  kamen an, wurden aber weder gespeichert noch angezeigt. Der Bereich Notaufnahme und der Pflegebericht waren nicht
  betroffen.

## LocalScribe 2.1.2

- **Einstellungen und Stimmtraining passen wieder ins Fenster.** Unter „Einstellungen“, Reiter „Allgemein“, waren die
  Karten rechts abgeschnitten: Ein Ankreuzfeld mit langem Text machte die Seite breiter als das Fenster. Lange Texte an
  Ankreuzfeldern brechen jetzt um. Dasselbe galt im Reiter „Stimmtraining“ für die Karte „Aus eigenem Material lernen“
  und im kleinsten Fenster für die Reiter „LLM“ und „Prompts“, die Bereiche der Seite Übergabe und die Fußzeile im
  Verlauf. Ein Test prüft ab jetzt jede Seite in der Standardgröße und in der kleinsten Fenstergröße.

## LocalScribe 2.1.1

- **KI-Zeichen auch bei den Prompts in den Einstellungen.** Im Reiter „Prompts“ steht neben der Anweisung dasselbe
  Zeichen wie auf der Seite Aufnahme: Stichworte hinschreiben, klicken, und das Sprachmodell formuliert den Prompt
  aus. Einen fertigen Prompt macht es klarer, ohne den Inhalt zu ändern. Strg + Z holt den alten Text zurück.
- **Sprecher trennen ist wieder überall die Vorgabe.** Wo es einmal abgeschaltet wurde, etwa weil das Stimmmodell an
  dem Rechner fehlte, ist es mit diesem Update wieder an. Abschalten geht weiterhin.
- **Fachkorrektur wartet weniger.** Das erste Diktat nach dem Start braucht rund zwei Sekunden weniger, weil Lexikon
  und Namenserkennung schon beim Start geladen werden. Alltagstext ohne unbekanntes Wort (eine Mail, eine Notiz) geht
  gar nicht mehr an das Sprachmodell und kommt ohne Wartezeit. Jede Anfrage spart einen Blick in den Schlüsselspeicher.

## LocalScribe 2.1.0

- **Visite, Arztbrief und Pflegebericht neu geschrieben, für die Akte eines Krankenhauses.** Aus jedem Diktat entsteht
  jetzt ein Eintrag, auch aus einem kurzen; die Antwort „Nur Routine … Durchführungsnachweis“ gibt es nicht mehr.
  Genannte Normalbefunde und Verneinungen („kein Sturz“, „keine neuen Vorkommnisse“) bleiben stehen, ebenso
  Uhrzeiten, Namen und Funktion der Beteiligten, Lokalisation, Größe, Dosis und Dauer. Die Visite nennt, wer dabei war
  und warum die Behandlung im Krankenhaus weitergeht, wenn es gesagt wurde. Der Arztbrief hat eigene Abschnitte für
  Prozeduren, Diagnostik, Medikation bei Entlassung und Aufklärung; Nebendiagnosen stehen bei dem, was ihretwegen
  getan wurde. Wie bisher: nur was gesagt wurde, keine ergänzte Einheit, keine eigene Beurteilung.
- **„Nicht diktiert“.** Fehlt dem Eintrag etwas, das zu einer vollständigen Dokumentation gehört (beim Sturz etwa die
  Verletzungszeichen, bei der Visite die Beurteilung), steht es als Hinweis unter dem Ergebnis. Der Hinweis wird
  nicht mitkopiert, und ein Prompt mit Halte-Taste fügt ihn nicht ein.
- Glätten, Stichpunkte und Zusammenfassung lassen Zahlen, Arzneimittel und Namen ausdrücklich unverändert.
- Wer einen dieser Prompts selbst geändert hat, behält seinen Text; nur unveränderte werden ersetzt.

## LocalScribe 2.0.1

- Behoben: Schrieb das Modell nichts, weil im Text nichts für den Prompt stand (etwa ein Testsatz und „Visite“),
  meldete LocalScribe bei Noirdoc „Antwort des Servers hat ein unerwartetes Format“. Jetzt steht dort, dass das Modell
  nichts geschrieben hat. Mit einem Diktat, das etwas hergibt, kam das Ergebnis auch vorher.

## LocalScribe 2.0.0

- **Eine Liste „Anbieter“.** Unter Einstellungen, LLM, stehen OpenRouter, Noirdoc, IONOS, STACKIT, Ollama und LM Studio
  jetzt in einer einzigen Liste; darunter eigene Anbieter und „Eigene Adresse …“. Die zweite Liste „Server“ und
  „Speichern als …“ gibt es nicht mehr: Wählen, Schlüssel einfügen, speichern. Jeder Anbieter behält seinen Schlüssel.
- **Prompts heißen wieder Prompts** und haben einen eigenen Reiter in den Einstellungen. Je Prompt drei Haken: Knopf
  auf der Seite Aufnahme, in der Auswahlliste „Meine Prompts“, als Menüpunkt links angepinnt.
- **Seite Aufnahme:** Hinter den Knöpfen steht die Auswahlliste „Meine Prompts“. Darunter die Zeile „Eigener Prompt“:
  kurz hinschreiben, was aus dem Text werden soll, und „Ausführen“. Das Zeichen links daneben formuliert die kurze
  Eingabe zu einem vollständigen Prompt aus, passend zum Transkript; der Text bleibt änderbar. „In die Sammlung“
  merkt ihn.
- **Angepinnte Prompts** stehen als eigene Menüpunkte links. Dort aufnehmen, und nach dem Stopp schreibt LocalScribe
  das Ergebnis von selbst. Verlauf, Übergabe und Wortschatz lassen sich aus der Leiste nehmen (Einstellungen, Prompts).
- **Neue Aufnahme, neuer Fall:** Der Knopf steht jetzt neben der Überschrift, auch in den Listen.
- **Löschen ohne Umweg.** In „Gespeichert“ und „Fälle“ öffnet ein Klick; beim Überfahren stehen rechts ein Stift
  (umbenennen) und ein X (in den Papierkorb). Im Papierkorb entsprechend zurückholen und endgültig löschen.
- **Übergabe mit dem Bereich Pflege.** Neben Notaufnahme, Normalstation und Intensivstation gibt es Pflege: ein Knopf
  schreibt aus Text und Ablage den Pflegebericht. Ersteinschätzung, Sicherheitsnetz und Rückfragen gibt es dort nicht.
- **Weniger Text auf den Seiten.** Erklärtexte stehen nicht mehr unter den Überschriften und in den Karten, sondern
  beim Überfahren eines kleinen i daneben.
- Behoben: Das Mausrad über einem Auswahlfeld verstellte unbemerkt dessen Wert, zum Beispiel das Modell, wenn man die
  Seite rollte. Auswahlfelder reagieren jetzt nicht mehr auf das Rad; die Seite rollt weiter.
- Behoben: In den Listen „Gespeichert“ und „Fälle“ erschien bei langen Texten ein heller Rollbalken am unteren Rand.

## LocalScribe 1.8.1

- **Noirdoc als Anbieter.** Unter Einstellungen, LLM, steht in der Liste „Server“ jetzt Noirdoc (`api.noirdoc.de`,
  Verarbeitung in der EU). Wählen, Schlüssel einfügen, speichern: LocalScribe legt den Anbieter mit eigenem Schlüssel
  an und zeigt gleich, ob der Schlüssel gilt. Modelle der zwei Unteranbieter ohne Verschwiegenheitsverpflichtung
  bietet LocalScribe dort nicht an. Die Maskierung bei Noirdoc ist ab Werk aus; der Schutz von LocalScribe ersetzt
  Namen, Daten und Nummern wie bei jedem Server außerhalb. Die Bedingungen von Noirdoc schließen klinische Zwecke aus.
- **Modell wählen statt eintippen.** Bei OpenRouter und Noirdoc steht oben eine kurze Liste; die Vorgabe ist
  Gemini 4 Hydrogen mit wenig Nachdenken. „Modelle abrufen“ setzt darunter alles, was der Server meldet. Über „+“
  kommt ein eigener Modellname dazu, „Entfernen“ nimmt ihn wieder heraus. Wer schon ein Modell eingestellt hat,
  behält es.
- Gemessen an sechs erfundenen Diktaten (Visite, Pflegebericht): Gemini 4 Hydrogen braucht 5 bis 14 Sekunden je
  Auftrag, Gemini 3.1 Flash Lite 1 bis 4. Die **Fachkorrektur** hängt an jedem Diktat und nimmt deshalb bei
  OpenRouter und Noirdoc immer das schnelle Modell, egal was oben gewählt ist.
- Der Zusatz `@low` hinter einem Modellnamen (wenig Nachdenken) gilt jetzt bei jedem Server, nicht nur bei
  OpenRouter. Kennt ein Server die Angabe nicht, geht die Anfrage ohne sie hinaus.
- Behoben: Wer in der Liste „Server“ einen anderen Anbieter wählte, schickte beim Abrufen der Modelle den
  gespeicherten Schlüssel des bisherigen Anbieters mit, und „Speichern“ überschrieb dessen Eintrag. Jetzt bleibt
  jeder Schlüssel bei seinem Anbieter; ein Wechsel holt dessen Modell und Schlüssel zurück.
- Behoben: Auf der Seite LLM waren im üblichen Fenster die Knöpfe am rechten Rand abgeschnitten.

## LocalScribe 1.8.0

- **Seite Aufnahme neu gestaltet.** Im leeren Zustand stehen eine große Zeitanzeige, eine Wellenform und ein breiter
  Knopf „Aufnahme starten“. Das Mikrofon ist gezeichnet und sitzt mittig; der schiefe Punkt ist weg. Die Reiter
  stehen rechts neben der Überschrift. Wird das Fenster klein oder liegt oben ein Band, werden Zeit und Wellenform
  kleiner: Nichts überlappt, nichts wird abgeschnitten.
- **Laufende Aufnahme:** Über dem Text läuft die Zeit, daneben der Pegel der Stimme, das Neueste rechts in Lime. Der
  Knopf heißt „Stopp“ und ist orange, danach „Schreibt …“, bis der Rest geschrieben ist. Die Übergabe sieht gleich aus.
- **Zeichen vor den Menüpunkten.** Überschriften und Zeit stehen in der Schrift Space Grotesk; sie liegt bei.
- **Kein doppelter Download.** Startet LocalScribe aus einem zweiten Programmordner desselben Windows-Kontos, benutzt
  es die Modelle, die der erste schon hat (Sprachmodell, Sprechertrennung, Namenserkennung). Jeder Programmordner
  merkt seinen Modellordner dafür im Datenordner vor (`modellorte.txt`).
- **Die Namenserkennung lädt von selbst.** Ist ein Server außerhalb des Rechners eingestellt, der Schutz an und die
  Namenserkennung fehlt (kleines Paket), lädt LocalScribe sie nach dem Start einmal (293 MB); der Stand steht unten
  links. Ein Auftrag, der in dieser Zeit geklickt wird, wartet und startet danach von selbst, statt mit einer
  Fehlermeldung zu enden. Die Regel bleibt: Ohne Namenserkennung geht nichts an einen Server außerhalb.
- Behoben: Nach einer Aufnahme stand auf der Seite Aufnahme „dann Auswerten“, obwohl es diesen Knopf dort nicht gibt.

## LocalScribe 1.7.1

- **Seite Aufnahme: vier Aufträge für die Klinik.** Unter dem Transkript stehen jetzt **Visite**, **Meeting-Protokoll**,
  **Arztbrief** und **Pflegebericht**, in dieser Reihenfolge. Glätten und Zusammenfassung stehen dort nicht mehr. Als
  Aufträge bleiben beide erhalten (Glätten behält die Taste F8) und lassen sich unter Einstellungen, LLM, wieder
  ankreuzen. Wer seine Auswahl schon selbst geändert hatte, behält sie und bekommt die zwei neuen dazu.
- **Visite** schreibt aus dem Gesagten einen Visiteneintrag nach dem SOAP-Schema: Subjektiv (was die Patientin oder
  der Patient schildert), Objektiv (Befund und Werte), Beurteilung (wie gesagt), Plan (Anordnungen als Liste).
- **Pflegebericht** schreibt einen Eintrag für den Verlaufsbericht der Pflege: je Vorgang Beobachtung, Maßnahme,
  Wirkung und Weitergabe, sachlich und ohne Wertung, Aussagen wörtlich in Anführungszeichen. Routine ohne
  Besonderheit und Floskeln wie „o. B.“ fallen weg. Bei Sturz, Wunde, Schmerz, Fixierung oder Medikationsfehler
  steht am Ende, welches Blatt zusätzlich auszufüllen ist. Pflegediagnosen, Ziele und Maßnahmen schlägt der Auftrag
  nicht vor: Die Einschätzung bleibt bei der Pflegefachperson.
- Beide übernehmen nur, was gesagt wurde, und kennzeichnen mögliche Hörfehler bei Arzneimitteln, Zahlen und
  Einheiten mit `[unklar: …]`, statt sie stillschweigend zu ändern. Die Ergebnisse sind Entwürfe und vor jeder
  Verwendung zu prüfen.
- Messprotokoll: Zeit vom Ende des Diktats bis zum Text für 5 bis 60 Sekunden Ton (`werkzeug/messen/latenz.py`).

## LocalScribe 1.7.0

- **Profile für mehrere Personen an einem Programmordner.** Liegt LocalScribe auf einem Netzlaufwerk, steht unten
  links im Fenster, wer diktiert: „Dieser Rechner“ oder ein Profil. Ein Klick wählt ein Profil oder legt eines an.
  Ein Profil enthält Wörterbuch, Wortschatz, Textbausteine, Aufträge, Tasten und das Stimmtraining mit seinen
  Aufnahmen. Es liegt im Programmordner unter `profile\<Name>` und folgt der Person an jeden Rechner, der LocalScribe
  von dort startet; der Rechner rechnet weiter selbst. Die Wahl merkt sich jeder Rechner je Windows-Konto: Am eigenen
  Konto wählt man einmal, an einem Stationskonto wechselt man mit einem Klick, auch über das Symbol neben der Uhr.
  Für einen einzelnen Rechner lässt sich das unter Einstellungen einschalten; sonst sieht man davon nichts.
- **Was auf dem Rechner bleibt:** Verlauf, Fälle, Protokoll, Mikrofon, Server und Schlüssel. Profile haben kein
  Passwort: Wer den Programmordner starten darf, kann jedes Profil wählen.
- **Programmordner nicht erreichbar:** LocalScribe arbeitet mit der letzten Kopie auf dem Rechner weiter und führt
  Änderungen und Aufnahmen zusammen, sobald der Ordner wieder da ist. Nutzen zwei Rechner gleichzeitig dasselbe
  Profil, bleiben die Ergänzungen beider erhalten.
- „Profil sichern“ und „Profil zurückholen“ gelten für das gewählte Profil.

## LocalScribe 1.6.1

- **Update unten links im Fenster.** Dort steht jetzt die laufende Fassung. Ein Klick fragt bei GitHub nach einer
  neueren. Gibt es eine, steht dort „Update“ mit der Nummer: Ein Klick lädt nur die geänderten Dateien und richtet
  die neue Fassung neben der laufenden ein, danach steht dort „Neu starten“. Hat jemand an einem anderen Rechner
  am selben Ordner aktualisiert, erscheint „Neu starten“ von selbst. Der Weg über Einstellungen bleibt; dort steht
  weiter, was neu ist.
- **Tägliche Nachfrage, wenn gewünscht.** Neu in den Einstellungen: „Einmal am Tag von selbst nach Updates fragen“.
  Ab Werk aus: Ohne diesen Schalter fragt die App wie bisher nur auf Klick im Netz nach.
- Werkzeug für das Nachtraining auf die eigene Stimme (`werkzeug/training/stimme.py`, `stimme_messen.py`): liest
  die Aufnahmen des Stimmtrainings, trainiert auf der eigenen Grafikkarte nur den kleinen Schreibteil des
  Sprachmodells und misst mit den Prüfsätzen, was 5, 10, 20, 40 Minuten bringen. Noch nicht Teil der App; der
  Probelauf mit einer künstlichen Stimme steht im Messprotokoll.

## LocalScribe 1.6.0

- **Stimmtraining mit neuen Sätzen und Fachrichtung.** Die Übungssätze sind neu geschrieben. Zuerst kommt ein
  **Grundstock** für alle (etwa 9 Minuten: Zahlen, Einheiten, Dosierungen, Vitalwerte, häufige Arzneimittel und
  Wendungen), danach die gewählte **Fachrichtung** mit jeweils gut 30 Minuten: **Notfallmedizin** und **Innere Medizin
  und Nephrologie**; weitere Fächer folgen. Jede Fachrichtung enthält Sätze, wie Ärztinnen und Ärzte sie diktieren
  oder übergeben, Sätze aus dem Gespräch mit Patientinnen und Patienten und Sätze aus der Organisation. Die
  Reihenfolge ist so gewählt, dass jeder nächste Satz möglichst viele neue Laute und Fachwörter bringt: Auch fünf
  Minuten lohnen sich. Die Fachrichtung merkt sich die App.
- **Warum neu:** Ein Teil der bisherigen Sätze deckte sich mit den Diktaten, an denen die Erkennung gemessen wird.
  Die neuen Sätze sind von allen Messungen getrennt. Die früheren Themen bleiben für Fächer ohne neue Sätze
  wählbar, ohne die zwölf Sätze, die sich überschnitten.
- **Messen, was das Vorlesen bringt.** „Messen …“ liest 40 Prüfsätze vor, die im Training nie vorkommen, und zeigt
  deine Wortfehlerquote. Einmal vor dem Training, später wieder: Die Zeile „Messungen“ zeigt den Verlauf.
- **Der Ton der Übungssätze wird ohne Haken aufgehoben** (nur diese erfundenen Sätze, nie Diktate), damit das
  Sprachmodell später auf die eigene Stimme nachtrainiert werden kann. „Alle löschen“ entfernt sie.
- **Profil sichern.** Unter Einstellungen schreibt „Profil sichern …“ Wörterbuch, gelernten Wortschatz,
  Textbausteine, Aufträge, Tasten, Server und die Stimmaufnahmen in eine Datei (`.lsprofil`); „Profil zurückholen …“
  liest sie an diesem oder einem anderen Rechner wieder ein. Nur die Einstellungen als JSON gehen weiter. Updates
  fassen das Profil nicht an.
- Behoben: „Aus Datei zurückholen“ übernahm die Einstellungen seit 1.3.0 erst nach einem Neustart und zeigte keine
  Bestätigung.
- Behoben: Übungssätze mit vielen Zahlen wurden manchmal als „passt nicht zum Satz“ abgelehnt, weil die Erkennung
  Ziffern schreibt und der Satz Zahlwörter enthält.

## LocalScribe 1.5.0

- **Übergabe in drei Rahmen: Notaufnahme, Station, Intensiv.** Oben rechts wählbar; Notaufnahme ist die Vorgabe, die
  letzte Wahl gilt für den nächsten Fall. Jeder Rahmen stellt Jev eigene Fragen und gibt dem Sprachmodell einen eigenen
  Auftrag:
  - **Station:** Tages-Check statt Ersteinschätzung. Droht eine Verschlechterung, ist eine Entlassung in 48 Stunden
    realistisch, Sepsis-Screening; darunter „heute prüfen“: Laborkontrolle, Antibiotika, Medikation,
    Thromboseprophylaxe, Zugänge und Katheter, Mobilisation, Delir und Sturz, Sozialdienst, Konsil, Therapieziel.
    Das Sprachmodell schreibt einen Visiteneintrag (Verlauf, Befund, Beurteilung, Procedere, Diagnosen, Medikation
    mit dem, was heute geändert wurde).
  - **Intensiv:** Droht eine Eskalation, verlegbar in 24 Stunden, Aufwach- und Atemversuch, Extubation absehbar;
    „heute prüfen“: Sedierung, Antiinfektiva, Nierenersatz, Negativbilanz, Ernährung, Thromboseprophylaxe,
    Ulkusprophylaxe, Katheter, Frühmobilisation, Delir-Screening, Therapieziel und Angehörige. Das Sprachmodell
    schreibt eine Übergabe nach Organsystemen mit Tageszielen und statt der Patienteninfo einen Text für Angehörige.
  - Sicherheitsnetz und Rückfragen richten sich nach dem Rahmen: auf Station nach Medikation, Entlassung und
    Verschlechterung, auf Intensiv nach Dosen, Raten, Vorzeichen und Tagesroutine.
- **Hörfehler werden gemeldet statt übernommen.** Alle drei Aufträge weisen das Sprachmodell an, verhörte Arzneimittel,
  Dosen, Einheiten und fehlende Vorzeichen im Sicherheitsnetz zu nennen und nicht stillschweigend zu korrigieren.
- **Arztbrief dreimal so schnell.** Bei OpenRouter schreibt jetzt Gemini 3.8 Flash mit wenig Nachdenken: rund 15
  statt 45 Sekunden, in der Messung mit denselben gemeldeten Hörfehlern wie bisher Gemini 3.1 Pro. Unter
  Einstellungen, LLM, „Modell für Brief und Übergabe“ stehen Standard, Gründlich (Gemini 3.1 Pro) und Schnell
  (Gemini 3.6 Flash) zur Wahl; ein eigener Modellname geht weiter. Neu: Der Zusatz `@low` hinter einem Modellnamen
  lässt ein denkendes Modell bei OpenRouter weniger nachdenken.
- **Rat zum Modell je Anbieter.** Unter der Server-Adresse steht, welches Modell sich dort bewährt hat (OpenRouter,
  IONOS, STACKIT, eigener Rechner). STACKIT AI Model Serving ist als Anbieter vorbelegt.
- **Sprachmodell: nur noch Deutsch und Mehrsprachig.** Das zweite deutsche Modell („genauer und langsamer“) ist
  entfernt: Seit der neuen Nachbearbeitung war es auf den eigenen Diktaten nicht mehr genauer (18,7 % gegenüber
  18,0 % Wortfehler), aber etwa halb so schnell. Wer es gewählt hatte, steht jetzt auf Deutsch.
- **Sprecher trennen ist ab Werk an** (Aufnahme, Datei, Übergabe). Bei nur einer Stimme bleibt der Text, wie er ist.
  Das Häkchen schaltet es ab. Fehlt das Stimmmodell (26 MB), wird es beim ersten Öffnen der Seite geholt.
- Beim „Neu erzeugen“ zeigen die Blöcke den Wartetext statt der alten Fassung.

## LocalScribe 1.4.0

- **Übergabe ist wieder ein eigener Menüpunkt** (vorher „Visite & Übergabe“ als Auftrag auf der Seite Aufnahme), jetzt
  mit einer **Ablage** für den Fall. Jede beantwortete Rückfrage und jeder Text, den du mit „Zur Ablage legen“
  beiseitelegst, ist ein Eintrag; ein Klick zeigt, ändert oder entfernt ihn. Ausgewertet wird immer alles zusammen.
- **Rückfragen direkt beantworten.** Unter jeder Rückfrage des Modells steht ein Feld: Antwort eintragen, „Ablegen“.
  Der Knopf „Auswerten“ heißt danach „Neu erzeugen“ und berücksichtigt Antworten und neue Einträge.
- **Aufnahme aufgeräumt.** Leer zeigt die Seite nur einen großen Aufnahmeknopf und „Datei laden“. Nach der Aufnahme
  steht das gespeicherte Transkript da, darunter drei Aufträge: Glätten, Zusammenfassung, Meeting-Protokoll. Welche
  Aufträge dort stehen, bestimmt ein Haken je Auftrag unter Einstellungen, LLM.
- **Zusammenfassung** schreibt bei einem Patientengespräch eine knappe klinische Dokumentation (Anlass, Anamnese,
  Befunde, Beurteilung, Vorgehen), sonst fünf bis acht Sätze. **Meeting-Protokoll** ist auf Besprechungen zugeschnitten.
  Wer die beiden Texte nicht geändert hat, bekommt die neuen.
- **Wörterbuch: eine Liste statt zwei.** Das Feld „Meine Begriffe“ ist weg. Wer nur die richtige Schreibweise kennt,
  klickt „Hinzufügen“ und füllt nur die rechte Spalte aus; links steht dann „(am Klang)“. Vorhandene Begriffe stehen
  als solche Zeilen in der Liste.
- **Stimmtraining kompakter:** Vorlesen, aus eigenem Material lernen (Aufnahmen mit Transkript, eigene Texte),
  Haken für das Nachtraining.
- Fälle aus 1.3.0 liegen unter Übergabe, „Fälle“. Die Seite Aufnahme führt ab jetzt eine eigene Liste.
- Behoben: Ergebnisblöcke konnten in kleinen Fenstern zusammengedrückt werden.

## LocalScribe 1.3.0

- **Vier Menüpunkte statt acht.** Verlauf, Aufnahme, Wortschatz, Einstellungen. Wörterbuch, Stimmtraining und
  Textbausteine sind Reiter unter „Wortschatz“. „Aufnahme“ und „Datei“ sind eine Seite: aufnehmen oder über „Datei …“
  eine Audio- oder Videodatei laden. „Visite & Übergabe“ ist keine eigene Seite mehr, sondern ein Auftrag.
- **Aufträge unter dem Text.** Nach der Aufnahme stehen unter dem Text die Aufträge als Knöpfe: Arztbrief,
  Zusammenfassung, Meeting-Protokoll, Stichpunkte, E-Mail, Glätten, Visite & Übergabe und alle eigenen Prompts aus den
  Einstellungen. Ein Klick, das Ergebnis erscheint darunter als Block mit „Kopieren“. Mehrere Aufträge nacheinander
  gehen; alles wird mit dem Text unter „Gespeichert“ abgelegt. Drei Aufträge sind neu (Arztbrief, Zusammenfassung,
  Meeting-Protokoll) und werden bei vorhandenen Einstellungen einmal ergänzt.
- **Einstellungen gehen nicht mehr verloren.** Vor jedem Wechsel der Fassung legt LocalScribe eine Kopie der
  Einstellungen im Datenordner ab (Ordner `sicherung`, die letzten zehn). Unter Einstellungen gibt es „In Datei
  sichern“ und „Aus Datei zurückholen“, etwa für einen anderen Rechner. API-Schlüssel stehen nicht in der Datei; sie
  liegen im Schlüsselspeicher von Windows.
- **Neues Erscheinungsbild.** Halb durchsichtige Karten vor einem dunklen Grund mit weichen Lichtflecken, rundere
  Formen, Reiter als Pillen. Das Fenster selbst bleibt undurchsichtig, damit es auf jedem Windows gleich aussieht.
- Nicht fertig transkribierte Aufnahmen bietet jetzt die Seite Aufnahme zum Nachholen an.

## LocalScribe 1.2.1

- **„Was ist neu“ vor dem Update zeigte nichts an.** Unter Windows gebaute Pakete haben andere Zeilenenden; daran
  scheiterte das Lesen der Änderungen aus dem Paket. Behoben auf beiden Seiten: beim Lesen und beim Bauen.
- Zugleich das erste Update auf dem neuen Weg: von 1.2.0 aus lädt LocalScribe nur die geänderten Dateien, richtet 1.2.1
  neben der laufenden Fassung ein und startet sie beim nächsten Mal.

## LocalScribe 1.2.0

- **Updates, während LocalScribe läuft, auch für viele Rechner an einem Ordner.** Ein Update ersetzt nichts mehr. Die
  neue Fassung kommt in einen eigenen Ordner (`fassungen\<Nummer>`), die Datei `aktuell.txt` nennt ihre Nummer, und
  `LocalScribe.exe` startet beim nächsten Mal diese Fassung. Niemand muss LocalScribe dafür beenden: nicht am eigenen
  Rechner und nicht an den anderen, wenn der Ordner auf einem gemeinsamen Laufwerk liegt. Jeder Rechner übernimmt die
  neue Fassung bei seinem nächsten Start. Bis dahin steht im Fenster eine schmale Leiste mit „Jetzt neu starten“;
  nichts springt auf. Ältere Fassungen räumt LocalScribe weg, sobald niemand mehr daraus arbeitet.
- **Was ist neu.** Vor dem Update zeigt „Was ist neu in …“ die Änderungen der neuen Fassung, gelesen aus dem Paket.
  Nach dem Update weist das Fenster einmal darauf hin. Jederzeit: Einstellungen, ganz unten, „Was ist neu“. Im
  Programmordner liegt dasselbe als `NEUES.txt`.
- **Zentral gepflegt.** Wer im Programmordner nichts anlegen darf, sieht das beim Suchen nach Updates und bekommt die
  neue Fassung, sobald jemand mit Schreibrecht sie eingerichtet hat.
- **Einmalig zu beachten:** Das Update von 1.1.1 oder älter auf 1.2.0 läuft noch auf dem alten Weg (LocalScribe
  beendet sich und tauscht den Ordner). Auf einem gemeinsamen Laufwerk müssen dafür einmal alle LocalScribe beenden.
  Ab 1.2.0 ist das vorbei.
- **Gemessen, nicht eingebaut.** medBERT als Schiedsrichter bringt an den fünf eigenen Diktaten 8,3 → 8,0 % und bleibt
  draußen (133 MB für einen Fehler weniger). Dasselbe Diktat in drei Geschwindigkeiten erkennen und abstimmen lassen:
  16,6 → 15,7 % an neun echten Diktaten, bei dreifacher Rechenzeit. Einzelheiten in `werkzeug/messen/ERGEBNIS.md`.

## LocalScribe 1.1.1

- **Visite & Übergabe aufgeräumt.** Die große Aufnahmekarte ist weg: oben eine schmale Leiste mit Fallbezeichnung,
  Aufnahmeknopf (zeigt beim Aufnehmen die Zeit), „Sprecher trennen“ und „Auswerten“. Der Text nimmt die ganze Breite ein
  und tritt zurück, sobald ein Ergebnis da ist. Darunter stehen Ersteinschätzung, Sicherheitsnetz und gezielte
  Rückfragen gleich breit nebeneinander, darunter der Arztbrief, daneben Kodierung und Patienteninfo. Die
  Ersteinschätzung ist kompakter: Kärtchen für Versorgungspfad, Fallführung und Bett, darunter nur, was ab 70 %
  vorgeschlagen wird; der Rest in einer Zeile. Im schmalen Fenster werden aus drei Spalten zwei.
- **Prompt für Visite & Übergabe im Reiter LLM.** Modell für den Arztbrief, Hausregeln für Jev und der Prompt stehen
  jetzt in den Einstellungen unter LLM, unter den übrigen Prompts.
- **Gemessen, noch nicht eingebaut: medBERT als Schiedsrichter.** Ein deutsches medizinisches Sprachmodell
  (medBERT.de, 109 Mio. Parameter) bewertet die Alternativen, die die Spracherkennung selbst für ein Wort hatte. An
  neun echten Diktaten (33 Minuten) sinkt die Wortfehlerrate damit von 15,7 % auf 15,2 %; Einzelheiten in
  `werkzeug/messen/ERGEBNIS.md`.

## LocalScribe 1.1.0

- **Visite & Übergabe neu gebaut.** Links ein Aufnahmeknopf wie auf der Seite Aufnahme, auf Wunsch mit „Sprecher
  trennen“; der Text läuft mit und lässt sich nach dem Stopp korrigieren. „Auswerten“ startet zwei Modelle
  nebeneinander. Jev (TypeSafe, über OpenRouter) gibt eine Ersteinschätzung als Wahrscheinlichkeiten: Notaufnahme oder
  Notdienstpraxis, Schockraum-Kriterien, fallführende Abteilung, Bett suchen und wo, EKG, Zugang, Labor mit Profil,
  Monitoring, Bildgebung. Gemini 3.1 Pro schreibt Arztbrief-Entwurf, Sicherheitsnetz und drei gezielte Rückfragen.
  Jeder Teil steht in einem eigenen Block mit „Kopieren“: Anamnese offen, Befund und der Rest zum Aufklappen, Kodierung
  und Patienteninfo eingeklappt. Die englische Zusammenfassung entfällt. Gemessen an einem erfundenen Fall: Jev nach
  0,4 bis 4 Sekunden, der Arztbrief nach rund 36 Sekunden. Mit einem Sprachmodell im eigenen Haus entfällt die
  Ersteinschätzung, der Arztbrief kommt dann von diesem Modell. Weiterhin ein experimenteller Modus, kein Medizinprodukt.
- **Fälle umbenennen** in der Fallliste; der Name ist die Fallbezeichnung über dem Text.
- **LLM in den Einstellungen.** Die Seite „KI-Nachbearbeitung“ ist jetzt der Reiter „LLM“ in den Einstellungen. Dort
  stehen auch das Modell für den Arztbrief und optionale Hausregeln für die Ersteinschätzung.
- **Tasten per Druck festlegen.** In ein Tastenfeld klicken, Kombination drücken, speichern. Entf leert, Esc bricht ab.
- **„Disney“ statt „Dyspnoe“.** Bei einem Sprecher schrieb das Sprachmodell „Disney“. Weil es das Wort gibt, griff die
  Klangsuche nicht. Solche echten Wörter werden jetzt im klinischen Satz ersetzt („Keine Disney, kein Fieber“ wird
  „Keine Dyspnoe“), sonst nicht („Disney Plus“ bleibt). Aufgenommen ist bisher dieses eine beobachtete Paar.

## LocalScribe 1.0.0

Erste Fassung mit der Nummer 1.0.

- **Update per Klick**: Einstellungen, ganz unten „Nach Updates suchen“. LocalScribe fragt bei GitHub nach der
  neuesten Fassung, vergleicht sie Datei für Datei mit der installierten und lädt nur, was sich geändert hat
  (von 0.15.2 auf 1.0.0: 4 Dateien, rund 12 statt 112 MB). Danach ersetzt es den Programmordner und startet neu. Von selbst fragt
  die App nie nach. Erreicht der Rechner GitHub nicht, wie oft in Kliniken, bleibt der Weg über die ZIP-Datei.
- **Vergleichswerte ohne Produktnamen**: Handbuch, Webseite und Dokumentation nennen die drei zum Vergleich gemessenen
  Cloud-Dienste nicht mehr beim Namen. Die Messung ist klein (fünf Diktate, ein Sprecher).
- Handbuch und technische Dokumentation durchgesehen. Neu darin: Lässt sich der Programmordner auf einem Netzlaufwerk
  nicht löschen, hilft ein Neustart des Rechners und sofortiges Löschen danach. So beobachtet auf einem Klinikrechner;
  welcher Prozess die Dateien dort festhielt, ist nicht geklärt.
- Was LocalScribe kann: Diktieren per Taste in jedes Textfeld, lange Aufnahmen mit Live-Text, Dateien transkribieren,
  Sprecher trennen, Wörterbuch und Stimmtraining, Textbausteine, auf Wunsch Nachbearbeitung durch ein eigenes
  Sprachmodell. Die Spracherkennung läuft auf dem eigenen Rechner, ohne Grafikkarte und ohne Adminrechte.
  Gemessen: 8,3 % Wortfehlerrate an fünf ärztlichen Diktaten eines Sprechers, 2 Sekunden für 45 Sekunden Diktat.
- Noch nicht enthalten: Nachtraining des Sprachmodells auf die eigene Stimme. Das Stimmtraining sammelt dafür auf
  Wunsch die vorgelesenen Übungssätze.

## LocalScribe 0.15.2

- **Schutz vor dem Versand nachgeprüft und verschärft**: Geht Text an ein Sprachmodell außerhalb des Rechners,
  ersetzt LocalScribe persönliche Angaben durch Platzhalter. Nachgemessen an 17 erfundenen klinischen Sätzen mit 34
  Angaben: Mit der Namenserkennung wurden alle 34 ersetzt, mit den Regeln allein nur 20. Deshalb gilt jetzt: **Fehlt
  die Namenserkennung auf dem Rechner, wird nichts gesendet.** Vorher ging der Text dann nur mit den Regeln geschützt
  hinaus. Die Namenserkennung (293 MB) liegt jetzt im Komplettpaket (rund 1,3 GB).
- Namen aus mehreren Wörtern hinter Anrede oder Titel („Frau Aylin Demirci“) ersetzen auch die Regeln jetzt ganz.
- Beenden ist endgültig: Drei Sekunden nach „Beenden“ ist der Prozess in jedem Fall weg, damit kein unsichtbarer
  Rest den Programmordner festhält.

## LocalScribe 0.15.1

- **Ordner ließ sich nicht löschen, LocalScribe.exe tauchte wieder auf**: Ursache war eine Fassung, die im
  Hintergrund aus dem alten Ordner weiterlief. Startete man die neue aus einem anderen Ordner, ging nur das Fenster
  der alten auf. Jetzt merkt LocalScribe beim Start, dass es schon aus einem anderen Ordner läuft, nennt beide
  Ordner und beendet auf Wunsch die andere Fassung. Danach ist der alte Ordner frei.
- Autostart und vorhandene Verknüpfungen zeigen nach einem Umzug von selbst auf den Ordner, aus dem die App läuft.
  Vorher starteten sie weiter die alte Fassung.
- Unter Einstellungen, „Über LocalScribe“ steht, aus welchem Ordner die App läuft und wo ihre Daten liegen.

## LocalScribe 0.15.0

- **Sprecher trennen, neues Verfahren**: Die App erkennt Sprecherwechsel jetzt auch ohne Sprechpause. Dafür hört
  das Segmentierungsmodell von pyannote mit (6 MB, liegt der App bei, läuft auf dem Prozessor, ohne PyTorch), und
  jedes Wort wird über seinen Zeitpunkt einer Stimme zugeordnet. Bisher bekam jedes Stück zwischen zwei
  Sprechpausen genau einen Sprecher. Gemessen: 93 statt 89 % richtig zugeordnete Sprechzeit bei Interviews, 81 statt
  75 % am Telefon; die Zahl der Sprecher stimmt bei 8 statt 5 von 10 und bei 10 statt 8 von 12 Aufnahmen. Auch wer
  nur kurz spricht, kann jetzt ein eigener Sprecher sein (ab drei Sekunden und zwei Prozent der Redezeit).
- **by cemmec.ai**: Im Fenster steht, von wem LocalScribe ist; unter Einstellungen, „Über LocalScribe“ führen Verweise
  zu cemmec.ai und zu LinkedIn für Support, Rückfragen und Änderungswünsche. Auch im Handbuch und im README.

## LocalScribe 0.14.6

- **Update aus ZIP repariert**: Lag der Programmordner in einem Pfad mit Umlauten (zum Beispiel `Oberärzte`), fand
  das Tausch-Skript ihn nicht, das Update scheiterte nach einer Minute und die App startete nicht wieder. Die Pfade
  gehen jetzt unabhängig von der Codepage an das Skript.
- Beim Aktualisieren und Entfernen poppt kein schwarzes Fenster mehr auf. Vorher erschien während des Wartens jede
  Sekunde eines.
- Wer von 0.14.3 bis 0.14.5 kommt und Umlaute im Pfad hat: dieses eine Mal noch von Hand in einen neuen Ordner
  entpacken, danach funktioniert das Update aus der App.

## LocalScribe 0.14.5

- **Aufnahme mit Live-Vorschau**: Schon beim Sprechen steht der Text grau da und wächst etwa jede Sekunde mit; nach
  der Sprechpause wird daraus der gültige Text. Das Endergebnis ist dasselbe wie ohne Vorschau (gemessen), die
  Genauigkeit ändert sich nicht.
- **Eigene Fassung je Programmordner** (Einstellungen, „Daten in diesem Programmordner ablegen“): Einstellungen,
  Verlauf, Wörterbuch und Gelerntes liegen dann im Ordner `daten` neben dem Programm statt im Windows-Konto. Für
  Rechner, an denen sich mehrere ein Konto teilen.
- **Gemeinsamer Modellordner** (Einstellungen, „Modellordner“): Die Sprachmodelle müssen nicht in jedem
  Programmordner liegen. Ohne Einstellung genügt ein Ordner `modelle` neben den Programmordnern.
- Webseite, README und Handbuch zeigen vorn die Messwerte und den Download der aktuellen Version.

## LocalScribe 0.14.4

- **Sprecher trennen ohne Internet**: Das Komplettpaket bringt jetzt auch das Stimmmodell (26 MB) mit. Bisher wurde
  es beim Einschalten nachgeladen; in Netzen, die Downloads sperren, blieb die Aufnahme dadurch nach dem Stopp bei
  „Schreibe den Rest fertig“ hängen.
- Fehlt das Stimmmodell, läuft die Aufnahme sofort ohne Sprecherzeilen durch und sagt das, statt bei jeder Äußerung
  auf das Netz zu warten.
- Update aus ZIP: Modelle, die das neue Paket nicht mitbringt, werden einzeln aus der alten Fassung übernommen.

## LocalScribe 0.14.3

- **Aktualisieren aus der App**: Einstellungen, ganz unten „Aus ZIP-Datei aktualisieren“. ZIP der neuen Fassung
  auswählen, LocalScribe ersetzt den Programmordner und startet neu. Das kleine Paket genügt: Liegt das Sprachmodell
  im Programmordner, wandert es mit. Einstellungen, Verlauf und Wörterbuch bleiben.
- **Entfernen aus der App**: „LocalScribe entfernen“ löscht Verknüpfungen, Autostart und Programmordner, auf Wunsch
  auch die eigenen Daten und gespeicherten Schlüssel.
- Lässt ein Netzwerkordner das Ersetzen oder Löschen nicht zu, sagt die App das vorher, statt halb fertig zu werden.
- Handbuch und technische Dokumentation beschreiben Aktualisieren und Entfernen, auch von Hand.

## LocalScribe 0.14.2

- **Komplettpaket** `LocalScribe-…-windows-komplett.zip` (rund 1 GB): Das Sprachmodell liegt schon im Ordner, die
  App braucht kein Internet. Gedacht für Klinikrechner, deren Netz den Download des Modells sperrt. Das kleine Paket
  (rund 100 MB) gibt es weiter.
- Scheitert der Download des Sprachmodells, zeigt das Fenster jetzt den Grund im Klartext, mit den Knöpfen „Erneut
  versuchen“, „Komplettpaket herunterladen“ und „Protokoll öffnen“. Bisher stand dort nur „Modellfehler“.
- Einstellungen, Verlauf und Protokoll bleiben im eigenen Benutzerkonto (`%LOCALAPPDATA%\LocalScribe`), auch wenn
  das Programm auf einem Netzlaufwerk liegt. Lässt sich dort nicht schreiben, weicht die App selbst aus.
- Im Programmordner liegen keine Markdown-Dateien mehr: `LIESMICH.txt`, das Handbuch als PDF, Lizenzen als Text.
  Die technische Dokumentation gibt es als PDF und online.

## LocalScribe 0.14.1

- „Visite & Übergabe“ ist als **experimenteller Modus für Benchmarking** beschriftet: Er soll Messwerte liefern, mit
  denen ein Haus entscheidet, ob sich eine eigene Entwicklung unter der Inhouse-Ausnahme (Art. 5 Abs. 5 MDR) lohnt.
- Handbuch und technische Dokumentation heben die Benchmark-Ergebnisse hervor und beschreiben, wie sich ein
  Sprachmodell im eigenen Haus anschließen lässt (Rechner mit Grafikkarte, zum Beispiel über Ollama oder LM Studio).
- Stimmtraining: Die Beschriftung sagt jetzt unmissverständlich, dass nur die angezeigten, erfundenen Übungssätze
  aufgehoben werden können, nie Diktate.

## LocalScribe 0.14.0

- **Visite & Übergabe** (neuer Bereich, aus WacheNG übernommen): Fall diktieren oder tippen, ein Sprachmodell erzeugt
  daraus einen Arztbrief-Entwurf, ein Sicherheitsnetz, drei gezielte Rückfragen, einen Kodiervorschlag und eine
  Patienteninfo, jeweils zum Kopieren. Mit „Neuer Patient“, „Fallliste“ und „Papierkorb“; jede Eingabe wird
  gesichert, Löschen führt zuerst in den Papierkorb. Die Anweisung an das Sprachmodell steht unter Einstellungen und
  ist änderbar. Liegt das Sprachmodell außerhalb des Rechners, sieht es nur die geschützte Fassung ohne Namen und
  Daten. **Nur für Forschung, Lehre und den Vergleich von Modellen; kein Medizinprodukt.**
- **Schlanker**: Der Download hat 101 statt 123 MB, entpackt 246 statt 302 MB (ungenutzte Qt-Teile für 3D, Web und
  PDF und ein ungenutzter Lader entfernt); toter Code ist gestrichen.
- **Material für ein Nachtraining**: Das Stimmtraining kann die vorgelesenen, erfundenen Sätze als Ton aufheben
  (ab Werk aus, nie Diktate). Ob ein Nachtraining auf die eigene Stimme hilft, ist noch nicht gemessen.
- Geprüft und nicht übernommen: ein kleineres Sprachmodell mit 655 MB (4 Bit). Es ist an echten Diktaten
  schlechter (10,0 % statt 9,0 %, Corti 17,4 % statt 16,6 %) und 1,8-mal langsamer.
- Handbuch mit den Abschnitten „Visite & Übergabe“ und „Wie gut und wie schnell“ (Messwerte); technische
  Dokumentation erweitert.

## LocalScribe 0.13.0

- **Aus Aufnahme mit Transkript lernen** (Seite Stimmtraining): Tondateien auswählen, das Transkript liegt als
  Textdatei mit gleichem Namen daneben oder wird im zweiten Schritt gewählt. LocalScribe erkennt die Aufnahme,
  vergleicht mit dem Transkript und lernt Verhörer fürs Wörterbuch und Fachwörter für den Wortschatz. Der Ton wird
  nur gelesen und nirgends gespeichert.
- **„Aufnahmen aufheben“ gibt es nicht mehr.** Das Stimmtraining speichert keinen Ton, auch nicht auf Wunsch.
  Liegen aus einer früheren Version noch Aufnahmen vor, zeigt die Seite sie zum Löschen an.
- „Aus eigenen Texten lernen“ und der gelernte Wortschatz stehen jetzt auf der Seite Stimmtraining; dort ist alles
  beisammen, womit die App dazulernt.
- Neu: technische Dokumentation (`docs/TECHNIK.md`) mit Aufbau, Datenablage, Netzwerkverbindungen, Verteilung ohne
  Internet und Prüfwegen. Handbuch überarbeitet.

## LocalScribe 0.12.1

- **Rund dreimal so schnell.** Encoder und Decoder des Sprachmodells haben je eigene Rechen-Threads; in der
  Voreinstellung der Laufzeitbibliothek drehten beide nach getaner Arbeit weiter und nahmen sich gegenseitig die
  Kerne weg. Abgestellt. Gemessen auf einem i7-13700KF an 45 Sekunden Diktat: Encoder 3,2 → 0,9 s, einfaches
  Dekodieren 0,75 → 0,17 s, Dekodieren mit Wortschatz 1,7 → 0,6 s. Die Erkennung ist damit trotz Wortschatz
  schneller als vorher ohne. An der Genauigkeit ändert das nichts (Corti: 11,1 %).
- Diktierte Satzzeichen (Punkt, Komma, Doppelpunkt …) stehen immer im Wortschatz und kleben seltener am Vorwort.
- Fachgebiets-Pakete als fertiger Wortschatz gemessen und verworfen (kein Gewinn, `werkzeug/messen/ERGEBNIS.md`).

## LocalScribe 0.12.0

- **Erkennung mit Wortschatz**: Beim Erkennen laufen jetzt acht Lesarten nebeneinander her, und eine Lesart, die
  auf ein Fachwort aus deinem Wortschatz hinausläuft, bekommt einen Bonus. Bisher wurde ein verhörtes Fachwort erst
  nachträglich am Klang repariert; war es in Trümmer zerlegt („Ami no fenazo“), war nichts mehr zu retten. An neun
  echten ärztlichen Diktaten (Corti Med-Dictate) sinkt die Wortfehlerrate mit passendem Wortschatz von 16,6 % auf
  11,1 %, die Trefferquote bei Fachbegriffen steigt von 65 % auf 81 %; derselbe Wortschatz nur in der
  Nachbearbeitung schafft 14,2 %. Ohne passenden Wortschatz bringt es wenig (16,6 → 15,8 %): Entscheidend ist,
  dass die Wörter drinstehen, die du wirklich diktierst.
- **Der Wortschatz wächst von selbst**: LocalScribe merkt sich, welche Fachwörter aus seinem Lexikon in deinen
  Diktaten vorkommen. Schneller geht es über Wörterbuch, „Aus eigenen Texten lernen“: eigene Briefe oder Befunde
  auswählen (docx, odt, txt, rtf, html), übernommen werden nur einzelne Fachwörter aus dem Lexikon, keine Sätze und
  keine Namen. Alles bleibt auf dem Rechner. „Meine Begriffe“ zählen wie bisher dazu.
- Kostet knapp die Hälfte mehr Rechenzeit beim Erkennen (45 Sekunden Diktat: rund 6 statt 4 Sekunden); abschaltbar mit `"beam": 0` in der Einstellungsdatei.
- Die Idee stammt aus dem Austausch mit Dr. Sándor Kónya, der dasselbe Prinzip (Beam Search mit
  Fachwörterbuch) für sein System gemessen hat; Verfahren und Messung hier sind eigenständig (`diktat/beam.py`,
  `werkzeug/messen/wortschatz_corti.py`).

## LocalScribe 0.11.1

- **Stimmtraining: fast doppelt so viel Lesematerial.** 297 statt 152 Sätze, 14 neue Themen: Endokrinologie,
  Infektiologie, Rheumatologie, Intensivmedizin, Radiologie, Urologie, Gynäkologie und Geburtshilfe, Dermatologie,
  HNO und Augenheilkunde, Psychiatrie, Pädiatrie, Geriatrie und Palliativmedizin, Labor, Anästhesie. Die Sätze sind
  erfunden und enthalten keine Patientendaten.

## LocalScribe 0.11.0

- **Handy als Mikrofon**: Einstellungen, „Handy als Mikrofon“ ankreuzen, speichern, QR-Code scannen. Das Telefon
  nimmt im Browser auf (keine App nötig) und schickt den Ton nach dem Stopp an den Rechner; erkannt und eingefügt
  wird dort wie bei jedem Diktat. Beide Geräte müssen im selben Netz sein. Die Verbindung ist verschlüsselt mit
  einem Zertifikat, das LocalScribe selbst erzeugt; das Telefon zeigt dafür einmal eine Warnung. Ohne das Kürzel
  aus dem QR-Code nimmt der Rechner nichts an. Grenzen: Windows fragt beim ersten Einschalten nach der Firewall;
  in Kliniknetzen sind Geräte oft voneinander getrennt, dann geht es nicht.

## LocalScribe 0.10.1

- **Zielfenster**: Umschalt + F9 merkt das Fenster, das gerade vorn ist. Ab dann landet jedes Diktat dort, auch
  wenn du inzwischen in einem anderen Programm liest oder klickst. Noch einmal Umschalt + F9 löst die Bindung.
  Ist das Fenster geschlossen, geht der Text wieder dorthin, wo der Cursor steht. Die Taste ist unter
  Einstellungen, Tasten änderbar.
- Messung: fünf Sprachmodelle als Fachkorrektur verglichen (`werkzeug/messen/ERGEBNIS.md`).

## LocalScribe 0.10.0

- **Schutz vor dem Versand**: Geht Text an ein Sprachmodell außerhalb des Rechners, ersetzt LocalScribe vorher
  Namen, Daten, Telefonnummern, E-Mail-Adressen, Anschriften und lange Nummern durch Platzhalter und übersetzt die
  Antwort zurück. Regeln greifen immer; eine Namenserkennung (GLiNER, 293 MB, Knopf auf der Seite
  KI-Nachbearbeitung) findet auch Namen ohne Anrede. Für fremde Server ab Werk an.
- **Anbieter speichern und wechseln**: mehrere Server mit eigenem Namen und eigenem Schlüssel (OpenRouter, IONOS,
  lokal), Auswahl auf der Seite KI-Nachbearbeitung.
- **Fachkorrektur für große Sprachmodelle**: neuer Türsteher, lange Texte gehen in Stücken gleichzeitig an den Server.
  Mit Gemini Flash Lite gemessen: eigene Diktate 9,0 → 7,5 % Wortfehler (Dienst A 8,3 %), neun fremde ärztliche
  Diktate (Med-Dictate von Corti) 16,7 → 13,7 %, Arztbrief-Sätze 10,2 → 8,4 %, rund eine Sekunde je Diktat.
- **Satzzeichen diktieren** (Einstellungen, ab Werk aus): „Punkt“, „Komma“, „Doppelpunkt“, „neue Zeile“ … werden
  zu Zeichen. Auf Med-Dictate 18,3 → 16,7 %.
- **Aus Korrektur lernen** merkt sich jetzt auch richtige Wörter an falscher Stelle („Kabel“ statt Cave) und gibt
  sie der Fachkorrektur als Hinweis mit.
- Neuer unabhängiger Prüfsatz: neun echte deutsche ärztliche Diktate mit Wortlaut-Transkript (`werkzeug/messen/corti.py`).

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.9

- **Sprungmarken in Textbausteinen**: Ein Baustein kann Marken enthalten, `[ ]`, `[Befund]` oder `___`. Nach dem
  Einfügen springt **Umschalt + F8** zur nächsten Marke und löscht sie; dort diktiert man weiter. Die Taste lässt sich
  in den Einstellungen ändern. Gerechnet wird in Zeichen ab der letzten Cursorstelle: Wer zwischendurch mit der Maus
  woanders hinklickt, bringt die Reihenfolge durcheinander. Programme, die `[ ]` beim Tippen umformatieren (der neue
  Windows-Editor), eignen sich nicht; dort `___` verwenden.
- „Normalbefunde hinzufügen“ legt zusätzlich die „Vorlage Aufnahme“ mit sechs Sprungmarken an.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.8

- **Aus Korrektur lernen** (Seite Wörterbuch): Das letzte Diktat öffnen, die falsch erkannten Wörter berichtigen,
  auf Lernen klicken. Verhörte Fachwörter kommen ins Wörterbuch („Riba“ wird RIVA). Was selbst ein richtiges Wort
  ist („Kabel“ statt Cave), wird angezeigt, aber nicht gelernt.
- **Normalbefunde als Textbausteine** (Seite Textbausteine, Knopf „Normalbefunde hinzufügen“): zehn Formulierungen
  für unauffällige Befunde, abrufbar per Stichwort („Normalbefund Lunge“). Jeder Text lässt sich ändern oder löschen.
- Dienst B an denselben fünf Diktaten gemessen: 9,7 % Wortfehler (LocalScribe 9,0 %, Dienst A 8,3 %, Dienst C 9,7 %).

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.7

- **Wortfehler an den fünf eigenen Diktaten: 9,0 %** (0.9.6: 11,2 %; Dienst A 8,3 %, Dienst C 9,7 %). Gleiche
  Geschwindigkeit, weiter ohne Cloud. Auf den unabhängigen Prüfsätzen 10,15 % statt 10,30 % und 11,98 % statt 12,00 %.
- **Kurze Handelsnamen und Abkürzungen**: Unbekannte kurze Wörter werden mit der Kernliste verglichen
  („Trimbo“ wird Trimbow, „Trossiba“ Tresiba, „Nabik“ Nabic, „Sdemi“ STEMI).
- **Zerlegte Begriffe**: Was die Erkennung in zwei Wörter teilt, wird wieder eines („Dosier Aerosol“,
  „Sevilla mehr“ wird Sevelamer, „Pleurer Gauss“ wird Pleuraerguss).
- Schreibweisen: „Dreißiger Regel“ wird 30er-Regel, ein abgebrochenes „Grad Celsi“ wird ergänzt.
- Ein Teil dieser Regeln ist an den fünf Diktaten entstanden; dort ist der Gewinn deshalb größer als anderswo.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.6

- **Handbuch auf dem Stand der App**: Meine Begriffe, Wirkstoffnamen, Fachkorrektur, Mikrofon offen halten, Hinweis zur
  Tonqualität, Aufnahmen im Stimmtraining und die gemessene Genauigkeit im Vergleich zu Dienst A und Dienst C.
- Seite Stimmtraining: Der Text am neuen Häkchen war zu lang und hat die Seite bei schmalem Fenster rechts abgeschnitten.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.5

- **Stimmtraining kann Aufnahmen aufheben** (Seite Stimmtraining, ab Werk aus): Ton und vorgelesener Satz bleiben als
  WAV mit Verzeichnis auf diesem Rechner (`%LOCALAPPDATA%\LocalScribe\training`). Das ist das Material, aus dem
  ein Nachtraining des Sprachmodells auf die eigene Stimme werden kann; die Seite zeigt die gesammelten Minuten,
  öffnet den Ordner und löscht auf Wunsch alles. Ohne Häkchen wird wie bisher nichts gespeichert.
- Wirkstoffnamen werden auch mit falschem Anlaut erkannt („Chiprofloxacin“).
- Sprechertrennung an einem deutschen Arzt-Patienten-Gespräch geprüft (zwei Stimmen, 64 Sekunden): alles richtig zugeordnet.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.4

- **Vergleich mit Dienst A und Dienst C gemessen**: dieselben fünf Diktate, digital eingespielt. Wortfehler: Dienst A 8,3 %,
  Dienst C 9,7 %, LocalScribe 11,2 % (0.9.3: 12,6 %). Beide laufen in der Cloud; Dienst C korrigiert das Rohtranskript
  mit einem Sprachmodell nach.
- **Wirkstoffnamen am Wortstamm**: Wer auf -mab, -sartan, -prazol und ähnlich endet und kein bekanntes Wort ist, wird
  mit den Wirkstoffen desselben Stamms verglichen („Pempolyzomap“ wird Pembrolizumab, „Retroximab“ Rituximab).
- **Weite Lautsuche**: Unbekannte Wörter, die deutlich nach genau einem Fachbegriff klingen, werden ersetzt
  („Lymphardenopathie“), die Beugung bleibt erhalten. Auf 395 unabhängigen Sätzen elf richtige Ersetzungen, eine falsche.
- **Eingedeutschte Schreibweise**: „Coronare“ und „exacerbierte“ werden zu „Koronare“ und „exazerbierte“, wenn nur
  diese Form im Lexikon steht.
- **Hinweis zur Tonqualität**: Liefert das Mikrofon keinen Ton, ist die Aufnahme sehr leise oder übersteuert, sagt
  LocalScribe das, statt still einen leeren oder schlechten Text zu liefern.
- Ist das Windows-Standardmikrofon ein virtuelles Audiokabel, nimmt LocalScribe das erste echte Mikrofon.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.3

- **Mikrofon offen halten** (Einstellungen, ab Werk aus): Das Diktat startet ohne Verzögerung und nimmt die
  Viertelsekunde vor dem Tastendruck mit, damit die erste Silbe nicht fehlt. Außerhalb eines Diktats wird nur
  diese Viertelsekunde im Arbeitsspeicher gehalten. Windows zeigt dabei dauerhaft das Mikrofon-Symbol.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.2

- **Meine Begriffe** (Seite Wörterbuch): nur die richtige Schreibweise eintragen, durch Komma getrennt –
  Medikamente, Abkürzungen, Namen. LocalScribe erkennt am Klang, wenn die Erkennung daraus etwas Ähnliches macht
  („Riba“ wird RIVA, „Trossiba“ wird Tresiba), und schreibt den Begriff wie hinterlegt. Man muss nicht mehr
  wissen, wie das Wort falsch herauskommt. Echte Wörter bleiben unberührt.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.1

- **Fachkorrektur als Option** (Seite KI-Nachbearbeitung, ab Werk aus): Das eingestellte Sprachmodell schlägt vor,
  was bei verhörten Wörtern gemeint war. Übernommen wird nur, was selbst ein Fachbegriff ist, ähnlich klingt und
  keine Zahl ändert. Gemessen mit Llama 3.1 8B lokal: drei richtige Ersetzungen, keine falsche (14,3 → 13,8 %
  Wortfehler), rund drei Sekunden je Diktat auf einer Grafikkarte.
- Der Modell-Download kommt auch mit Zertifikatsproblemen zurecht (zweiter Versuch mit eigener Zertifikatsliste).
- Beim Beenden nimmt LocalScribe das Modell eines lokalen Ollama sofort aus dem Grafikspeicher.
- Whisper large-v3-turbo deutsch auf der CPU gemessen: 16,0 % Wortfehler bei einem Drittel der Geschwindigkeit
  (Parakeet 14,3 %).

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.9.0

- **Deutlich genauer bei gleicher Geschwindigkeit.** Die bisher verwendete 8-Bit-Fassung des Sprachmodells
  hat gegenüber den vollen Gewichten rund sechs Prozentpunkte Wortfehlerrate gekostet. LocalScribe lädt jetzt
  eine eigene, schonender gekürzte Fassung (910 MB statt 650 MB, einmaliger Download mit Balken): so genau wie
  die vollen 2,5 GB, so schnell wie bisher. An fünf echten ärztlichen Diktaten 14,3 % Wortfehler statt 18,0 %
  (roh 21,8 % statt 27,7 %); an 221 unabhängigen Aufnahmen 12,3 % statt 12,4 %. Wer keine Verbindung hat,
  arbeitet mit der bisherigen Fassung weiter.
- Gemessen und nicht eingebaut: zwei öffentlich verfügbare, auf Medizin nachtrainierte Parakeet-Modelle
  (schlechter bzw. mit ausgelassenen Passagen) und Wort-Boosting beim Dekodieren (kaum Wirkung). Zahlen in
  `werkzeug/messen/ERGEBNIS.md`.
- Sprechertrennung an echten Gesprächen gemessen: 89 % der Sprechzeit richtig zugeordnet bei Aufnahmen in
  normaler Tonqualität, 75 % bei Telefonaufnahmen.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.8.0

- **Download des Sprachmodells ist sichtbar.** Beim ersten Start zeigt ein Balken im Fenster, in der Leiste
  am Bildschirmrand und im Infobereich, wie weit die 650 MB sind. Das Modell liegt danach dauerhaft unter
  `%LOCALAPPDATA%\LocalScribe\modelle` (ohne Adminrechte) und wird nie erneut geladen. Für Rechner ohne
  Internet lässt sich der Ordner `modelle` neben die EXE kopieren. Wer schon ein Modell hat, lädt nichts neu.
- **Sprecher trennen.** Häkchen bei Aufnahme und Datei: Gespräche bekommen Zeilen „Sprecher 1: …“,
  „Sprecher 2: …“. Läuft auf der CPU, das Stimmmodell (26 MB) wird beim ersten Einschalten geladen.
- **Stimmtraining.** 152 medizinische Sätze zum Vorlesen; falsch erkannte Fachbegriffe kommen automatisch
  ins persönliche Wörterbuch. Echte Wörter werden nie umgelernt.
- **Weniger Fehler bei gleicher Geschwindigkeit.** Einnahmeschemata („40 mg100“ → „40 mg 1-0-0“), Blutdruck
  („RR140“), Neutral-Null-Angaben, „Patientin reduziertem“ → „Patient in reduziertem“, englische Einwürfe am
  Anfang eines Diktats, ein eingeschobener Vokal in langen Fachwörtern, 330 weitere Kernbegriffe. An fünf
  echten ärztlichen Diktaten: 18,0 % Wortfehler statt 23,3 % mit dem Standardmodell (roh 27,7 %). Die Regeln
  sind an diesen Diktaten entstanden; die beiden unabhängigen Prüfsätze bleiben gleich gut (12,4 % und 11,1 %).
- Ein lokales Sprachmodell als Fachkorrektur wurde gemessen und nicht eingebaut: zu langsam und zu oft
  falsch (`werkzeug/messen/ERGEBNIS.md`).
- Handbuch neu, mit Datenschutz und dem Abschnitt „Kein Medizinprodukt“.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

## LocalScribe 0.7.0

- **Strg + Win ist die Standardtaste.** Strg allein hat bei längerem Halten gestört; wer sie unverändert
  hatte, wird umgestellt.
- **Drittes Sprachmodell: „Deutsch, genauer und langsamer“** (NVIDIA Canary 1B v2). An fünf echten ärztlichen
  Diktaten 20,6 % Wortfehler statt 23,3 % mit dem Standardmodell, bei etwa doppelter Rechenzeit.
- Einwürfe wie „Hey!“ oder „Hello.“, die das Modell aus einem Atemzug macht, werden verworfen.
- Wörterbuch um Fehlschreibungen aus echten Diktaten ergänzt.

Installation: ZIP entpacken, `LocalScribe.exe` starten. Keine Adminrechte nötig. Die Datei ist nicht
signiert: Meldet Windows „Der Computer wurde geschützt“, auf **Weitere Informationen → Trotzdem ausführen**.

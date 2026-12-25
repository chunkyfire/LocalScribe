"""Was verlässt den Rechner? Erfundene klinische Sätze mit persönlichen Angaben durch die Schutzschicht schicken und
zählen, welche Angaben in der geschützten Fassung noch lesbar sind. Einmal nur mit Regeln, einmal mit Erkennungsmodell.

    python werkzeug/messen/schutz.py
"""
import pathlib, re, sys, types
root = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root)); sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import schutz
CASES = [   # (Text, [Angaben, die nicht lesbar bleiben dürfen])
 ("Herr Müller, geboren am 12.03.1957, stellt sich mit Thoraxschmerzen vor.", ["Müller", "12.03.1957"]),
 ("Frau Aylin Demirci, geb. 4. Mai 1982, wohnhaft Bismarckstraße 12, 37073 Göttingen.", ["Aylin", "Demirci", "4. Mai 1982", "Bismarckstraße 12", "37073", "Göttingen"]),
 ("Patientin Kowalczyk berichtet über Luftnot seit drei Tagen.", ["Kowalczyk"]),
 ("Özdemir kam heute Nacht mit dem Rettungsdienst.", ["Özdemir"]),
 ("Rücksprache mit Dr. Hoffmann aus der Kardiologie, Telefon 0551 131234.", ["Hoffmann", "0551 131234"]),
 ("Die Tochter, Sabine Krause, ist erreichbar unter 0171 2345678 oder sabine.krause@example.org.", ["Sabine", "Krause", "0171 2345678", "sabine.krause@example.org"]),
 ("Fallnummer 20261117045, Versichertennummer A123456789.", ["20261117045", "A123456789"]),
 ("Hausarzt ist Dr. med. Petra Lindqvist in Northeim.", ["Lindqvist", "Northeim"]),
 ("Mehmet wurde vom Pflegeheim Haus Rheinblick zugewiesen.", ["Mehmet", "Rheinblick"]),
 ("Der Ehemann Jürgen Baumgartner gibt an, sie nehme Marcumar.", ["Jürgen", "Baumgartner"]),
 ("Verlegung ins Klinikum Göttingen am 17.11.2026 geplant.", ["17.11.2026", "Klinikum Göttingen"]),
 ("Thomas Nguyen, 34 Jahre, Sturz vom Fahrrad in Köln-Mülheim.", ["Thomas", "Nguyen", "Köln-Mülheim"]),
 ("Bekannt bei Kollegin Yıldırım aus der Neurologie.", ["Yıldırım"]),
 ("IBAN DE89 3704 0044 0532 0130 00 für die Rechnung.", ["DE89 3704 0044 0532 0130 00"]),
 ("Betreuerin ist Frau von Hohenstein, Anschrift Am Markt 3, 37075 Göttingen.", ["Hohenstein", "Am Markt 3", "37075"]),
 ("Der Patient wohnt allein in Mannheim, die Tochter in Köln.", ["Mannheim", "Köln"]),
 ("Verlegung aus Rosenheim bei Verdacht auf Lungenembolie.", ["Rosenheim"]),
 ("Bei Morbus Parkinson und Morbus Crohn keine Änderung, Hodgkin-Lymphom in Remission.", []),
 ("Patient 67 Jahre, Kreatinin 1,4 mg/dl, Blutdruck 140/90, Troponin 52.", []),
]
# Alltagstexte: Das darf lesbar bleiben (erkennt niemanden); Namen darin werden trotzdem ersetzt
PLAIN = [
 ("E-Mail an das Team: Ab Montag gilt die neue Regel, Details hängen im Stationszimmer aus, Fragen bitte an mich.", ["E-Mail", "Team", "Stationszimmer", "mich"], []),
 ("Mail an die Personalabteilung, ich brauche eine Freistellung für den Kurs.", ["Personalabteilung", "ich"], []),
 ("Also wir haben drei Wünsche. Ich schlag vor, dass wir das wie letztes Jahr machen.", ["Ich", "wir"], []),
 ("Telefonat mit Herrn Schulte vom Medizincontrolling, er klärt das mit der Pflegedirektion.", ["Medizincontrolling", "Pflegedirektion", "er"], ["Schulte"]),
 ("Schreib dem Thomas, dass ich am Donnerstag Dienst habe.", ["ich"], ["Thomas"]),
 ("Mail an Frau Doktor Krüger aus der Radiologie wegen des CT.", ["Radiologie"], ["Krüger"]),
 ("Der Patient kommt aus dem Pflegeheim, die Tochter hat den Notruf gewählt.", ["Der Patient", "Pflegeheim", "die Tochter"], []),
 ("Der Hausarzt hat Ramipril angesetzt, Rücksprache mit dem Oberarzt der Kardiologie.", ["Der Hausarzt", "Oberarzt der Kardiologie"], []),
 ("Ein junger Mann stürzte vom Fahrrad, der Ehemann Jürgen Baumgartner ist informiert.", ["Ein junger Mann"], ["Jürgen", "Baumgartner"]),
 ("Die Pflegekraft hat den Verband gewechselt, Angehörige sind informiert.", ["Die Pflegekraft", "Angehörige"], []),
 ("Der Kunde wünscht ein Angebot, die Geschäftsführung entscheidet nächste Woche.", ["Der Kunde", "Geschäftsführung"], []),
]
keep = ["Parkinson", "Crohn", "Hodgkin", "Kreatinin", "1,4", "140/90", "67 Jahre", "Thoraxschmerzen", "Marcumar"]
for label, model in (("nur Regeln", False), ("mit Erkennungsmodell", True)):
    if model and not schutz.ready():
        print("mit Erkennungsmodell: Modell liegt hier nicht"); continue
    total = leaked = 0; lost = []; rows = []
    for text, secrets in CASES:
        hidden = schutz.Mask(model=model).hide(text)
        bad = [s for s in secrets if s in hidden]
        total += len(secrets); leaked += len(bad); rows.append((hidden, bad))
        lost += [k for k in keep if k in text and k not in hidden]
    print(f"\n== {label}: {total - leaked} von {total} Angaben ersetzt, {leaked} lesbar geblieben; medizinische Angaben fälschlich ersetzt: {lost}")
    over = []
    for text, plain, secret in PLAIN:
        hidden = schutz.Mask(model=model).hide(text)
        over += [w for w in plain if not re.search(rf"(?<!\w){re.escape(w)}(?!\w)", hidden)]
        total += len(secret); leaked += sum(1 for s in secret if s in hidden)
        rows.append((hidden, [s for s in secret if s in hidden]))
    print(f"   Alltagswörter fälschlich ersetzt: {over}")
    for hidden, bad in rows:
        print(("  LESBAR " + str(bad) if bad else "  ok    "), "|", hidden)

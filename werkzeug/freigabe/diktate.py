"""Erfundene Diktate in fester Länge, für Messungen am Sprachmodell: eine Visite über viele Betten, eine Besprechung
mit mehreren Sprechern. Alles ist ausgedacht und wird aus Bausteinen gewürfelt; derselbe Aufruf liefert immer
denselben Text.

    python werkzeug/freigabe/diktate.py klinik 10        zeigt zehn Minuten Visite
"""
import random
import sys

WORDS_PER_MINUTE = 130      # zügiges Diktat; ein Gespräch liegt eher darüber

NAMES = ("Sommer", "Brandt", "Keller", "Aydin", "Lange", "Demir", "Vogel", "Nowak", "Peters", "Yilmaz", "Hartmann", "Schuster")
PROBLEMS = (
    ("ambulant erworbene Pneumonie rechts basal", "Husten und Auswurf rückläufig, noch Belastungsdyspnoe",
     ("Ampicillin/Sulbactam 3 Gramm dreimal täglich intravenös, heute Tag {d}", "Atemtherapie zweimal täglich")),
    ("dekompensierte Herzinsuffizienz", "Luftnot gebessert, Beinödeme rückläufig, Gewicht minus {w} Kilogramm seit Aufnahme",
     ("Furosemid 40 Milligramm intravenös zweimal täglich", "Trinkmenge 1,5 Liter, tägliches Wiegen")),
    ("Harnwegsinfekt mit akutem Nierenversagen", "Dysurie rückläufig, kein Fieber mehr",
     ("Ceftriaxon 2 Gramm einmal täglich, heute Tag {d}", "Bilanzierung, Kontrolle Kreatinin morgen")),
    ("exazerbierte COPD", "weniger Giemen, Sputum hell, nächtliche Atemnot einmal",
     ("Prednisolon 40 Milligramm oral, heute Tag {d} von 5", "Inhalation mit Salbutamol und Ipratropium viermal täglich")),
    ("obere gastrointestinale Blutung bei Ulcus duodeni", "kein Teerstuhl seit gestern, kreislaufstabil",
     ("Pantoprazol 40 Milligramm zweimal täglich", "Kontrolle Hämoglobin heute Nachmittag")),
    ("Erstdiagnose Vorhofflimmern", "Palpitationen seit gestern nicht mehr, Frequenz kontrolliert",
     ("Bisoprolol 5 Milligramm morgens", "Apixaban 5 Milligramm zweimal täglich neu begonnen")),
    ("diabetische Stoffwechselentgleisung", "Durst und Polyurie rückläufig, Übelkeit weg",
     ("Insulin nach Schema, Basalinsulin {b} Einheiten zur Nacht", "Diabetesberatung angemeldet")),
    ("Synkope unklarer Ursache", "kein erneutes Ereignis, Schwindel beim Aufstehen",
     ("Langzeit-EKG läuft seit gestern", "Schellong-Test heute")),
)
ASIDES = ("Die Tochter möchte heute Nachmittag ein Gespräch.", "Sozialdienst ist eingeschaltet wegen der Versorgung zu Hause.",
          "Die Pflege berichtet eine unruhige Nacht.", "Physiotherapie hat gestern mit dem Rollator mobilisiert.",
          "Entlassung für übermorgen angestrebt, wenn die Werte weiter fallen.", "Der Patient ist nüchtern für die Untersuchung.",
          "Aufklärung für die Endoskopie ist erfolgt und unterschrieben.", "Keine Schmerzen, kein Sturz, Stuhlgang unauffällig.")
TOPICS = (
    ("Dienstplan", "Im kommenden Monat sind {n} Dienste noch nicht besetzt, davon {k} am Wochenende.",
     "die Wunschabfrage bis zum {day}. zu schließen", "die offenen Dienste bis Freitag zu verteilen"),
    ("Fortbildung", "Für das Jahr stehen {n}.000 Euro bereit, {k}.500 Euro sind verplant.",
     "die Anmeldungen zum Kongress zu sammeln", "eine Liste der Wünsche bis zum {day}. vorzulegen"),
    ("Neue Software", "Die Einführung beginnt in {n} Wochen, die Schulung dauert jeweils 90 Minuten.",
     "die Schulungstermine zu veröffentlichen", "die Testzugänge bis zum {day}. einzurichten"),
    ("Geräte", "Von {n} bestellten Geräten sind {k} geliefert, der Rest kommt nächste Woche.",
     "den Lieferstand beim Einkauf nachzufragen", "die alten Geräte zur Abholung anzumelden"),
    ("Beschwerden", "Im letzten Quartal gab es {n} Rückmeldungen, {k} davon zur Wartezeit.",
     "die Auswertung im nächsten Termin vorzustellen", "zwei Vorschläge zur Wartezeit auszuarbeiten"),
    ("Räume", "Raum {n} wird ab dem {day}. renoviert und steht {k} Wochen nicht zur Verfügung.",
     "einen Ausweichraum zu buchen", "die Teams zu informieren"),
)


def _de(tenths: int) -> str:
    """384 -> „38,4“"""
    return f"{tenths / 10:.1f}".replace(".", ",")


def _fit(parts, minutes: float, between: str = " ") -> str:
    """So viele Stücke aneinanderhängen, bis die Länge für die Minuten reicht."""
    need, out, count = int(minutes * WORDS_PER_MINUTE), [], 0
    for part in parts:
        out.append(part)
        count += len(part.split())
        if count >= need:
            break
    return between.join(out)


def clinic(minutes: float, seed: int = 1) -> str:
    """Eine diktierte Visite: Bett für Bett Befinden, Werte, Medikation, Plan."""
    rnd = random.Random(seed)

    def beds():
        room = 0
        while True:
            room += 1
            name, (diagnosis, course, plan) = rnd.choice(NAMES), rnd.choice(PROBLEMS)
            who = rnd.choice(("Herr", "Frau"))
            d = rnd.randint(2, 6)
            text = (f"Zimmer {room}, {who} {name}, {rnd.randint(48, 91)} Jahre, {diagnosis}. "
                    f"{course[0].upper()}{course[1:].format(w=rnd.randint(1, 4))}. "
                    f"Temperatur {_de(rnd.randint(362, 384))}, Blutdruck {rnd.randint(105, 165)} zu {rnd.randint(60, 95)}, "
                    f"Puls {rnd.randint(58, 104)}, Sättigung {rnd.randint(90, 98)} Prozent. "
                    f"Labor: CRP {rnd.randint(8, 180)}, gestern {rnd.randint(20, 220)}, Kreatinin {_de(rnd.randint(7, 24))}, "
                    f"Kalium {_de(rnd.randint(33, 52))}, Hämoglobin {_de(rnd.randint(82, 145))}. "
                    f"{plan[0].format(d=d, b=rnd.randint(8, 24))}. {plan[1].format(d=d, b=rnd.randint(8, 24))}. "
                    f"{rnd.choice(ASIDES)}")
            yield text
    return _fit(beds(), minutes)


def meeting(minutes: float, seed: int = 1) -> str:
    """Eine Besprechung, wie die Aufnahme sie liefert: Zeilen mit Sprecher 1, Sprecher 2 …"""
    rnd = random.Random(seed)

    def turns():
        yield "Sprecher 1: Dann fangen wir an, es ist 14 Uhr. Auf der Liste stehen heute Dienstplan, Fortbildung und die neue Software."
        while True:
            title, fact, task_a, task_b = rnd.choice(TOPICS)
            a, b = rnd.sample(NAMES, 2)
            s1, s2, s3 = rnd.sample((1, 2, 3, 4), 3)
            day = rnd.randint(3, 27)
            yield (f"Sprecher {s1}: Zum Thema {title}. {fact.format(n=rnd.randint(4, 30), k=rnd.randint(1, 3), day=day)} "
                   f"Das sollten wir nicht bis zum nächsten Mal liegen lassen.")
            yield (f"Sprecher {s2}: Einverstanden. Frau {a} übernimmt es, {task_a.format(day=day)}. "
                   f"Herr {b} hat zugesagt, {task_b.format(day=day)}.")
            yield (f"Sprecher {s3}: Eine Rückfrage noch: Bleibt es bei dem Termin am {rnd.randint(1, 28)}. um "
                   f"{rnd.randint(8, 16)} Uhr? Dann halte ich das so fest.")
    return _fit(turns(), minutes, "\n")


KINDS = {"klinik": clinic, "besprechung": meeting}

if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "klinik"
    text = KINDS[kind](float(sys.argv[2]) if len(sys.argv) > 2 else 1)
    print(text)
    print(f"\n{len(text.split())} Wörter", file=sys.stderr)

"""Baut diktat/grundwortschatz.json: Begriffe aus Büro, Besprechung, Verwaltung, IT und KI sowie klinische Begriffe
außerhalb der Kernliste (Notaufnahme, Chirurgie, Neurologie, Anästhesie, Psychiatrie, Radiologie).

    python grundwortschatz.py            schreibt die Datei und prüft sie

Anders als das Fachlexikon ist die Liste von Hand gewählt: Wörter, die das Sprachmodell oft falsch schreibt
(englische Wörter, Marken, Abkürzungen, lange Zusammensetzungen). Gewöhnliche deutsche Wörter stehen nicht darin,
die schreibt das Modell selbst richtig. Die Begriffe bekommen beim Dekodieren denselben Bonus wie die Kernliste
(beam.py) und in der Nachbearbeitung ihre feste Schreibweise (alltag.py). Messung: werkzeug/messen/ERGEBNIS.md.
"""
import gzip
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

G = {}
G["IT und KI"] = """
GitHub GitLab Repository Commit Release Deployment Open-Source Quelltext Software Hardware Server Cloud Backup Update
Upgrade Download Upload Login Logout Account Passwort Browser Chrome Firefox Safari Website Homepage Webseite Link
E-Mail Newsletter Spam Screenshot Podcast Livestream Webinar Laptop Notebook Tablet Smartphone iPhone iPad Android
Windows Linux macOS Bluetooth WLAN VPN Router Firewall Dashboard Tool Feature Ticket Support Helpdesk Hotline Workflow
Prompt Prompts Chatbot Sprachmodell Sprachmodelle Token Schnittstelle Datenbank Supabase Lovable Python JavaScript
Docker Kubernetes ChatGPT OpenAI Claude Anthropic Gemini Copilot Mistral Perplexity Ollama Nvidia OpenRouter
Hugging Face DeepL Wikipedia Google Microsoft Amazon Outlook Excel PowerPoint OneDrive OneNote SharePoint
Teams Zoom Webex Slack Notion Obsidian Dropbox LinkedIn WhatsApp YouTube Instagram Facebook TikTok Spotify Netflix
PayPal Telegram Machine Learning Deep Learning Benchmark Halluzination Halluzinationen Finetuning Datensatz Algorithmus Automatisierung Digitalisierung Cybersicherheit Phishing Ransomware Verschlüsselung
Zwei-Faktor-Authentifizierung Single Sign-on Administrator Benutzerkonto Laufwerk Netzlaufwerk Verknüpfung Desktop
Taskleiste Zwischenablage Tastenkürzel Touchscreen Headset Webcam Dockingstation
Favoriten Lesezeichen Suchmaschine Onlineshop Streaming Videocall Emoji Hashtag
Follower Blog Plugin Add-on App Apps Web-App Frontend Backend Framework Programmierung
Agent Agenten KI-Agent Spracherkennung Diktiersoftware Transkript Transkription Untertitel Avatar
PubMed UpToDate Amboss DocCheck Doctolib
"""
G["Büro und Besprechung"] = """
Meeting Meetings Jour fixe Kick-off Workshop Brainstorming Feedback Deadline Agenda Follow-up To-do To-dos Homeoffice Onboarding Offboarding Roadmap Meilenstein Meilensteine Stakeholder Projektmanagement Projektleitung
Lenkungsausschuss Budget Forecast Controlling Reporting Kennzahlen Businessplan Präsentation Handout Flipchart
Whiteboard Beamer Teamleitung Teambuilding Teamsitzung Abteilungsleitung Geschäftsführung Vorstand Aufsichtsrat
Betriebsrat Personalrat Personalabteilung Stellenausschreibung Bewerbungsgespräch Arbeitsvertrag Probezeit
Überstunden Urlaubsantrag Dienstreise Reisekostenabrechnung Fortbildung Zielvereinbarung Mitarbeitergespräch
Rundschreiben Videokonferenz Telefonkonferenz Terminabsprache Terminvorschlag Rückmeldung Rücksprache Wiedervorlage
Zwischenstand Sachstand Beschlussvorlage Tagesordnungspunkt Protokollführung Anwesenheitsliste Vertretungsregelung
Zuständigkeit Ausschreibung Auftragsvergabe Rahmenvertrag Dienstleister Rechnungsstellung Kostenstelle Kostenvoranschlag Jahresabschluss Wirtschaftsplan
Fördermittel Förderantrag Drittmittel Kooperationsvertrag Absichtserklärung Geheimhaltungsvereinbarung
Newsletter Pressemitteilung Öffentlichkeitsarbeit Social Media Marketing Compliance Governance Change-Management
Pilotprojekt Rollout Go-live Evaluation Best Practice Know-how Networking Coaching Mentoring Leadership
Work-Life-Balance Teilzeit Gleitzeit Elternzeit Mutterschutz Krankmeldung Abmahnung Aufhebungsvertrag Zwischenzeugnis
"""
G["Krankenhaus und Verwaltung"] = """
Fallpauschale Fallpauschalen Pflegebudget Vorhaltepauschale Krankenhausreform Leistungsgruppe Leistungsgruppen
Medizinischer Dienst Kodierung Kodierfachkraft Grouper Verweildauer Grenzverweildauer Casemix Casemix-Index Bettenmanagement Belegungsmanagement Entlassmanagement Sozialdienst Kostenträger Krankenkasse Kostenübernahme
Kostenübernahmeerklärung Zuzahlung Privatliquidation Wahlleistung Wahlleistungsvereinbarung Kassenärztliche
Vereinigung Arbeitsunfähigkeitsbescheinigung E-Rezept Patientenakte Telematikinfrastruktur
Krankenhausinformationssystem Orbis Medico Qualitätsmanagement Zertifizierung Rezertifizierung Audit Risikomanagement
Beschwerdemanagement Hygienekommission Arzneimittelkommission Ethikkommission Ethikvotum Datenschutz
Datenschutzbeauftragter Datenschutzgrundverordnung Schweigepflicht Schweigepflichtentbindung Einwilligung
Einwilligungserklärung Aufklärungsbogen Patientenverfügung Vorsorgevollmacht Betreuungsverfügung Dienstplan Rufbereitschaft Bereitschaftsdienst Nachtdienst Frühdienst Spätdienst Zwischendienst Hintergrunddienst
Tarifvertrag Marburger Bund Weiterbildung Weiterbildungsbefugnis Weiterbildungsordnung Facharztprüfung Ärztekammer
Approbation Logbuch Chefarzt Chefärztin Oberarzt Oberärztin Assistenzarzt Assistenzärztin Pflegedienstleitung
Pflegedirektion Stationsleitung Medizincontrolling Medizintechnik Krankenhausapotheke Zentralsterilisation
Notaufnahme Intensivstation Überwachungsstation Normalstation Aufnahmestation Kurzliegerstation Ambulanz
Sekretariat Patientenaufnahme Patientenmanagement Überlastungsanzeige Gefährdungsanzeige Personaluntergrenze
Personaluntergrenzen Pflegepersonaluntergrenzen Stellenplan Vollkraft Vollkräfte Honorararzt Leiharbeit
Mindestmenge Mindestmengen Qualitätsbericht Qualitätsindikator Strukturprüfung Abrechnungsprüfung Fehlbelegung
Prüfquote Erlös Erlöse Zusatzentgelt Notfallstufe Notfallstufen Notfallreform Ersteinschätzung Portalpraxis
Bereitschaftspraxis Rettungsdienst Leitstelle Krankentransport Transportschein Heilmittelverordnung
Hilfsmittelverordnung Anschlussheilbehandlung Rehabilitation Kurzzeitpflege Pflegegrad Pflegeüberleitung
Medikationsplan Arztbrief Entlassbrief Verlegungsbrief Konsil Konsilanforderung Befundbericht Obduktion
Todesbescheinigung Leichenschau Meldepflicht Gesundheitsamt Infektionsschutzgesetz Medizinprodukt
Medizinprodukteverordnung Risikoklasse Zweckbestimmung Inverkehrbringen Eigenherstellung KI-Verordnung
"""
G["Klinik außerhalb der Kernliste"] = """
Schockraum Schockraumalarm Voranmeldung Polytrauma Triage Manchester-Triage Ersteinschätzung Notarzt Notärztin
Rettungswagen Notarzteinsatzfahrzeug Rettungshubschrauber Traumaspirale Ganzkörper-CT Beckenschlinge
Tourniquet Tourniquets Vakuummatratze Zervikalstütze Thoraxkompressionen Larynxtubus Larynxmaske Videolaryngoskop
Videolaryngoskopie Narkoseeinleitung Analgosedierung Esketamin Ketamin Rocuronium Succinylcholin Etomidat Thiopental
Sugammadex Sufentanil Remifentanil Dexmedetomidin Vasopressin Terlipressin Levosimendan Milrinon Landiolol Esmolol
Glasgow Coma Scale Schlaganfall Lyse Tenecteplase Alteplase Hemianopsie Neglect Babinski Nystagmus Anisokorie
Pupillomotorik Krampfanfall Status epilepticus Lacosamid Brivaracetam Hirndruck Hirnblutung Subduralhämatom
Epiduralhämatom Schädelhirntrauma Commotio Liquor Liquorpunktion Myasthenie Polyneuropathie Bandscheibenvorfall
Radiusfraktur Schenkelhalsfraktur Humeruskopffraktur Sprunggelenksfraktur Rippenserienfraktur Beckenringfraktur
Wirbelkörperfraktur Reposition Osteosynthese Plattenosteosynthese Marknagel Fixateur externe Gipsschiene
Unterarmgipsschiene Kompartmentsyndrom Durchblutung Motorik Sensibilität Wundversorgung Wundnaht Débridement
Tetanusschutz Ileus Hernie Leistenhernie Anastomose Stoma Magensonde Viszeralchirurgie Unfallchirurgie
Gefäßchirurgie Neurochirurgie Thoraxchirurgie Urologie Gynäkologie Pädiatrie Geriatrie Palliativmedizin
Extrauteringravidität Präeklampsie Hodentorsion Harnverhalt Harnstau Nierenkolik Fieberkrampf Pseudokrupp
Bronchiolitis Invagination Delir Suizidalität Eigengefährdung Fremdgefährdung Unterbringung PsychKG Entzug
Entzugssyndrom Alkoholentzug Fixierung Betreuungsrichter Röntgen Infiltrat Verschattung Rundherd
Raumforderung Kontrastmittel Kontrastmittelallergie Prämedikation Dimetinden Clemastin Lungenarterienembolie
Rechtsherzbelastung Perfusionsausfall Dissektion Aneurysma Endoleak Stentgraft Notfallsonografie Kompressionssonografie
Pleuragleiten Hochflusssauerstoff Maskenbeatmung Tubus Beatmung Entwöhnung Bauchlage Katecholamine
Katecholaminpflichtig Schockindex Rekapillarisierungszeit Laktatclearance Blutkulturen Fokussuche Sepsisbündel
Antiinfektiva Isolationspflichtig Schutzisolation Noroviren Clostridioides Legionellen
Therapiezieländerung Therapielimitierung Reanimationsstatus Angehörigengespräch Palliativ Symptomkontrolle
Tirzepatid Inclisiran Bempedoinsäure Andexanet Idarucizumab Olezarsen Zilebesiran Sotagliflozin
"""
# Schreibweisen, die das Modell an künstlichen Stimmen wirklich geliefert hat (tests/_cem/gw) oder die nur das
# Auseinanderschreiben eines festen Namens sind. Nur Formen, die es als Wort nicht gibt (geprüft unten).
VARIANTS = {
    "Supabase": ["superbase", "supa base", "super base"], "Ollama": ["olama", "olema"], "Chatbot": ["chatboot", "chat bot"],
    "ChatGPT": ["chat gpt", "chatgbt", "chat gbt"], "Kick-off": ["kickoff", "kikoff", "kikkoff", "kick off"],
    "To-dos": ["tudos", "to dos"], "Follow-up": ["follow up", "followup"],
    "Homeoffice": ["home office"], "Jour fixe": ["jourfix", "jour fix", "jurfix"], "WLAN": ["w lan", "wlahn"],
    "E-Mail": ["e mail"], "Lovable": ["lovabel", "lavable"], "OneDrive": ["one drive", "onedrive"],
    "SharePoint": ["share point", "scharepoint"], "LinkedIn": ["linked in", "linkedin"], "WhatsApp": ["whats app", "whatsapp"],
    "YouTube": ["you tube", "youtube"], "PowerPoint": ["power point", "powerpoint"], "OpenAI": ["open ai", "openai"],
    "GitHub": ["git hub", "github", "gitthub"], "GitLab": ["git lab", "gitlab"], "Hugging Face": ["huggingface", "hugging face"],
    "DeepL": ["deepl", "deep l"], "PayPal": ["pay pal", "paypal"], "TikTok": ["tik tok", "tiktok"], "iPhone": ["iphone", "ifhone"],
    "iPad": ["ipad"], "macOS": ["mac os", "macos"], "JavaScript": ["java script", "javascript"], "PubMed": ["pub med", "pubmed"],
    "UpToDate": ["uptodate"], "DocCheck": ["doc check", "doccheck"], "OneNote": ["one note", "onenote"],
    "OpenRouter": ["open router", "openrouter"], "Medizincontrolling": ["medizinkontrolling", "medizin controlling"],
    "Casemix": ["case mix", "kasemix"], "Compliance": ["kompleiens"], "Kompartmentsyndrom": ["compartment syndrom", "compartmentsyndrom"],
    "PsychKG": ["psychkg", "psych kg"], "Go-live": ["go live", "golive"], "Know-how": ["know how", "knowhow"],
    "Screenshot": ["screen shot"], "Dashboard": ["dash board"], "Roadmap": ["road map"], "Whiteboard": ["white board"],
    "Flipchart": ["flip chart"], "Workflow": ["work flow", "werkflow"], "Onboarding": ["on boarding"], "Livestream": ["live stream"],
    "Open-Source": ["open source", "opensource"], "Web-App": ["web app", "webapp"], "Add-on": ["add on", "addon"],
    "Finetuning": ["fine tuning"], "E-Rezept": ["e rezept"], "Ganzkörper-CT": ["ganzkörper ct", "ganzkörperct"],
    "Manchester-Triage": ["manchester triage"], "KI-Verordnung": ["ki verordnung"], "KI-Agent": ["ki agent"],
}


def build():
    groups = {}
    for name, block in G.items():
        seen, out = set(), []
        for word in block.split():
            if word.lower() not in seen:
                seen.add(word.lower())
                out.append(word)
        groups[name] = out
    return {"hinweis": "Gebaut mit werkzeug/woerterbuch/grundwortschatz.py; dort ändern, nicht hier.",
            "gruppen": groups, "schreibweisen": VARIANTS}


def check(data):
    known = set(gzip.open(ROOT / "diktat" / "bekannt.txt.gz", "rt", encoding="utf-8").read().split())
    lex = json.loads((ROOT / "diktat" / "fachlexikon.json").read_text(encoding="utf-8"))
    terms = {t.lower() for t in lex["begriffe"]}
    bad = []
    for right, wrongs in data["schreibweisen"].items():
        for wrong in wrongs:
            same = wrong == re.sub(r"[- ]", "", right.lower())          # nur ohne Bindestrich geschrieben
            if " " not in wrong and wrong != right.lower() and not same and (wrong in known or wrong in terms):
                bad.append(f"{wrong} -> {right}: gibt es als Wort")
            if len(wrong.split()) > 3:
                bad.append(f"{wrong}: zu lang")
    return bad


if __name__ == "__main__":
    data = build()
    bad = check(data)
    for line in bad:
        print("PRÜFEN:", line)
    path = ROOT / "diktat" / "grundwortschatz.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print({k: len(v) for k, v in data["gruppen"].items()}, "Schreibweisen:", sum(len(v) for v in data["schreibweisen"].values()))

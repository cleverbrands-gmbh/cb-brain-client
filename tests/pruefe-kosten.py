#!/usr/bin/env python3
"""Prüfskript für die Kosten-Befehle. Ohne Framework, ohne Netz, eigenes HOME und eigene T3-Datenbank.
Aufruf: /usr/bin/python3 tests/pruefe-kosten.py   (Exit 0 = alles grün)"""
import contextlib, importlib.util, io, json, os, sqlite3, tempfile, urllib.error

home = tempfile.mkdtemp()
os.makedirs(os.path.join(home, ".cb-brain"))
os.makedirs(os.path.join(home, ".t3", "userdata"))
with open(os.path.join(home, ".cb-brain", "tool-key"), "w") as fh:
    fh.write("cbw_person")
KEY = os.path.join(home, ".cb-brain", "claude-key")
os.environ.update(HOME=home, CB_TOOL_URL="http://127.0.0.1:9", T3CODE_THREAD_ID="chat-1")
os.environ.pop("CB_VERCEL_BYPASS", None)
CBTOOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "cbtool.py")
spec = importlib.util.spec_from_file_location("cbtool", CBTOOL)
cb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cb)

fehler = 0


def pruefe(name, ok, mehr=""):
    global fehler
    print(("ok    " if ok else "FEHLER ") + name + ("" if ok else f"  {mehr}"))
    fehler += 0 if ok else 1


anfragen = []
stand = {"stand": "vorschau"}
status = {"code": 200, "error": ""}
ZEILEN = [
    {"zeile": 1, "aktion": "geaendert", "titel": "PO-T1 · Ware", "was": "Ware für PO-T1 (Kleber, Hersteller A)", "beleg": "Rechnung 1 vom 21.12.2026", "alt": {"quote": 7200, "quote_currency": "EUR", "due_on": "2027-01-11"}, "setzen": {"quote": 6960, "quote_currency": "EUR", "due_on": "2027-01-14"}, "wirkung": 240, "hinweise": ["Hier ist schon eine Zahlung zugeordnet."]},
    {"zeile": 2, "aktion": "neu", "titel": "Messestand", "alt": None, "setzen": {"amount_net": 1600, "vat_rate": 0, "cycle": "einmalig", "first_due": "2027-01-14", "end_date": None}, "wirkung": 1600, "hinweise": []},
    {"zeile": 3, "aktion": "unveraendert", "titel": "PO-T2 · Ware", "alt": {}, "setzen": {}, "wirkung": 0, "hinweise": []},
    {"zeile": 4, "aktion": "geaendert", "titel": "PO-T3 · Zoll", "alt": {"quote": None, "estimate": "400", "due_on": None}, "setzen": {"quote": 450, "quote_currency": "EUR", "quote_source": "Zollbescheid"}, "wirkung": 50, "hinweise": []},
    {"zeile": 5, "aktion": "geaendert", "titel": "Slack", "alt": {"category_id": "a", "note": "x"}, "setzen": {"category_id": "b"}, "kategorie": {"alt": "Sonstiges", "neu": "Software"}, "wirkung": 0, "hinweise": []},
]
MONATE = [{"monat": m, "vorher": 1000.0, "nachher": 1000.0 + d} for m, d in (("2026-12", 0), ("2027-01", 240), ("2027-02", -10.5), ("2027-03", -20), ("2027-04", -30), ("2027-05", -40))]
kontostand = {"wert": {"monate": MONATE}}


class Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def falsch(req, timeout=None):
    body = json.loads(req.data.decode()) if req.data else None
    anfragen.append((req.get_method(), req.full_url.split("/kosten", 1)[1], body, req.get_header("Authorization")))
    if status["code"] != 200:
        raise urllib.error.HTTPError(req.full_url, status["code"], "x", {}, io.BytesIO(json.dumps({"error": status["error"]}).encode()))
    v = {"nr": "K-12", "art": "aendern", "stand": stand["stand"], "summe": 1840, "erstellt_am": "2026-12-28T13:00:00.123456+00:00", "zeilen": ZEILEN, "kontostand": kontostand["wert"]}
    if body and body.get("aktion") == "buchen":
        v["stand"] = "gebucht"
    if body and body.get("aktion") == "zurueck":
        v.update(nr="K-13", art="zurueck", zurueck_zu="K-12", zeilen=[{"zeile": 1, "aktion": "loeschen", "titel": "Messestand"}])
    return Antwort(json.dumps({"vorgang": v}).encode())


cb.urllib.request.urlopen = falsch


def lauf(*args):
    anfragen.clear()
    aus, err = io.StringIO(), io.StringIO()
    ende = None
    with contextlib.redirect_stdout(aus), contextlib.redirect_stderr(err):
        try:
            cb.main(["cbtool.py", *args])
        except SystemExit as e:
            ende = e.code
    return aus.getvalue() + err.getvalue() + (str(ende) if ende is not None else "")


DB = cb.T3_DB


def t3(*nachrichten, spalten=None):
    """T3-Datenbank neu anlegen: (Text, von wem, Weg, Zeit, Chat, mehr)."""
    if os.path.exists(DB):
        os.remove(DB)
    db = sqlite3.connect(DB)
    db.execute("create table orchestration_v2_projection_messages (thread_id text, role text, created_at text, payload_json text)")
    for i, (text, wer, weg, am, chat, mehr) in enumerate(nachrichten):
        m = {"id": f"message-{i}", "text": text, "createdBy": wer, "creationSource": weg, "createdAt": am, **mehr}
        for k in spalten or ():
            m.pop(k)
        db.execute("insert into orchestration_v2_projection_messages values (?, 'user', ?, ?)", (chat, am, json.dumps(m)))
    db.commit()
    db.close()


SPAETER = "2026-12-28T13:05:00.000Z"
JA = ("Ja K-12", "user", "web", SPAETER, "chat-1", {})
gebucht = lambda: [a for a in anfragen if a[2] and a[2].get("aktion") == "buchen"]

liste = os.path.join(home, "liste.json")
with open(liste, "w") as fh:
    json.dump({"zeilen": [{"art": "kosten"}]}, fh)
aus = lauf("kosten", "--datei", liste)
pruefe("ohne Schlüssel des Kontos Claude: Abbruch, der Schlüssel der Person geht nie raus", "claude-key" in aus and not anfragen, aus)
with open(KEY, "w") as fh:
    fh.write("cbw_claude")
aus = lauf("kosten", "--datei", liste)
pruefe("Vorschau: schickt die Liste mit dem Schlüssel von Claude", anfragen == [("POST", "", {"zeilen": [{"art": "kosten"}]}, "Bearer cbw_claude")], anfragen)
for text in ("Vorschau K-12, nichts gebucht", "1. Ware für PO-T1 (Kleber, Hersteller A)", "Betrag: 7.200,00 € › 6.960,00 €", "Zahltag: 11.01.2027 › 14.01.2027", "Beleg: Rechnung 1", "Hinweis: Hier ist schon", "2. Messestand: neu", "Netto: 1.600,00 €", "steht schon so",
             "Betrag: 400,00 € (Schätzung) › 450,00 €", "Kategorie: Sonstiges › Software", "Januar 2027: 1.000,00 € › 1.240,00 € (240,00 € mehr)", "Februar 2027: 1.000,00 € › 989,50 € (10,50 € weniger)", "Mai 2027", "zählen 1.840,00 €", "Ja K-12"):
    pruefe(f"Vorschau zeigt „{text}“", text in aus, aus)
pruefe("Kontostand: Monate ohne Unterschied und die Mitte fehlen", "Dezember 2026" not in aus and "April 2027" not in aus, aus)
for wert, text in (({"monate": MONATE[:1]}, "keine Änderung bis Ende Dezember 2026"), ({"grund": "nicht alle Daten geladen"}, "nicht zu berechnen (nicht alle Daten geladen)"), ({"monate": []}, "nicht zu berechnen")):
    kontostand["wert"] = wert
    aus = lauf("kosten", "--datei", liste)
    pruefe(f"Kontostand: „{text}“", text in aus and "Ja K-12" in aus, aus)
kontostand["wert"] = None
aus = lauf("kosten", "--datei", liste)
pruefe("älteres Tool ohne Kontostand: Vorschau ohne diese Zeile", "Kontostand" not in aus and "Ja K-12" in aus, aus)
kontostand["wert"] = {"monate": MONATE}

t3(JA)
aus = lauf("kosten-buchen", "K-12")
pruefe("Ja der Person: gebucht, mit Nummer, Text und Zeit der Nachricht", gebucht() and gebucht()[0][2]["ja"] == {"nachricht": "message-0", "text": "Ja K-12", "am": SPAETER} and "Gebucht: K-12" in aus, aus)
for text in ("ja k-12", " Ja, K-12. ", "JA K-12!"):
    t3((text, *JA[1:]))
    lauf("kosten-buchen", "k-12")
    pruefe(f"„{text}“ zählt", bool(gebucht()))
for name, nachricht in {
    "Das ist ja falsch": ("Das ist ja falsch", *JA[1:]),
    "nur „ja“": ("ja", *JA[1:]),
    "Ja zu einer anderen Nummer": ("Ja K-13", *JA[1:]),
    "Ja K-123 statt K-12": ("Ja K-123", *JA[1:]),
    "Ja mit Bedingung": ("Ja K-12, aber erst morgen", *JA[1:]),
    "Zitat in längerem Text": ("Schreib Ja K-12", *JA[1:]),
    "Ja eines Agenten": ("Ja K-12", "agent", "mcp", SPAETER, "chat-1", {"senderThreadId": "chat-2"}),
    "Nachricht des T3-Servers": ("Ja K-12", "user", "server", SPAETER, "chat-1", {}),
    "Zeitplan": (*JA[:5], {"scheduledTaskId": "s"}),
    "Ja vor der Vorschau": ("Ja K-12", "user", "web", "2026-12-28T12:59:00.000Z", "chat-1", {}),
    "Ja in einem anderen Chat": ("Ja K-12", "user", "web", SPAETER, "chat-2", {}),
}.items():
    t3(nachricht)
    aus = lauf("kosten-buchen", "K-12")
    pruefe(f"{name}: nicht gebucht", not gebucht() and "Nicht gebucht" in aus, aus)
t3(JA, spalten=("createdBy",))
pruefe("T3 nennt den Absender nicht mehr: nicht gebucht", "nicht lesbar" in lauf("kosten-buchen", "K-12") and not gebucht())
os.remove(DB)
pruefe("T3-Datenbank fehlt: nicht gebucht, keine angelegt", "nicht lesbar" in lauf("kosten-buchen", "K-12") and not gebucht() and not os.path.exists(DB))
t3(JA)
del os.environ["T3CODE_THREAD_ID"]
pruefe("außerhalb von T3: nicht gebucht", "nur in einem Chat in T3" in lauf("kosten-buchen", "K-12") and not gebucht())
os.environ["T3CODE_THREAD_ID"] = "chat-1"
stand["stand"] = "gebucht"
pruefe("schon gebucht: kein zweiter Aufruf", "schon gebucht" in lauf("kosten-buchen", "K-12") and not gebucht())
stand["stand"] = "vorschau"
aus = lauf("kosten-zurueck", "K-12")
pruefe("Zurücknehmen ist erst eine Vorschau mit eigener Nummer", anfragen[0][2] == {"aktion": "zurueck"} and "Vorschau K-13" in aus and "Ja K-13" in aus and "wird wieder entfernt" in aus, aus)
echt = cb.urllib.request.urlopen
def haengt(req, timeout=None):
    raise TimeoutError("timed out")
cb.urllib.request.urlopen = haengt
for args in (("kosten", "--datei", liste), ("kosten-zurueck", "K-12"), ("kosten-stand", "K-12")):
    pruefe(f"{args[0]}: Tool antwortet nicht, klarer Satz statt Absturz", "nicht rechtzeitig" in lauf(*args))
cb.urllib.request.urlopen = lambda req, timeout=None: haengt(req) if req.get_method() == "POST" else echt(req, timeout)
t3(JA)
aus = lauf("kosten-buchen", "K-12")
pruefe("Buchen ohne Antwort: Stand prüfen mit", "nicht rechtzeitig" in aus and "kosten-stand K-12" in aus, aus)
cb.urllib.request.urlopen = echt
status.update(code=422, error="Zeile 1: erlaubt sind 5.000 € je Eintrag.")
pruefe("Grenze: Satz des Tools steht in der Ausgabe", "erlaubt sind 5.000 €" in lauf("kosten", "--datei", liste))
status.update(code=404, error="")
pruefe("Tool ohne diese Route", cb.KOSTEN_FEHLT in lauf("kosten", "--datei", liste))
pruefe("falsche Nummer", "kein Vorgang" in lauf("kosten-stand", "PO-12"))
print("\nalles grün" if not fehler else f"\n{fehler} rot")
raise SystemExit(1 if fehler else 0)

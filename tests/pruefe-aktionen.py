#!/usr/bin/env python3
"""Prüfskript für `aktionen` (28.12.2026). Ohne Framework, ohne Netz, eigenes HOME, alle Aktionen erfunden: urlopen wird ersetzt, die
Prüfung liest die Anfrage, die `call` wirklich baut. Aufruf: /usr/bin/python3 tests/pruefe-aktionen.py   (Exit 0 = alles grün)"""
import importlib.util, io, json, os, sys, tempfile, urllib.error, urllib.parse

home = tempfile.mkdtemp()
os.makedirs(os.path.join(home, ".cb-brain"))
with open(os.path.join(home, ".cb-brain", "tool-key"), "w") as fh:
    fh.write("cbw_test")
os.environ["HOME"] = home
os.environ["CB_TOOL_URL"] = "http://127.0.0.1:9"
os.environ.pop("CB_VERCEL_BYPASS", None)

CBTOOL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "cbtool.py")
spec = importlib.util.spec_from_file_location("cbtool", CBTOOL)
cb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cb)

fehler = 0


def pruefe(name, ok, ausgabe=""):
    global fehler
    print(("ok    " if ok else "FEHLER ") + name + ("" if ok else f"\n{ausgabe}"))
    fehler += 0 if ok else 1


class Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


anfragen, antwort = [], {}


def urlopen(req, timeout=None):
    anfragen.append((req.get_method(), req.full_url))
    if antwort.get("status", 200) != 200:
        raise urllib.error.HTTPError(req.full_url, antwort["status"], "", {}, io.BytesIO(json.dumps(antwort["json"]).encode()))
    return Antwort(json.dumps(antwort["json"]).encode())


cb.urllib.request.urlopen = urlopen


def lauf(args, daten, status=200):
    antwort.update(json=daten, status=status)
    anfragen.clear()
    alt = sys.stdout, sys.stderr
    sys.stdout = sys.stderr = puffer = io.StringIO()
    code = 0
    try:
        cb.main(["cbtool.py", "aktionen"] + args)
    except SystemExit as e:
        code = e.code
        if isinstance(e.code, str):
            print(e.code)
    except Exception as e:  # ein Abbruch ist ein Fehlfall, kein Ende des Prüfskripts
        print(f"Abbruch: {type(e).__name__}: {e}")
    finally:
        sys.stdout, sys.stderr = alt
    return code, puffer.getvalue()


def parameter():
    return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(anfragen[0][1]).query))


STAND = {"abgerufen": "2026-12-28T10:00:00Z", "daten": "synchronisiert", "aktionenStand": "CB 28.12.2026 02:14"}
STANDZEILE = "Stand: abgerufen 28.12.2026 11:00, Daten synchronisiert, Amazon-Übersicht CB 28.12.2026 02:14\n"


def aktion(**o):
    a = {"konto": "CB", "art": "Deal", "status": "laufend", "beginn": "2026-12-19T23:00:00.000Z", "ende": "2026-12-30T22:59:59.000Z", "event": None, "umfang": "2 Artikel", "bedingung": None, "rabatt": None,
         "artikel": [{"sku": "T-1", "asin": "B0TESTAAAA", "produkt": "Testprodukt", "aktionspreis": 1234.5, "waehrung": "EUR"}, {"sku": None, "asin": "B0FREMD001", "produkt": None, "aktionspreis": None, "waehrung": None}], "hinweise": []}
    return dict(a, **o)


KORB = aktion(art="Warenkorb-Aktion", beginn="2026-12-20T17:00:00.000Z", umfang="ganzes Sortiment", bedingung="ab 4 Artikeln", rabatt="17 %", artikel=[], hinweise=["seit 27.12.2026 02:14 nicht mehr in Amazons Übersicht"], status="unklar")


def res(liste, **o):
    aw = dict({"status": "laufend und geplant", "artikel": None, "von": None, "bis": None, "art": None, "konto": None}, **o.pop("auswahl", {}))
    return dict({"auswahl": aw, "aktionen": liste, "anzahl": len(liste), "gekuerzt": False, "hinweise": [], "stand": STAND}, **o)


code, aus = lauf([], res([aktion(), KORB]))
pruefe("ohne Angabe: GET /aktionen, nur das Limit", anfragen == [("GET", "http://127.0.0.1:9/api/brain-read/aktionen?limit=200")], str(anfragen))
pruefe("Liste mit Artikeln, Preis, unbekanntem Artikel, Bedingung, Rabatt und Hinweis", aus == (
    "Aktionen bei Amazon, laufend und geplant (2):\n"
    "  Deal · laufend · 20.12.2026 bis 30.12.2026 · CB\n"
    "    T-1 · Testprodukt · 1.234,50 €\n"
    "    ohne SKU · nicht im Tool, ASIN B0FREMD001 · Preis unbekannt\n"
    "  Warenkorb-Aktion · unklar · 20.12.2026 18:00 bis 30.12.2026 · CB · ab 4 Artikeln · 17 % · ganzes Sortiment\n"
    "    Hinweis: seit 27.12.2026 02:14 nicht mehr in Amazons Übersicht\n" + STANDZEILE), aus)

alles = ["--status", "Beendet", "--artikel", "T-1 & Co", "--von", "2026-11-01", "--bis", "2026-11-30", "--art", "deal", "--konto", "HLC", "--limit", "5"]
lauf(alles, res([]))
pruefe("alle Filter gehen mit, Schreibweise wie im Tool", parameter() == {"status": "beendet", "artikel": "T-1 & Co", "von": "2026-11-01", "bis": "2026-11-30", "art": "deal", "konto": "hlc", "limit": "5"}, str(anfragen))
lauf(["--tag", "2026-12-24"], res([]))
pruefe("--tag geht mit", parameter() == {"tag": "2026-12-24", "limit": "200"}, str(anfragen))

for name, args in (("Status", ["--status", "offen"]), ("Art", ["--art", "rabatt"]), ("Konto", ["--konto", "inc"]), ("Datum", ["--von", "2026-02-30"]), ("Limit", ["--limit", "0"]), ("Option", ["--suche", "x"]), ("Artikel ohne Wert", ["--artikel"])):
    code, aus = lauf(args, res([]))
    pruefe(f"falsche Angabe ({name}): Exit 2, keine Anfrage", code == 2 and not anfragen, aus)

URTEILE = [{"konto": "CB", "von": "2026-12-21", "bis": "2026-12-23", "art": "Deal", "urteil": "nein", "grund": "G1"}, {"konto": "CB", "von": "2026-12-24", "bis": "2026-12-24", "art": "Deal", "urteil": "unbekannt", "grund": "G2"}]
frage = {"sku": "T-1", "asin": "B0TESTAAAA", "produkt": "Testprodukt", "urteile": URTEILE}
code, aus = lauf(["--artikel", "T-1"], res([], artikelTage=frage, auswahl={"status": "alle", "von": "2026-12-21", "bis": "2026-12-24"}))
pruefe("Artikel: Urteil mit Grund zuerst, unbekannt bleibt unbekannt", aus == (
    "T-1 · Testprodukt · B0TESTAAAA:\n  Deal · CB · 21.12.2026 bis 23.12.2026: nein (G1)\n  Deal · CB · 24.12.2026: unbekannt (G2)\n"
    "Aktionen bei Amazon, alle, 21.12.2026 bis 24.12.2026: keine sicher zuzuordnen. Das ist kein Nein, es gilt das Urteil oben.\n" + STANDZEILE), aus)
code, aus = lauf(["--artikel", "T-1"], res([], artikelTage=dict(frage, urteile=URTEILE[:1])))
pruefe("Artikel: nur bei einem klaren Urteil heißt es „keine gefunden“, das Konto steht immer da", "  Deal · CB · 21.12.2026 bis 23.12.2026: nein (G1)\nAktionen bei Amazon, laufend und geplant: keine gefunden.\n" in aus, aus)
code, aus = lauf(["--artikel", "B0FREMD001"], res([], artikelTage={"sku": None, "asin": "B0FREMD001", "produkt": None, "urteile": [URTEILE[1], dict(URTEILE[1], konto="HLC")]}))
pruefe("zwei Konten; Artikel ohne Produkt", "ohne SKU · nicht im Tool · B0FREMD001:\n  Deal · CB · 24.12.2026" in aus and "  Deal · HLC · 24.12.2026" in aus, aus)

ohne = aktion(artikel=[{"sku": "T-1", "asin": "B0TESTAAAA", "produkt": "Testprodukt"}])
del ohne["rabatt"]
code, aus = lauf([], res([ohne], hinweise=["CB ist nicht aktuell: letzte Übersicht 26.12.2026 02:14.", "Preise nicht freigegeben."]))
pruefe("ohne Preisrecht: kein Preis, auch nicht „unbekannt“, Hinweise wörtlich", "    T-1 · Testprodukt\n" in aus and "Preis unbekannt" not in aus and "Hinweis: CB ist nicht aktuell: letzte Übersicht 26.12.2026 02:14.\nHinweis: Preise nicht freigegeben.\nStand: " in aus, aus)

code, aus = lauf([], res([aktion()], anzahl=9, gekuerzt=True))
pruefe("Gekürzt wird gesagt", "(9, gezeigt 1):" in aus and "Gekürzt: 1 von 9 gezeigt" in aus, aus)

NEIN = "Amazon-Aktionen sind für dieses Konto noch nicht freigegeben. Darüber entscheidet Max."
code, aus = lauf([], {"error": NEIN}, 403)
pruefe("403: der Satz des Tools wörtlich, sonst nichts", aus == NEIN + "\n" and code == NEIN, aus)
code, aus = lauf([], {"error": "Daten gerade nicht erreichbar."}, 502)
pruefe("502: Fehler statt leerer Liste", aus == "Daten gerade nicht erreichbar.\n", aus)

print("\nalles grün" if not fehler else f"\n{fehler} rot")
sys.exit(1 if fehler else 0)

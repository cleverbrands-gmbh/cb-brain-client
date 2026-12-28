#!/usr/bin/env python3
"""Gemeinsamer Kern des Plugins cb-brain-client: spricht mit dem CleverBrands-Tool über den
persönlichen Schlüssel (Bearer cbw_…). Kein GitHub, kein GBrain-Login — das Tool ist die einzige Tür.

Dateien:  ~/.cb-brain/tool-key   der Schlüssel aus dem Tool (Wiki › Verbinden)
          ~/.cb-brain/tool-url   optional, Standard https://company-interface.vercel.app

Befehle:  cbtool.py setup <schlüssel> [url] Schlüssel prüfen (Ping) und speichern; url nur für Vorschau-Adressen
          cbtool.py ping                    Verbindung prüfen
          cbtool.py search <frage> [n]      Treffer als JSON
          cbtool.py drop [--via session] <text>                 Text in die Inbox (session = Sitzungsauszug)
          cbtool.py drop-file [--started <epoch>] [--scanned <n>] <pfad> [...]
                                            Dateien (.md/.txt) in die Inbox; Maße für /wiki-extract

Aufgaben: cbtool.py aufgaben [--fuer ich|alle|<name>] [--status offen|wartet|erledigt|alle] [--suche <text>] [--limit <n>]
          cbtool.py aufgabe CB-123
          cbtool.py aufgabe-neu --titel <text> [--beschreibung <text>] [--fuer <name>] [--faellig YYYY-MM-DD] [--prio 1-4]
                                [--groesse klein|mittel|gross]
          cbtool.py aufgabe-aendern CB-123 [--erledigt | --offen] [--ergebnis <satz>] [--notiz <text>]
                                            [--faellig YYYY-MM-DD | --faellig-weg] [--grund <text>] [--prio 1-4]
                                            [--fuer <name> | --fuer-weg] [--groesse klein|mittel|gross]
                                            [--wartet-auf <wer> | --wartet-weg]
          --wartet-auf: liegt bei jemand anderem (z. B. Lüschow); das Tool merkt sich seit wann und zeigt nach drei
          Werktagen „nachfassen“. --wartet-weg: liegt wieder bei uns. aufgaben --status wartet listet sie.
          cbtool.py erledigt --titel <text> --groesse klein|mittel|gross --ergebnis <satz> [--notiz <text>]
                                            erledigte Arbeit für sich selbst eintragen (nur nach Ja der Person)
          --ergebnis: ein Satz (10-2000 Zeichen), was herauskam und wo es liegt, mit Link zum Beleg, wo es einen
          gibt. Ab Mo 26.10.2026 Pflicht beim Erledigen; an erledigten Aufgaben auch allein änderbar.
          --groesse: klein unter 1 Stunde, mittel etwa ein halber Tag, groß ab einem Tag (Punkte 1/3/5).
          --grund: ein Satz (1-300 Zeichen), warum sich eine bestehende Frist ändert; nur mit --faellig
          oder --faellig-weg. Ab 19.10.2026 Pflicht, sobald die Aufgabe schon eine Frist hatte.
          Prio: 1 niedrig, 2 mittel, 3 hoch, 4 dringend. Löschen geht nur im Tool.

Ware:     cbtool.py bestellungen [--status offen|alle] [--suche <text>] [--limit <n>]
          cbtool.py bestellung PO-049                    (wörtlich oder eindeutiger Anfang)
          cbtool.py sendungen [--status offen|alle] [--suche <text>] [--limit <n>] [--abweichung]
          cbtool.py sendung IN-2026-0039                 (oder Amazon-Shipment-ID)
          cbtool.py bestand [--suche <sku|name>] [--limit <n>]
          cbtool.py bestand-herkunft <sku>               (alle Bewegungen je Lager mit Saldo, SKU wörtlich)
          cbtool.py faelle                               (Reklamationsfälle ab Stufe pruefen, dazu ungeprüfte Positionen)
          cbtool.py fall <FBA-ID> <sku>                  (ein Fall mit Saldo, Tagen und bestehender Arbeit, SKU wörtlich)
          cbtool.py bestellplanung [--status faellig|ueberfaellig|alle|vorschlag|angepasst|bestaetigt]
                                   [--suche <text>] [--marktplatz DE|US|alle] [--limit <n>]
          cbtool.py absatz [--suche <sku|name>] [--von YYYY-MM-DD] [--bis YYYY-MM-DD]
                           [--kanal amazon|shop|alle] [--je produkt|tag|woche]
          Lesen. Limit 1-200 (Standard 50, bestand 200). Bis drei Treffer: mit Einzelheiten und Link.
          cbtool.py bestellung-eta PO-020 --eta YYYY-MM-DD --grund <satz> [--quelle <link>] [--ausfuehren]
                                   bestätigten Termin einer offenen PO verschieben; ohne --ausfuehren nur Vorschau,
                                   mit --ausfuehren eintragen (nur nach Ja der Person)
          --grund: ein Satz (1-300 Zeichen), warum sich der Termin ändert, wörtlich von der Person oder aus der
          Quelle mit ihrem Ja. --quelle: Beleg in einer Zeile, z. B. Mail-Link. Nur der Termin ändert sich; die
          PO braucht schon einen bestätigten Termin (den ersten trägt man im Tool mit der AB ein).
          cbtool.py bestellung-meilenstein PO-032 --schritt fertig|konfektionierer-eingang|konfektionierer-versand|eingang
                                   --datum YYYY-MM-DD --beleg <satz> (--menge <n> | --position SKU=<n> ...)
                                   [--standort <code>] [--ueberlieferung --notiz <satz>] [--schluessel <id>] [--ausfuehren]
                                   Meilenstein oder Wareneingang melden. Ohne --ausfuehren nur Vorschau (nichts
                                   geschrieben); mit --ausfuehren eintragen, nur nach Ja der Person. Hilfe: --help
          cbtool.py einsendung-status IN-2026-0046 --schritt abgeholt|eingebucht --datum YYYY-MM-DD
                                   --beleg <satz> --grund <satz> [--schluessel <id>] [--ausfuehren]
                                   Einsendung als abgeholt oder eingebucht melden (bucht wie im Tool). Ohne
                                   --ausfuehren nur Vorschau; mit --ausfuehren eintragen, nur nach Ja. Hilfe: --help
          cbtool.py sendung-abholen PO-032 [PO-033 ...] --datum YYYY-MM-DD [--amazon FBA…] [--spediteur <name>]
                                   --beleg <satz> --grund <satz> [--schluessel <id>] [--ausfuehren]
                                   Abholung einer Direktlieferung erfassen (wie „Abholung erfassen“ im Tool). Ohne
                                   --ausfuehren nur Vorschau; mit --ausfuehren eintragen, nur nach Ja. Hilfe: --help
          cbtool.py einsendung-starten --lager <code> --bereit-ab YYYY-MM-DD --position SKU=<n>[@JJJJ-MM-TT] ...
                                   --beleg <satz> [--schluessel <id>] [--ausfuehren]
                                   Einsendungs-Auftrag starten, ruft Amazon. Ohne --ausfuehren nur Vorschau; mit
                                   --ausfuehren starten, nur nach Ja. Hilfe: --help
          cbtool.py einsendung-stand <id>  Stand, Prüfliste und Klärung eines Auftrags

Kosten:   cbtool.py kosten --datei <liste.json>   Vorschau einer Liste mit Kosten, Zahltagen, Fixkosten. Ändert nichts, nennt K-12.
          cbtool.py kosten-buchen K-12    Bucht genau diese Vorschau, wenn die Person in diesem T3-Chat „Ja K-12“ geschrieben hat.
          cbtool.py kosten-zurueck K-12   Neue Vorschau mit den alten Werten, braucht wieder ein Ja.
          cbtool.py kosten-stand K-12     Vorgang ansehen.
          Nur mit dem Schlüssel des Kontos Claude (~/.cb-brain/claude-key). Aufbau der Liste: Skill /kosten.

Journal:  cbtool.py journal [--form lage|kurz|voll] [--seit 2d|12h|YYYY-MM-DD|alles] [--von <name>]
                          [--ref PO-032|--projekt P-1|--suche <text>] [--art <art>|fakten]
                          [--bereich <b>] [--limit 1…200] [--mit-aufgaben]
          cbtool.py journal --weiter <Seitenmarke> | --nr J-123[,J-124]
          cbtool.py journal-auto --art <art> --bereich <b> --text <satz> --beleg <satz>
                          [--quelle <Vorgangs-ID>] [--ref <nummer>] [--faellig YYYY-MM-DD]
          cbtool.py journal-sync   Fällige Einträge dieses Zugangs erneut zustellen
          cbtool.py journal-neu --art ereignis|entscheidung|zusage|uebergabe --text <satz> --beleg <satz>
                          [--ref <nummer>] [--ref-art mail|sonstiges|…] [--faellig YYYY-MM-DD]
                          [--bereich supply_chain|sales|finanzen|team|allgemein|privat] [--passiert YYYY-MM-DDTHH:MM]
          Reine Historie: was ohne Buchung passiert ist (Mail, Entscheidung, Zusage, Übergabe), eine Zeile je Handlung
          mit Beleg. Lesen zeigt dazu die Fakten aus dem Tool (Stationen, Termine, Bewegungen, Aufgaben-Wechsel).
          Offenes lebt nur in Aufgaben: eine Übergabe ist eine Aufgabe (aufgabe-neu) plus journal-neu --art uebergabe
          --ref CB-123. Aufgaben-Ereignisse schreibt das Tool selbst, nie von Hand. Zusage: --faellig Pflicht. Ein
          wiederholter Befehl schreibt nicht doppelt (Schlüssel aus dem Inhalt und dem Tag).

Projekte: cbtool.py projekte [--ausnahmen | --neu-seit YYYY-MM-DD | --ref CB-345|PO-032|IN-…|SKU]
          cbtool.py projekt P-6 [--schritte-alle]          (P-n, Name, Namensanfang oder SKU eines Projektprodukts)
          cbtool.py projekt-bezug P-6 (--aufgabe CB-218 | --bestellung PO-032 | --einsendung IN-… | --produkt <sku>)
                          --beleg <satz> [--loesen] [--schluessel <id>] [--ausfuehren]
          cbtool.py projekt-schritte P-6 (--art <art> --titel <text> [--sku <sku>] [--schritt-schluessel <s>]
                          [--hinweis <text>] [--braucht S-1,<s>] | --liste <datei|-> | --pflichtpunkte)
                          --beleg <satz> [--schluessel <id>] [--ausfuehren]
          cbtool.py schritt-aktion S-412 --aktion beginnen|erledigen|entfaellt|wieder_offen|problem|loesen --beleg <satz>
                          [--am <zeitpunkt>] [--grund <satz>] [--fundort <link>] [--freigabe-von <name>]
                          [--freigabe-beleg <id>] [--schluessel <id>] [--ausfuehren]
          cbtool.py schritt-uebernehmen S-412 --fuer <name> [--frist YYYY-MM-DD] [--titel <text>] --beleg <satz>
                          [--schluessel <id>] [--ausfuehren]
          Lesen zeigt die Akte des Tools. Schreiben: ohne --ausfuehren nur Vorschau, mit --ausfuehren eintragen, nur nach
          Ja der Person. Das Tool entscheidet, wer was darf; seine Ablehnung steht wörtlich in der Ausgabe. Hilfe: --help

Kontakt:  cbtool.py kontakt <adresse|domain|firma> [--json]
          Kontaktgeschichte vor jeder Mail: Zuordnung zu Lieferant/Partner, offene Bestellungen und Sendungen, letzte
          Journal-Zeilen, Wiki-Seite und die fertige Gmail-Suche (mail_suche). Das Tool liest keine Mails: die Suche
          führt jeder Bot mit seiner eigenen Gmail-Verbindung aus. Erkennt selbst: name@firma.de, firma.de, sonst Firma.
Kasse:    cbtool.py kasse                                    Stand, eigene Meldungen, zu prüfende Meldungen
          cbtool.py kasse-melden --betrag 6,60 --datum YYYY-MM-DD --empfaenger <name> [--fuer <name>]
          cbtool.py kasse-widersprechen --meldung <nr> --grund <text>
          cbtool.py kasse-erlassen --fuer <name> --tag YYYY-MM-DD [--bis YYYY-MM-DD] --grund <text>
          Das Tool rechnet und entscheidet, wer was darf (Kassenwart Mats, für Mats' Beträge Max).
          Das Skript liest keine Bilder: Betrag, Datum und Empfänger liest Claude vom Screenshot ab.
"""
# macOS bringt ab Werk nur Python 3.9 mit, und `python3` zeigt ohne Homebrew darauf (Issue #1, 18.09.).
# Ohne diese Zeile wertet 3.9 die Typhinweise `str | None` beim Laden aus und bricht mit TypeError ab.
from __future__ import annotations

import http.client, json, os, re, stat, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

HOME = os.path.expanduser("~/.cb-brain")
TOKEN_FILE = os.path.join(HOME, "tool-key")
URL_FILE = os.path.join(HOME, "tool-url")
DEFAULT_URL = "https://company-interface.vercel.app"
TIMEOUT = 8.0
# Dateien schreibt der Server einzeln ins Inbox-Repo, ein Commit je Datei, rund 0,7 s je Stück.
# 21 Dateien liefen deshalb am 18.09. in den 8-Sekunden-Abbruch, während der Server weiterschrieb;
# die Wiederholung legte alles doppelt an. Drop und drop-file warten länger (Issue #1 im Tool-Repo).
TIMEOUT_DROP = 180.0
BATCH_FILES = 5  # je Aufruf, damit eine Störung höchstens fünf Dateien betrifft


def _read(path: str) -> str | None:
    try:
        return open(path, encoding="utf-8").read().strip() or None
    except OSError:
        return None


def tool_url() -> str:
    env = os.environ.get("CB_TOOL_URL")
    if env:
        return env.rstrip("/")
    try:
        return open(URL_FILE, encoding="utf-8").read().strip().rstrip("/") or DEFAULT_URL
    except OSError:
        return DEFAULT_URL


def token() -> str | None:
    try:
        t = open(TOKEN_FILE, encoding="utf-8").read().strip()
        return t or None
    except OSError:
        return None


def _mit_status(text: str, status: int) -> SystemExit:
    """Abbruch mit dem HTTP-Status daran, für Befehle, die je Status anders antworten müssen."""
    fehler = SystemExit(text)
    fehler.status = status
    return fehler


def call(path: str, body=None, method: str = "POST", key: str | None = None, timeout: float = TIMEOUT, via: str = "skill", plain_errors: bool = False, bei_404: str | None = None):
    # plain_errors: Fehlertext des Servers ohne „Tool antwortet …“ und mit der Liste gültiger Namen (Aufgaben-Befehle).
    # bei_404: eigener Text, wenn es die Route im Tool noch nicht gibt (Kasse vor dem Live-Gang).
    key = key or token()
    if not key:
        raise SystemExit("Kein Schlüssel. Im Tool unter Wiki › Verbinden erzeugen, dann: /wiki-setup <schlüssel>")
    data = json.dumps(body).encode() if body is not None else None
    # X-CB-Via: der Weg der Anfrage für die Messung im Tool (hook | skill | session | extraktion), kein Inhalt.
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "Accept": "application/json", "X-CB-Via": via}
    bypass = os.environ.get("CB_VERCEL_BYPASS") or _read(os.path.join(HOME, "bypass"))
    if bypass:
        headers["x-vercel-protection-bypass"] = bypass  # nur für Vorschau-Adressen hinter Vercel-SSO
    req = urllib.request.Request(tool_url() + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        msg = ""
        namen = []
        try:
            payload = json.loads(e.read().decode("utf-8"))
            msg = payload.get("error", "")
            namen = payload.get("namen") or []
            treffer = payload.get("treffer") or []  # mehrdeutige Bestellnummer (Lesezugang)
            if len(treffer) > 10:
                namen = treffer[:10] + [f"und {len(treffer) - 10} weitere; die Nummer genauer angeben"]
            elif treffer:
                namen = treffer
            # Der Server nennt bei einem Teilfehler die schon geschriebenen Pfade; sie gehören
            # in die Meldung, sonst wirft der Nutzer alles erneut ein (Astra-Review 18.09.2026).
            for p in payload.get("paths", []):
                print(f"In der Inbox: {p}")
        except Exception:
            pass
        if e.code == 401:
            raise _mit_status("Schlüssel wird nicht angenommen (401). Im Tool unter Wiki › Verbinden prüfen oder neu erzeugen.", 401)
        if e.code == 404 and bei_404:
            raise SystemExit(bei_404)
        if plain_errors:
            if namen and "Möglich:" not in msg:  # nicht doppelt, falls der Server die Namen schon nennt
                msg = (msg.rstrip() + (" " if msg.rstrip().endswith(".") else ". ") if msg else "") + "Möglich: " + ", ".join(namen)
            raise _mit_status(msg or f"Tool antwortet {e.code}.", e.code)
        raise _mit_status(f"Tool antwortet {e.code}: {msg}", e.code)
    except urllib.error.URLError as e:
        raise SystemExit(f"Tool nicht erreichbar ({tool_url()}): {e.reason}")


def cmd_setup(key: str, url: str | None = None) -> None:
    key = key.strip()
    if not key.startswith("cbw_") or len(key) != 36:
        raise SystemExit("Das sieht nicht wie ein Schlüssel aus (erwartet cbw_ und 32 Zeichen).")
    os.makedirs(HOME, exist_ok=True)
    if url:
        # Vorschau-Adresse aus dem Tool (die Onboarding-Seite hängt sie an, wenn sie nicht auf Produktion läuft).
        with open(URL_FILE, "w", encoding="utf-8") as f:
            f.write(url.strip().rstrip("/") + "\n")
    else:
        # Ohne Adresse gilt wieder Produktion: eine alte Vorschau-Adresse darf nicht hängen bleiben.
        try:
            os.remove(URL_FILE)
        except OSError:
            pass
    res = call("/api/brain-read/ping", method="GET", key=key)
    with open(TOKEN_FILE, "w", encoding="utf-8") as f:
        f.write(key + "\n")
    os.chmod(TOKEN_FILE, stat.S_IRUSR | stat.S_IWUSR)
    print(f"Verbunden als {res.get('name', '?')}. Schlüssel liegt in {TOKEN_FILE}.")


def cmd_ping() -> None:
    res = call("/api/brain-read/ping", method="GET")
    print(f"Verbunden als {res.get('name', '?')} ({tool_url()}).")


def cmd_search(query: str, limit: int = 5) -> None:
    res = call("/api/brain-read/search", {"query": query, "limit": limit})
    print(json.dumps(res.get("hits", []), ensure_ascii=False, indent=2))


def cmd_drop(text: str, via: str | None = None) -> None:
    body = {"text": text}
    if via == "session":
        body["via"] = "session"  # Sitzungsauszug aus /drop session, nur für die Messung
    res = call("/api/brain-read/drop", body, timeout=TIMEOUT_DROP, via=via or "skill")
    for p in res.get("paths", []):
        print(f"In der Inbox: {p}")
    print("Sichtbar im Wiki nach dem nächsten Ingest-Lauf (nachts).")


MAX_CHARS_FILE = 400_000  # Grenze des Eingangs; darüber lehnt der Server ab (413)


def cmd_drop_files(paths: list[str], started: float | None = None, scanned: int | None = None) -> None:
    # Erst alles lesen und prüfen, dann senden: Sonst liegen die ersten Stapel schon im Eingang,
    # während der Abbruch behauptet, es sei nichts eingeworfen (Astra-Review 18.09.2026).
    files = []
    zu_gross = []
    leer = []
    for p in paths:
        p = os.path.expanduser(p)
        if not p.lower().endswith((".md", ".txt", ".markdown")):
            raise SystemExit(f"Nur .md oder .txt: {p}")
        with open(p, encoding="utf-8", errors="replace") as f:
            text = f.read()
        name = os.path.basename(p)
        if len(text.strip()) == 0:
            leer.append(name)
            continue
        # Wie JavaScript zählen (UTF-16-Einheiten), sonst lässt der Client Dateien durch,
        # die der Server ablehnt (Astra-Review 18.09.2026, dritter Durchgang, Befund 3).
        laenge = len(text.strip().encode("utf-16-le")) // 2
        if laenge > MAX_CHARS_FILE:
            zu_gross.append(f"{name} ({laenge} Zeichen)")
            continue
        files.append({"name": name, "text": text})
    if zu_gross:
        raise SystemExit("Zu groß für den Eingang (Grenze %d Zeichen), nichts eingeworfen:\n  %s\nBitte teilen und erneut einwerfen." % (MAX_CHARS_FILE, "\n  ".join(zu_gross)))
    if leer:
        print(f"Übersprungen, weil leer: {', '.join(leer)}")
    if not files:
        raise SystemExit("Keine Datei mit Inhalt.")
    # In Stapeln senden: der Server schreibt einen Commit je Datei, ein großer Aufruf lief am 18.09.
    # in den Abbruch, während er weiterschrieb. Der letzte Stapel trägt die Maße aus /wiki-extract.
    paths = []
    for i in range(0, len(files), BATCH_FILES):
        batch = files[i:i + BATCH_FILES]
        body = {"files": batch}
        if (started or scanned) and i + BATCH_FILES >= len(files):
            # `total` ist die Zahl aller Dateien dieses Einwurfs; ohne sie zählte die Messung nur
            # den letzten Stapel (Astra-Review 18.09.2026, Befund 6).
            body["extract"] = {"ms": int((time.time() - started) * 1000) if started else None, "scanned": scanned, "total": len(files)}
        try:
            res = call("/api/brain-read/drop", body, timeout=TIMEOUT_DROP, via="extraktion")
        except BaseException:  # auch Zeitlimit und Abbruch: der Nutzer muss den Stand sehen
            # Was vorher durchging, liegt im Eingang. Das muss der Nutzer sehen, sonst wirft er
            # alles erneut ein (Astra-Review 18.09.2026, zweiter Durchgang, Befund 3).
            for p in paths:
                print(f"In der Inbox: {p}")
            print(f"Abbruch bei Stapel ab Datei {i + 1} von {len(files)}. Die oben genannten liegen im Eingang; ob dieser Stapel noch angekommen ist, ist offen. Vor einem erneuten Versuch im Tool unter Wiki nachsehen.")
            raise
        paths.extend(res.get("paths", []))
    for p in paths:
        print(f"In der Inbox: {p}")
    print("Sichtbar im Wiki nach dem nächsten Ingest-Lauf (nachts).")


def _pop_option(args: list[str], name: str) -> str | None:
    """Entfernt `--name wert` aus args und gibt wert zurück."""
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            val = args[i + 1]
            del args[i:i + 2]
            return val
        del args[i]
    return None


# ---------------------------------------------------------------- Aufgaben (Vertrag T-15, 14.10.2026)

AUFGABEN = "/api/brain-read/aufgaben"
try:
    from zoneinfo import ZoneInfo  # ab 3.9 dabei
    BERLIN = ZoneInfo("Europe/Berlin")
except Exception:  # ohne Zeitzonendaten bleibt der Tag in der Zone des Servers
    BERLIN = None


def _tag(wert: str | None, jahr: bool = False) -> str | None:
    """`2026-10-16` oder ISO-Zeitpunkt → `16.10.` (Zeitpunkte in Europe/Berlin)."""
    if not wert:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?$", wert.strip())
    if not m:
        return wert
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if m.group(4) and m.group(7):  # Zeitpunkt mit Zone: auf Berliner Kalendertag umrechnen
        tz = m.group(7)
        off = 0 if tz == "Z" else (1 if tz[0] == "+" else -1) * (int(tz[1:3]) * 60 + int(tz[-2:]))
        try:
            t = datetime(y, mo, d, int(m.group(4)), int(m.group(5)), int(m.group(6) or 0), tzinfo=timezone(timedelta(minutes=off)))
            if BERLIN:
                t = t.astimezone(BERLIN)
            y, mo, d = t.year, t.month, t.day
        except ValueError:
            pass
    return f"{d:02d}.{mo:02d}." + (str(y) if jahr else "")


def _wartet_text(a: dict) -> str:
    """„wartet auf Lüschow seit 29.10., nachfassen 03.11.“ (mit „fällig“, wenn das Tool es so meldet)."""
    text = f"wartet auf {a['wartetAuf']}"
    if a.get("wartetSeit"):
        text += f" seit {_tag(a['wartetSeit'])}"
    if a.get("nachfassenAm"):
        text += f", nachfassen {'fällig ' if a.get('nachfassenFaellig') else ''}{_tag(a['nachfassenAm'])}"
    return text


def _zeile(a: dict) -> str:
    """CB-123 · hoch · fällig 16.10. (überfällig) · Mats · Titel — fehlende Felder fallen weg."""
    teile = [a.get("id") or f"CB-{a.get('nummer', '?')}"]
    if a.get("prioText"):
        teile.append(a["prioText"])
    if a.get("erledigtAm"):
        teile.append(f"erledigt {_tag(a['erledigtAm'])}")
    elif a.get("faellig"):
        teile.append(f"fällig {_tag(a['faellig'])}" + (" (überfällig)" if a.get("ueberfaellig") else ""))
    if a.get("fuer"):
        teile.append(a["fuer"])
    if a.get("wartetAuf") and not a.get("erledigtAm"):
        teile.append(_wartet_text(a))
    teile.append(a.get("titel") or "(ohne Titel)")
    zeile = " · ".join(teile)
    if a.get("erledigtAm") and a.get("ergebnis"):
        zeile += f"\n    Ergebnis: {a['ergebnis']}"
    return zeile


def _nr(wert: str) -> str:
    w = wert.strip()
    if not re.match(r"^(?:cb-)?\d+$", w, re.IGNORECASE):
        _falsch(f"„{wert}“ ist keine Aufgaben-Nummer (erwartet CB-123 oder 123).")
    return urllib.parse.quote(w.upper())


HILFE = "Aufgaben:"  # Abschnitt der Hilfe bei Bedienfehlern; die Ware-Befehle setzen "Ware:"


def _falsch(text: str) -> None:
    """Bedienfehler: Meldung plus Hilfe des Abschnitts (bis zur nächsten Leerzeile) auf stderr, Exit 2."""
    print(text, file=sys.stderr)
    start = __doc__.index(HILFE)
    ende = __doc__.find("\n\n", start)
    print("\n" + __doc__[start:ende if ende != -1 else None].rstrip(), file=sys.stderr)
    raise SystemExit(2)


def _wert(args: list[str], name: str) -> str | None:
    """Wie _pop_option, aber eine Option ohne Wert ist ein Fehler statt still verschluckt."""
    if name in args:
        i = args.index(name)
        if i + 1 >= len(args) or args[i + 1].startswith("--"):
            _falsch(f"{name} braucht einen Wert.")
    return _pop_option(args, name)


def _schalter(args: list[str], name: str) -> bool:
    if name in args:
        args.remove(name)
        return True
    return False


def _zahl(wert: str | None, name: str, lo: int, hi: int) -> int | None:
    if wert is None:
        return None
    try:
        n = int(wert)
    except ValueError:
        n = None
    if n is None or not lo <= n <= hi:
        _falsch(f"{name} erwartet eine ganze Zahl von {lo} bis {hi}, nicht „{wert}“.")
    return n


def _datum(wert: str | None) -> str | None:
    if wert is None:
        return None
    try:
        datetime.strptime(wert, "%Y-%m-%d")
    except ValueError:
        _falsch(f"--faellig erwartet ein Datum als YYYY-MM-DD, nicht „{wert}“.")
    return wert


GRUND_MAX = 300  # wie im Tool (src/lib/aufgaben-api.ts, GRUND_MAX)


def _grund(wert: str | None) -> str | None:
    """Grund einer Friständerung wie im Tool normalisiert: Zeilenumbrüche zu Leerzeichen, außen getrimmt.
    Gezählt wird wie in JavaScript (UTF-16-Einheiten), damit lokal und im Tool dieselbe Grenze gilt."""
    if wert is None:
        return None
    g = re.sub(r"\s*[\r\n]+\s*", " ", wert).strip()
    if not g:
        _falsch("--grund ist leer.")
    if len(g.encode("utf-16-le")) // 2 > GRUND_MAX:
        _falsch(f"--grund darf höchstens {GRUND_MAX} Zeichen lang sein.")
    return g


GRUND_FEHLT = "Bitte kurz begründen, warum die Frist sich ändert."  # Text des Tools (400) ab 19.10.2026

# Ergebnis beim Erledigen (Tool-Issue #437): wie im Tool (src/lib/aufgaben-api.ts, ERGEBNIS_*). Das Tool ist maßgeblich;
# das Skript prüft vorher, damit ohne Ergebnis nichts gesendet wird und die Meldung gleich lautet.
ERGEBNIS_MIN, ERGEBNIS_MAX = 10, 2000
ERGEBNIS_FEHLT = f"Ergebnis fehlt: ein Satz, was herauskam und wo es liegt (mind. {ERGEBNIS_MIN} Zeichen)."
ERGEBNIS_PFLICHT_AB = datetime(2026, 10, 25, 23, 0, tzinfo=timezone.utc)  # Mo 26.10.2026 00:00 Berlin
ERGEBNIS_NACHFRAGEN = ("Die Person fragen, was herauskam und wo es liegt (Beleg-Link suchen und vorschlagen), "
                       "und nach ihrem Ja erneut mit --ergebnis \"<satz>\" aufrufen.")


def _jetzt() -> datetime:
    """Uhr für die Pflicht; die Prüfskripte setzen sie fest."""
    return datetime.now(timezone.utc)


def _ergebnis(wert: str | None) -> str | None:
    """Ergebnis wie im Tool normalisiert (Umbrüche zu Leerzeichen, außen getrimmt). Gezählt in Zeichen wie Postgres
    `char_length` und das Tool (`ergebnisLaenge`, Codepunkte); Python zählt genauso."""
    if wert is None:
        return None
    e = re.sub(r"\s*[\r\n]+\s*", " ", wert).strip()
    if len(e) < ERGEBNIS_MIN:
        _falsch(ERGEBNIS_FEHLT)
    if len(e) > ERGEBNIS_MAX:
        _falsch(f"--ergebnis darf höchstens {ERGEBNIS_MAX} Zeichen lang sein.")
    return e


def _ergebnis_pflicht(ergebnis: str | None) -> None:
    """Erledigen ohne Ergebnis ab dem Stichtag: lokal ablehnen, nichts senden (gleicher Text wie das Tool)."""
    if ergebnis is None and _jetzt() >= ERGEBNIS_PFLICHT_AB:
        _falsch(ERGEBNIS_FEHLT)


def _ergebnis_meldung(e: SystemExit) -> None:
    """400 des Tools ohne Ergebnis (älteres Skript, falsche Uhr): klar sagen, was zu tun ist."""
    if ERGEBNIS_FEHLT in str(e.code):
        raise SystemExit(f"Nicht erledigt: {ERGEBNIS_FEHLT}\n{ERGEBNIS_NACHFRAGEN}")

GROESSEN = ("klein", "mittel", "gross")  # wie im Tool (src/lib/aufgaben-view.ts, GROESSEN)
GROESSE_TEXT = {"klein": "klein", "mittel": "mittel", "gross": "groß"}


def _groesse(wert: str | None) -> str | None:
    """--groesse prüfen: klein, mittel oder gross (groß geht auch). Sonst Bedienfehler, nichts wird gesendet."""
    if wert is None:
        return None
    g = wert.strip().lower().replace("ß", "ss")
    if g not in GROESSEN:
        _falsch(f"--groesse erwartet klein, mittel oder gross, nicht „{wert}“.")
    return g


def _rest_leer(args: list[str]) -> None:
    if args:
        _falsch(f"Unbekannt: {' '.join(args)}")


def cmd_aufgaben(args: list[str]) -> None:
    fuer = _wert(args, "--fuer")
    status = _wert(args, "--status")
    suche = _wert(args, "--suche")
    limit = _zahl(_wert(args, "--limit"), "--limit", 1, 200)
    _rest_leer(args)
    if status and status not in ("offen", "wartet", "erledigt", "alle"):
        _falsch(f"--status erwartet offen, wartet, erledigt oder alle, nicht „{status}“.")
    q = {k: v for k, v in (("fuer", fuer), ("status", status), ("suche", suche), ("limit", limit)) if v is not None}
    res = call(AUFGABEN + ("?" + urllib.parse.urlencode(q) if q else ""), method="GET", plain_errors=True)
    liste = res.get("aufgaben") or []
    art = {"offen": "offenen ", "wartet": "wartenden ", "erledigt": "erledigten ", "alle": ""}[status or "offen"]
    wer = res.get("fuer") or fuer
    if not liste:
        text = f"Keine {art}Aufgaben"
        if fuer and fuer.lower() != "ich":
            text += " im Team" if (wer or "").lower() == "alle" else f" für {wer}"
        if suche:
            text += f" zu „{suche}“"
        print(text + ".")
        return
    kopf = {"offen": "Offene Aufgaben (liegen bei uns)", "wartet": "Aufgaben, die bei anderen liegen", "erledigt": "Erledigte Aufgaben", "alle": "Alle Aufgaben"}[status or "offen"]
    if (wer or "").lower() == "alle":
        kopf += " im Team"
    elif wer:
        kopf += f" für {wer}"
    print(f"{kopf} ({len(liste)}):")
    for a in liste:
        print(_zeile(a))
    if len(liste) >= (limit or 50):
        print("Möglicherweise mehr; mit --limit bis 200 erhöhen.")


def _ausfuehrlich(a: dict) -> None:
    print(f"{a.get('id') or 'CB-' + str(a.get('nummer', '?'))} · {a.get('titel') or '(ohne Titel)'}")
    if a.get("erledigtAm"):
        print(f"Status: erledigt am {_tag(a['erledigtAm'], jahr=True)}")
    else:
        status = _wartet_text(a) if a.get("wartetAuf") else "offen, liegt bei uns"
        print(f"Status: {status}" + (" (überfällig)" if a.get("ueberfaellig") else ""))
    for label, wert in (
        ("Prio", a.get("prioText")),
        ("Für", a.get("fuer")),
        ("Fällig", _tag(a.get("faellig"), jahr=True)),
        ("Größe", GROESSE_TEXT.get(a.get("groesse") or "")),
        ("Ergebnis", a.get("ergebnis")),
        ("Angelegt von", a.get("angelegtVon")),
        ("Aktualisiert", _tag(a.get("aktualisiert"), jahr=True)),
        ("Link", a.get("link")),
    ):
        if wert:
            print(f"{label}: {wert}")
    if (a.get("beschreibung") or "").strip():
        print("\nBeschreibung:\n" + a["beschreibung"].strip())


def cmd_aufgabe(args: list[str]) -> None:
    if len(args) != 1:
        _falsch("aufgabe braucht genau eine Nummer, z. B. CB-123.")
    res = call(f"{AUFGABEN}/{_nr(args[0])}", method="GET", plain_errors=True)
    _ausfuehrlich(res.get("aufgabe") or {})


def cmd_aufgabe_neu(args: list[str]) -> None:
    body = {
        "titel": _wert(args, "--titel"),
        "beschreibung": _wert(args, "--beschreibung"),
        "fuer": _wert(args, "--fuer"),
        "faellig": _datum(_wert(args, "--faellig")),
        "prio": _zahl(_wert(args, "--prio"), "--prio", 1, 4),
        "groesse": _groesse(_wert(args, "--groesse")),
    }
    _rest_leer(args)
    if not (body["titel"] or "").strip():
        _falsch("aufgabe-neu braucht --titel.")
    res = call(AUFGABEN, {k: v for k, v in body.items() if v is not None}, plain_errors=True)
    a = res.get("aufgabe") or {}
    print("Angelegt: " + _zeile(a))
    if a.get("link"):
        print(a["link"])


def cmd_aufgabe_aendern(args: list[str]) -> None:
    erledigt, offen = _schalter(args, "--erledigt"), _schalter(args, "--offen")
    faellig_weg, fuer_weg = _schalter(args, "--faellig-weg"), _schalter(args, "--fuer-weg")
    wartet_weg = _schalter(args, "--wartet-weg")
    wartet_auf = _wert(args, "--wartet-auf")
    notiz = _wert(args, "--notiz")
    faellig = _datum(_wert(args, "--faellig"))
    grund = _grund(_wert(args, "--grund"))
    prio = _zahl(_wert(args, "--prio"), "--prio", 1, 4)
    fuer = _wert(args, "--fuer")
    groesse = _groesse(_wert(args, "--groesse"))
    ergebnis = _ergebnis(_wert(args, "--ergebnis"))
    if len(args) != 1:
        _falsch("aufgabe-aendern braucht genau eine Nummer, z. B. CB-123." + (f" Unbekannt: {' '.join(args)}" if args else ""))
    nr = _nr(args[0])
    if erledigt and offen:
        _falsch("--erledigt und --offen schließen sich aus.")
    if ergebnis is not None and offen:
        _falsch("--ergebnis geht nicht zusammen mit --offen (wieder öffnen lässt das Ergebnis stehen).")
    if erledigt:
        _ergebnis_pflicht(ergebnis)
    if faellig and faellig_weg:
        _falsch("--faellig und --faellig-weg schließen sich aus.")
    if grund is not None and not (faellig or faellig_weg):
        _falsch("--grund geht nur zusammen mit --faellig oder --faellig-weg.")
    if fuer and fuer_weg:
        _falsch("--fuer und --fuer-weg schließen sich aus.")
    if wartet_auf is not None and wartet_weg:
        _falsch("--wartet-auf und --wartet-weg schließen sich aus.")
    if (wartet_auf is not None or wartet_weg) and (erledigt or offen):
        _falsch("--wartet-auf/--wartet-weg gehen nicht zusammen mit --erledigt/--offen (erledigen und wieder öffnen leeren es).")
    if wartet_auf is not None:
        wartet_auf = re.sub(r"\s+", " ", wartet_auf).strip()
        if not wartet_auf or len(wartet_auf) > 80:
            _falsch("--wartet-auf erwartet, wer gerade dran ist (1 bis 80 Zeichen), z. B. --wartet-auf Lüschow.")
    body = {}
    if erledigt or offen:
        body["erledigt"] = erledigt
    if notiz is not None:
        if not notiz.strip():
            _falsch("--notiz ist leer.")
        body["notiz"] = notiz
    if faellig or faellig_weg:
        body["faellig"] = faellig
    # Nur mitschicken, wenn gesetzt: das Tool vor dem 19.10.2026 lehnt unbekannte Felder mit 400 ab.
    if grund is not None:
        body["grund"] = grund
    if prio is not None:
        body["prio"] = prio
    if fuer or fuer_weg:
        body["fuer"] = fuer
    if groesse is not None:
        body["groesse"] = groesse
    # Nur mitschicken, wenn gesetzt: das Tool vor #437 lehnt unbekannte Felder mit 400 ab.
    if ergebnis is not None:
        body["ergebnis"] = ergebnis
    # Nur mitschicken, wenn gesetzt: das Tool vor dem 29.10.2026 lehnt unbekannte Felder mit 400 ab.
    if wartet_auf is not None or wartet_weg:
        body["wartet_auf"] = wartet_auf
    if not body:
        _falsch("Nichts zu ändern.")
    try:
        res = call(f"{AUFGABEN}/{nr}", body, method="PATCH", plain_errors=True)
    except SystemExit as e:
        if GRUND_FEHLT in str(e.code):
            raise SystemExit(f"Nicht geändert: {GRUND_FEHLT}\n{nr} hat schon eine Frist. "
                             f"Die Person nach einem Satz Grund fragen und erneut mit --grund \"<grund>\" aufrufen.")
        _ergebnis_meldung(e)
        raise
    a = res.get("aufgabe") or {}
    texte = {
        "erledigt": "erledigt" if a.get("erledigtAm") else "wieder offen",
        "notiz": "Notiz angehängt",
        "faellig": f"fällig {_tag(a.get('faellig'))}" if a.get("faellig") else "Fälligkeit entfernt",
        "prio": f"Prio {a.get('prioText') or a.get('prio')}",
        "fuer": f"für {a['fuer']}" if a.get("fuer") else "ohne Person",
        "groesse": f"Größe {GROESSE_TEXT.get(a.get('groesse') or '', 'ohne')}",
        "ergebnis": "Ergebnis gespeichert",
        "wartet": _wartet_text(a) if a.get("wartetAuf") else "liegt wieder bei uns",
    }
    geaendert = res.get("geaendert") or []
    print("Geändert: " + (", ".join(texte.get(g, g) for g in geaendert) or "nichts") + ".")
    print(_zeile(a))


def cmd_erledigt(args: list[str]) -> None:
    """Erledigte Arbeit für sich selbst eintragen (Punkte als Produktivitätsscore, 20.10.2026): POST mit
    erledigt: true, ohne Person und ohne Frist; das Tool trägt sie auf das Konto des Schlüssels ein (für andere 403)."""
    titel = _wert(args, "--titel")
    groesse = _groesse(_wert(args, "--groesse"))
    notiz = _wert(args, "--notiz")
    ergebnis = _ergebnis(_wert(args, "--ergebnis"))
    _rest_leer(args)
    if not (titel or "").strip():
        _falsch("erledigt braucht --titel.")
    if groesse is None:
        _falsch("erledigt braucht --groesse klein, mittel oder gross.")
    _ergebnis_pflicht(ergebnis)
    body = {"titel": titel.strip(), "groesse": groesse, "erledigt": True}
    if notiz is not None:
        if not notiz.strip():
            _falsch("--notiz ist leer.")
        body["beschreibung"] = notiz.strip()
    if ergebnis is not None:
        body["ergebnis"] = ergebnis
    try:
        res = call(AUFGABEN, body, plain_errors=True)
    except SystemExit as e:
        _ergebnis_meldung(e)
        raise
    a = res.get("aufgabe") or {}
    print(f"Eingetragen ({GROESSE_TEXT[groesse]}): " + _zeile(a))
    if a.get("link"):
        print(a["link"])


# ---------------------------------------------------------------- Ware: Lesezugang Supply Chain + Absatz (14.10.2026)
# Nur lesen. Nummern, SKUs und Amazon-Shipment-IDs kommen unverändert aus der Antwort des Tools.

LESEN = "/api/brain-read"
TIMEOUT_LESEN = 30.0  # Bestand und Absatz laden seitenweise; 8 s reichen dafür nicht sicher
WENIGE = 3  # bis zu so vielen Treffern zeigt eine Liste Einzelheiten und Link


def _n(x) -> str:
    """1234 → 1.234; None → –."""
    if x is None:
        return "–"
    if isinstance(x, float) and not x.is_integer():
        return _dez(x)
    return f"{int(x):,}".replace(",", ".")


def _dez(x: float, stellen: int = 2) -> str:
    """88987.06 → 88.987,06"""
    return f"{x:,.{stellen}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _eur(x) -> str:
    return "–" if x is None else _dez(float(x)) + " €"


def _heute_jahr() -> int:
    return (datetime.now(BERLIN) if BERLIN else datetime.now()).year


def _datum_text(wert: str | None, voll: bool = False) -> str | None:
    """`2026-10-28` → `28.10.` (dieses Jahr) bzw. `23.02.2027`; mit voll immer mit Jahr."""
    t = _tag(wert, jahr=True)
    if not t or not re.match(r"^\d{2}\.\d{2}\.\d{4}$", t):
        return t
    return t if voll or int(t[-4:]) != _heute_jahr() else t[:6]


def _zeitpunkt(wert: str | None) -> str | None:
    """ISO-Zeitpunkt → `14.10.2026 07:30` (Europe/Berlin); reiner Tag → `14.10.2026`."""
    if not wert:
        return None
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})?$", wert.strip())
    if not m:
        return _datum_text(wert, voll=True)
    tz = m.group(7) or "Z"
    off = 0 if tz == "Z" else (1 if tz[0] == "+" else -1) * (int(tz[1:3]) * 60 + int(tz[-2:]))
    try:
        t = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), int(m.group(6) or 0), tzinfo=timezone(timedelta(minutes=off)))
    except ValueError:
        return wert
    if BERLIN:
        t = t.astimezone(BERLIN)
    return t.strftime("%d.%m.%Y %H:%M")


STAND_TEXT = {
    # Satz des Tools zum Stand des Amazon-Bestands (Bot-Tür bestand, Auftrag 495), wörtlich: „Amazon-Bestand heute 06:10
    # (Amazon direkt)“ bzw. „Amazon-Bestand vom 17.11. (Openbridge), 2 Tage alt“. Steht er da, entfällt amazonBestandTag.
    "amazonBestandStand": ("Bestand:", str),
    "amazonBestandTag": ("Amazon-Bestand vom", _datum_text),
    "amazonBisTag": ("Amazon-Verkäufe bis", _datum_text),
    "amazonSync": ("Amazon-Abgleich", _zeitpunkt),
    "shopsBisTag": ("Shops bis", _datum_text),
    "letzterLauf": ("letzter Planungslauf", _zeitpunkt),
    "lager": ("Lager", str),
    "neuSeit": ("neu seit", _datum_text),
    # bestand, bestellplanung: Satz des Tools; Beschriftung wie bis 0.20.0. Neben dem Satz zum Bestand „Hinweis:“ (_stand).
    "hinweis": ("hinweis", str),
}


def _text(v) -> str | None:
    """Neue Felder des Tools nur als nicht leere Zeichenkette auswerten; jeder andere Typ gilt als fehlend (nie Abbruch)."""
    return v.strip() if isinstance(v, str) and v.strip() else None


def _ohne_klammern(s: str) -> str:
    """„Amazon-Bestand vom 16.11. (Openbridge), 3 Tage alt“ › „Amazon-Bestand vom 16.11., 3 Tage alt“ (zum Vergleich)."""
    return re.sub(r"\s+", " ", re.sub(r"\s*\([^)]*\)", "", s)).strip()


def _hinweis_ohne_stand(hinweis: str, satz: str) -> str:
    """Hinweis des Tools ohne die Standangabe, die schon in der Stand-Zeile steht: Beginnt er mit demselben Stand (vor dem
    ersten Doppelpunkt, Quelle in Klammern zählt nicht), nur der Rest dahinter; sonst ganz."""
    kopf, doppelpunkt, rest = hinweis.partition(":")
    if doppelpunkt and rest.strip() and _ohne_klammern(kopf) == _ohne_klammern(satz):
        return rest.strip()
    return hinweis


def _stand(res: dict) -> None:
    """Immer ausgeben: wann abgerufen und wie aktuell die Quellen sind. Unbekannte Schlüssel erscheinen nicht."""
    st = res.get("stand") or {}
    bs = res.get("bestandStand") if isinstance(res.get("bestandStand"), dict) else {}
    # Eine Aussage zum Stand des Amazon-Bestands: Satz des Tools (stand.amazonBestandStand, sonst bestandStand.satz) statt
    # des Stichtags. Ohne beide Felder (älteres Tool, andere Tür) bleibt die Zeile wie bis 0.20.0; null, leer oder ein
    # anderer Typ zählt als fehlend.
    satz = _text(st.get("amazonBestandStand")) or _text(bs.get("satz"))
    paare = [(k, v) for k, v in st.items() if k != "amazonBestandStand" or satz]
    if satz:
        # Der Satz steht, wo das Tool ihn hinlegt; fehlt er in stand, an der Stelle des Stichtags (sonst am Ende).
        if "amazonBestandStand" not in st:
            stelle = next((i for i, (k, _) in enumerate(paare) if k == "amazonBestandTag"), len(paare))
            paare.insert(stelle, ("amazonBestandStand", satz))
        paare = [(k, satz if k == "amazonBestandStand" else v) for k, v in paare if k != "amazonBestandTag"]
    teile = [f"abgerufen {_zeitpunkt(st.get('abgerufen')) or '?'}"]
    if st.get("daten"):
        teile.append(f"Daten {st['daten']}")
    for k, v in paare:
        if k in ("abgerufen", "daten") or k not in STAND_TEXT:
            continue
        if satz and k == "hinweis" and _text(v):
            # Nur neben dem Satz des Tools: Stand nicht zweimal, Beschriftung „Hinweis:“ (ohne Satz bleibt „hinweis“).
            teile.append(f"Hinweis: {_hinweis_ohne_stand(_text(v), satz)}")
            continue
        label, fmt = STAND_TEXT[k]
        teile.append(f"{label} {fmt(v) if v else 'unbekannt'}")
    print("Stand: " + ", ".join(teile))


def _kopf(titel: str, res: dict, liste: list) -> None:
    anzahl = res.get("anzahl", len(liste))
    print(f"{titel} ({anzahl}" + (f", gezeigt {len(liste)}" if res.get("gekuerzt") else "") + "):")


def _gekuerzt(res: dict, liste: list) -> None:
    if res.get("gekuerzt"):
        print(f"Gekürzt: {len(liste)} von {res.get('anzahl')} gezeigt; mit --suche eingrenzen oder --limit bis 200 erhöhen.")


def _ware_get(pfad: str, q: dict | None = None) -> dict:
    q = {k: v for k, v in (q or {}).items() if v is not None}
    return call(LESEN + pfad + ("?" + urllib.parse.urlencode(q) if q else ""), method="GET", timeout=TIMEOUT_LESEN, plain_errors=True)


def _wahl(wert: str | None, name: str, erlaubt: tuple) -> str | None:
    """Fester Wertebereich, Groß/klein egal; Rückgabe in der Schreibweise der Liste."""
    if wert is None:
        return None
    for e in erlaubt:
        if e.lower() == wert.strip().lower():
            return e
    _falsch(f"{name} erwartet {', '.join(erlaubt[:-1])} oder {erlaubt[-1]}, nicht „{wert}“.")


def _tag_param(wert: str | None, name: str) -> str | None:
    if wert is None:
        return None
    try:
        datetime.strptime(wert, "%Y-%m-%d")
    except ValueError:
        _falsch(f"{name} erwartet ein Datum als YYYY-MM-DD, nicht „{wert}“.")
    return wert


def _ref(args: list[str], was: str, beispiel: str) -> str:
    if len(args) != 1:
        _falsch(f"{was} braucht genau eine Nummer, z. B. {beispiel}." + (f" Unbekannt: {' '.join(args[1:])}" if len(args) > 1 else ""))
    nr = args[0].strip()
    if not re.match(r"^[A-Za-z0-9._-]+$", nr):
        _falsch(f"„{args[0]}“ ist keine gültige Nummer (erlaubt Buchstaben, Ziffern, Punkt, Binde- und Unterstrich).")
    return urllib.parse.quote(nr)


def _gruppen(liste: list, zeile) -> None:
    """Eine Zeile je Objekt, mit Zwischenkopf, wenn die Gruppe des Tools wechselt."""
    gruppe = object()
    for x in liste:
        if x.get("gruppe") != gruppe:
            gruppe = x.get("gruppe")
            if gruppe:
                print(f"{gruppe}:")
        print("  " + zeile(x))


def _felder(paare) -> None:
    for label, wert in paare:
        if wert not in (None, "", []):
            print(f"{label}: {wert}")


# ---- Bestellungen

def _po_zeile(b: dict) -> str:
    teile = [b.get("po") or "?", b.get("status") or "?"]
    produkt = b.get("produkt") or ""
    if b.get("weitereProdukte"):
        produkt += f" (+{b['weitereProdukte']} weitere)"
    teile.append(produkt)
    weg = " › ".join(x for x in (b.get("lieferant"), b.get("veredler"), b.get("ziel")) if x)
    if weg:
        teile.append(weg)
    m = b.get("menge") or {}
    if b.get("eingegangenAm") and not m.get("offen"):
        teile.append(f"eingegangen {_datum_text(b['eingegangenAm'])}")
    else:
        eta = b.get("etaBestaetigt") or b.get("etaZugesagt")
        teile.append(f"ETA {_datum_text(eta)}" + (" (bestätigt)" if b.get("etaBestaetigt") else " (zugesagt)") if eta else "ohne ETA")
        if b.get("eingegangenAm"):  # Teillieferung: Rest offen
            teile.append(f"eingegangen am {_datum_text(b['eingegangenAm'])}")
    teile.append(f"offen {_n(m.get('offen'))} von {_n(m.get('gesamt'))} St.")
    if b.get("naechsterSchritt"):
        teile.append(f"nächster Schritt: {b['naechsterSchritt']}")
    return " · ".join(teile)


def _po_einzeln(b: dict) -> None:
    m = b.get("menge") or {}
    _felder((
        ("Produkte", ", ".join(b.get("skus") or [])),
        ("Lieferant", b.get("lieferant")),
        ("Veredler", b.get("veredler")),
        ("Ziel", (b.get("ziel") or "?") + (f" ({b['marktplatz']})" if b.get("marktplatz") else "")),
        ("Gruppe", b.get("gruppe")),
        ("Bestellt am", _datum_text(b.get("bestelltAm"), voll=True)),
        ("ETA zugesagt", _datum_text(b.get("etaZugesagt"), voll=True)),
        ("ETA bestätigt", _datum_text(b.get("etaBestaetigt"), voll=True)),
        ("Eingegangen am", _datum_text(b.get("eingegangenAm"), voll=True)),
        ("Menge", f"{_n(m.get('gesamt'))} gesamt, {_n(m.get('eingegangen'))} eingegangen, {_n(m.get('offen'))} offen"),
        ("Nächster Schritt", b.get("naechsterSchritt")),
        ("AB-Nummer", b.get("abNummer")),
        ("Teil von", b.get("teilVon")),
        ("Link", b.get("link")),
    ))


def cmd_bestellungen(args: list[str]) -> None:
    status = _wahl(_wert(args, "--status"), "--status", ("offen", "alle"))
    suche = _wert(args, "--suche")
    limit = _zahl(_wert(args, "--limit"), "--limit", 1, 200)
    _rest_leer(args)
    res = _ware_get("/bestellungen", {"status": status, "suche": suche, "limit": limit})
    liste = res.get("bestellungen") or []
    art = "Offene Bestellungen" if (status or "offen") == "offen" else "Bestellungen"
    if not liste:
        print(f"Keine {'offenen ' if status != 'alle' else ''}Bestellungen" + (f" zu „{suche}“" if suche else "") + ".")
    else:
        _kopf(art + (f" zu „{suche}“" if suche else ""), res, liste)
        _gruppen(liste, _po_zeile)
        if len(liste) <= WENIGE:
            for b in liste:
                print(f"  Link {b.get('po')}: {b.get('link')}")
        _gekuerzt(res, liste)
    _stand(res)


def cmd_bestellung(args: list[str]) -> None:
    res = _ware_get("/bestellungen/" + _ref(args, "bestellung", "PO-049"))
    b = res.get("bestellung") or {}
    print(f"{b.get('po')} · {b.get('status')} · {b.get('produkt')}")
    _po_einzeln(b)
    if b.get("positionen"):
        print("Positionen:")
        for p in b["positionen"]:
            kartons = f" · {_n(p['kartons'])} Kartons" if p.get("kartons") is not None else ""
            print(f"  {p.get('sku')} · {p.get('produkt')} · bestellt {_n(p.get('bestellt'))} · eingegangen {_n(p.get('eingegangen'))} · offen {_n(p.get('offen'))}{kartons}")
    if b.get("meilensteine"):
        print("Meilensteine:")
        for x in b["meilensteine"]:
            print(f"  [{'x' if x.get('erledigt') else ' '}] {x.get('schritt')}: {x.get('text')}")
    if b.get("stationen"):
        print("Stationen: " + " › ".join(f"{s.get('name')}" + (f" ({s['rolle']})" if s.get("rolle") else "") for s in b["stationen"]))
    if b.get("etaAenderungen"):
        print("ETA-Änderungen:")
        for c in b["etaAenderungen"]:
            print(f"  {_zeitpunkt(c.get('am'))}: {_datum_text(c.get('alt'), voll=True) or '–'} › {_datum_text(c.get('neu'), voll=True) or '–'}" + (f" ({c['von']})" if c.get("von") else ""))
    else:
        print("ETA-Änderungen: keine")
    _stand(res)


ETA_GRUND_FEHLT = "Bitte kurz begründen, warum der Termin sich ändert."  # Text des Tools (eta-schluessel.ts)
QUELLE_MAX = 500  # wie im Tool (src/lib/eta-schluessel.ts, QUELLE_MAX)


def _heute_berlin() -> str:
    t = _jetzt()
    return (t.astimezone(BERLIN) if BERLIN else t.astimezone()).strftime("%Y-%m-%d")


def cmd_bestellung_eta(args: list[str]) -> None:
    """Bestätigten Termin einer offenen PO verschieben (POST /bestellungen/<nr>/eta). Standard: Vorschau (vorschau: true,
    nichts geschrieben); --ausfuehren schreibt, nur nach Ja der Person."""
    ausfuehren = _schalter(args, "--ausfuehren")
    eta = _wert(args, "--eta")
    grund_roh = _wert(args, "--grund")
    quelle = _wert(args, "--quelle")
    nr = _ref(args, "bestellung-eta", "PO-020")
    if eta is None:
        _falsch("bestellung-eta braucht --eta YYYY-MM-DD.")
    _tag_param(eta, "--eta")
    if grund_roh is None or not grund_roh.strip():
        _falsch(f"{ETA_GRUND_FEHLT} (--grund \"<satz>\", wörtlich von der Person oder aus der Quelle mit ihrem Ja)")
    grund = _grund(grund_roh)
    if eta < _heute_berlin():
        _falsch(f"Der neue Termin {_datum_text(eta, voll=True)} liegt in der Vergangenheit.")
    body = {"eta": eta, "grund": grund}
    if quelle is not None:
        q = quelle.strip()
        if not q:
            _falsch("--quelle ist leer.")
        if "\n" in q or "\r" in q:
            _falsch("--quelle ist eine Zeile (Link oder kurzer Verweis).")
        if len(q) > QUELLE_MAX:
            _falsch(f"--quelle darf höchstens {QUELLE_MAX} Zeichen lang sein.")
        body["quelle"] = q
    if not ausfuehren:
        body["vorschau"] = True
    try:
        res = call(f"{LESEN}/bestellungen/{nr}/eta", body, method="POST", timeout=TIMEOUT_LESEN, plain_errors=True)
    except SystemExit as e:
        text = str(e.code)
        if text == "Tool antwortet 404.":  # Route fehlt (älteres Tool), keine Meldung des Tools
            raise SystemExit("ETA ändern gibt es im Tool noch nicht. Bitte im Tool eintragen (Bestellung › Was ist passiert? › Termin verschoben).")
        if "Unbekannt: vorschau" in text:  # Tool ohne Vorschau (vor den Agenten-Türen)
            raise SystemExit("Das Tool kennt die Vorschau für den Termin noch nicht. Mit --ausfuehren direkt eintragen, nur nach Ja der Person.")
        if ETA_GRUND_FEHLT in text:
            raise SystemExit(f"Nicht geändert: {ETA_GRUND_FEHLT}\nDie Person nach einem Satz Grund fragen und erneut mit --grund \"<satz>\" aufrufen.")
        raise SystemExit(f"Nicht geändert: {text}")
    a = res.get("aenderung") or {}
    alt, neu = _datum_text(a.get("alt"), voll=True), _datum_text(a.get("neu"), voll=True)
    if a.get("vorschau") and a.get("geaendert"):
        print(f"Vorschau, nichts geschrieben: {a.get('po')} {alt} › {neu} (bestätigter Termin).")
        print(f"Grund: {a.get('grund')}")
        if a.get("quelle"):
            print(f"Quelle: {a['quelle']}")
        print("Zum Eintragen denselben Befehl mit --ausfuehren aufrufen, nur nach Ja der Person.")
    elif a.get("geaendert"):
        print(f"Termin verschoben: {a.get('po')} {alt} › {neu} (bestätigter Termin, über cbtool).")
        print(f"Grund: {a.get('grund')}")
        if a.get("quelle"):
            print(f"Quelle: {a['quelle']}")
    else:
        print(f"Unverändert: {a.get('po')} steht schon auf {neu}. Nichts geschrieben.")
    if a.get("auchFuer"):
        print("Gleiche Sendung, Termin gilt auch für: " + ", ".join(a["auchFuer"]) + " (Verlaufseintrag nur an " + str(a.get("po")) + ")")
    if a.get("link"):
        print(f"Link: {a['link']}")


MEILENSTEIN_HILFE = """bestellung-meilenstein: Meilenstein oder Wareneingang einer Bestellung melden (Tool-Tür A, 29.10.2026).

  cbtool.py bestellung-meilenstein <PO> --schritt <schritt> --datum YYYY-MM-DD --beleg "<satz>"
                                   (--menge <n> | --position SKU=<n> [--position SKU=<n> ...])
                                   [--standort <code>] [--ueberlieferung --notiz "<satz>"] [--schluessel <id>] [--ausfuehren]

  --schritt     fertig (Produktion fertig), konfektionierer-eingang, konfektionierer-versand (nur mit
                Konfektionierer), eingang (Im Lager angekommen, bucht Bestand wie im Tool)
  --datum       wann es passiert ist, nicht in der Zukunft, nicht vor dem Bestelldatum
  --menge       Stück. Station: höchstens die Bestellmenge. Eingang: höchstens offen, bei einer Position
  --position    Eingang mit mehreren Positionen, je SKU einmal, z. B. --position 2-M-TK-120=1806
  --standort    nur Eingang: Lager-Code, wenn das Ziel der Bestellung nicht passt (Direkt-FBA: entfällt)
  --beleg       Pflicht, 10 bis 500 Zeichen: woher die Information kommt, mit Link (Mail, Lieferschein, Tracking)
  --ueberlieferung  nur Eingang, nur Personen: Menge darf über offen liegen, auch an einer angelieferten Bestellung.
                Bots lehnt das Tool ab.
  --notiz       Pflicht mit --ueberlieferung, 10 bis 500 Zeichen: warum kam mehr als bestellt
  --schluessel  eigener Idempotenz-Schlüssel; ohne wird er aus dem Inhalt gebildet. Derselbe Befehl zweimal bucht
                nie doppelt.
  --ausfuehren  eintragen. Ohne nur Vorschau: das Tool rechnet die Buchung durch und schreibt nichts.

Nachträge an angelieferten Bestellungen und Stornos gehen nur im Tool."""
MEILENSTEIN_SCHRITTE = ("fertig", "konfektionierer-eingang", "konfektionierer-versand", "eingang")
BELEG_MIN, BELEG_MAX = 10, 500  # wie im Tool (src/lib/schritt-schluessel.ts)
NOTIZ_MIN, NOTIZ_MAX = 10, 500  # wie im Tool (src/lib/schritt-schluessel.ts)
JA_NEIN = {True: "ja", False: "nein"}


def _beleg(wert: str | None) -> str:
    """Beleg wie im Tool: Umbrüche zu Leerzeichen, außen getrimmt, 10 bis 500 Zeichen (Codepunkte wie char_length)."""
    b = re.sub(r"\s*[\r\n]+\s*", " ", wert or "").strip()
    if len(b) < BELEG_MIN:
        _falsch(f"--beleg fehlt oder ist zu kurz: ein Satz, woher die Information kommt, mit Link ({BELEG_MIN} bis {BELEG_MAX} Zeichen).")
    if len(b) > BELEG_MAX:
        _falsch(f"--beleg darf höchstens {BELEG_MAX} Zeichen lang sein.")
    return b


def _idempotenz(teile: dict) -> str:
    """Schlüssel aus dem Inhalt: derselbe Befehl ergibt denselben Schlüssel, eine Wiederholung bucht nicht doppelt."""
    import hashlib
    roh = json.dumps(teile, sort_keys=True, ensure_ascii=False)
    return "cbtool-" + hashlib.sha256(roh.encode("utf-8")).hexdigest()[:40]


def cmd_bestellung_meilenstein(args: list[str]) -> None:
    """Meilenstein oder Wareneingang melden (POST /bestellungen/<nr>/schritt). Standard: Vorschau; --ausfuehren schreibt."""
    if "--help" in args or "-h" in args:
        print(MEILENSTEIN_HILFE)
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    ueberlieferung = _schalter(args, "--ueberlieferung")
    notiz_roh = _wert(args, "--notiz")
    schritt = _wert(args, "--schritt")
    datum = _wert(args, "--datum")
    menge_roh = _wert(args, "--menge")
    standort = _wert(args, "--standort")
    beleg_roh = _wert(args, "--beleg")
    schluessel = _wert(args, "--schluessel")
    positionen = []
    while "--position" in args:
        p = _wert(args, "--position")
        m = re.match(r"^\s*([A-Za-z0-9._-]+)\s*=\s*(\d+)\s*$", p or "")
        if not m or int(m.group(2)) <= 0:
            _falsch(f"--position erwartet SKU=Menge, z. B. 2-M-TK-120=1806, nicht „{p}“.")
        positionen.append({"sku": m.group(1), "menge": int(m.group(2))})
    nr = _ref(args, "bestellung-meilenstein", "PO-032")
    if schritt is None or schritt.strip().lower() not in MEILENSTEIN_SCHRITTE:
        _falsch("--schritt erwartet fertig, konfektionierer-eingang, konfektionierer-versand oder eingang.")
    schritt = schritt.strip().lower()
    if datum is None:
        _falsch("bestellung-meilenstein braucht --datum YYYY-MM-DD.")
    _tag_param(datum, "--datum")
    if datum > _heute_berlin():
        _falsch(f"Das Datum {_datum_text(datum, voll=True)} liegt in der Zukunft. Gemeldet wird, was passiert ist.")
    beleg = _beleg(beleg_roh)
    menge = None
    if menge_roh is not None:
        if not re.match(r"^\d+$", menge_roh.strip()) or int(menge_roh) <= 0:
            _falsch(f"--menge erwartet eine ganze Zahl größer als 0, nicht „{menge_roh}“.")
        menge = int(menge_roh)
    if schritt == "eingang":
        if menge is not None and positionen:
            _falsch("Entweder --menge (eine Position) oder --position, nicht beides.")
        if menge is None and not positionen:
            _falsch("Eingang braucht --menge (eine Position) oder --position SKU=<n>.")
        skus = [p["sku"].lower() for p in positionen]
        if len(set(skus)) != len(skus):
            _falsch("Jede SKU darf nur einmal in --position stehen.")
    else:
        if positionen or standort is not None:
            _falsch("--position und --standort gibt es nur bei --schritt eingang.")
        if menge is None:
            _falsch("Diese Station braucht --menge (Stück, wie im Tool).")
    notiz = re.sub(r"\s*[\r\n]+\s*", " ", notiz_roh or "").strip()
    if ueberlieferung:
        if schritt != "eingang":
            _falsch("--ueberlieferung und --notiz gibt es nur bei --schritt eingang.")
        if len(notiz) < NOTIZ_MIN:
            _falsch(f"--notiz fehlt oder ist zu kurz: warum kam mehr als bestellt ({NOTIZ_MIN} bis {NOTIZ_MAX} Zeichen)?")
        if len(notiz) > NOTIZ_MAX:
            _falsch(f"--notiz darf höchstens {NOTIZ_MAX} Zeichen lang sein.")
    elif notiz_roh is not None:
        _falsch("--notiz gibt es nur zusammen mit --ueberlieferung.")
    if schluessel is not None and not re.match(r"^[A-Za-z0-9._:-]{8,100}$", schluessel):
        _falsch("--schluessel: 8 bis 100 Zeichen aus Buchstaben, Ziffern, Punkt, Unterstrich, Doppelpunkt, Bindestrich.")
    body = {"schritt": schritt, "datum": datum, "beleg": beleg}
    if menge is not None:
        body["menge"] = menge
    if positionen:
        body["positionen"] = positionen
    if standort is not None:
        body["standort"] = standort.strip()
    # Beide nur, wenn gesetzt: So bleiben Body und Schlüssel einer normalen Meldung wie bisher, und die Überlieferung geht
    # über **body in den Hash des Schlüssels ein.
    if ueberlieferung:
        body["ueberlieferung"] = True
        body["notiz"] = notiz
    def senden(b: dict) -> dict:
        try:
            return call(f"{LESEN}/bestellungen/{nr}/schritt", b, method="POST", timeout=TIMEOUT_LESEN, plain_errors=True)
        except SystemExit as e:
            text = str(e.code)
            if text == "Tool antwortet 404.":  # Route fehlt (älteres Tool)
                raise SystemExit("Meilensteine über den Schlüssel gibt es im Tool noch nicht. Bitte im Tool eintragen (Bestellung › Was ist passiert?).")
            raise SystemExit(f"Nicht eingetragen: {text}")

    if schluessel:
        res = senden({**body, "idempotenz_schluessel": schluessel, "vorschau": not ausfuehren})
    else:
        # Erst die Vorschau: sie löst die Nummer auf („PO-032“ › volle Nummer). Der Schlüssel kommt aus dem Inhalt mit der
        # vollen Nummer, damit „PO-032“ und die volle Nummer dieselbe Meldung sind (Review 29.10.).
        res = senden({**body, "vorschau": True})
        if ausfuehren:
            po_voll = (res.get("aenderung") or {}).get("po") or urllib.parse.unquote(nr)
            key = _idempotenz({"tuer": "bestellung_schritt", "po": po_voll, **body})
            res = senden({**body, "idempotenz_schluessel": key, "vorschau": False})
    a = res.get("aenderung") or {}
    kopf = f"{a.get('po')} · {a.get('schrittText')} am {_datum_text(a.get('datum'), voll=True)}"
    if a.get("wiederholt"):
        print(f"Schon eingetragen (gleiche Meldung, {_datum_text((a.get('gebuchtAm') or '')[:10], voll=True)}): {kopf}. Nichts neu geschrieben.")
    elif a.get("vorschau"):
        print(f"Vorschau, nichts geschrieben: {kopf}")
    else:
        print(f"Eingetragen: {kopf}")
    if a.get("statusVorher") != a.get("statusNachher"):
        print(f"Status: {a.get('statusVorher')} › {a.get('statusNachher')}")
    for st in a.get("stationenNeu") or []:
        zusatz = " (abgeleitet)" if st.get("abgeleitet") else ""
        menge_txt = f", {st['menge']:,} Stück".replace(",", ".") if st.get("menge") is not None else ""
        print(f"  + {st.get('schrittText')} {_datum_text(st.get('datum'), voll=True)}{menge_txt}{zusatz}")
    e = a.get("eingang")
    if e:
        ort = "Amazon FBA (direkt)" if e.get("direktFba") else (e.get("standort") or "?")
        print(f"Wareneingang: {ort}, bestandswirksam {JA_NEIN[bool(e.get('bestandswirksam'))]}")
        for p in e.get("positionen") or []:
            print(f"  {p.get('sku')}: +{p.get('menge')} (eingegangen {p.get('eingegangenVorher')} › {p.get('eingegangenNachher')} von {p.get('bestellt')})")
    print(f"Beleg: {a.get('beleg')}")
    if a.get("vorschau") and not a.get("wiederholt"):
        print("Zum Eintragen denselben Befehl mit --ausfuehren aufrufen, nur nach Ja der Person.")
    if a.get("link"):
        print(f"Link: {a['link']}")


EINSENDUNG_HILFE = """einsendung-status: Einsendung als abgeholt oder eingebucht melden (Tool-Tür E, 30.10.2026).

  cbtool.py einsendung-status <IN-Nummer oder Amazon-ID> --schritt abgeholt|eingebucht --datum YYYY-MM-DD
                              --beleg "<satz>" --grund "<satz>" [--schluessel <id>] [--ausfuehren]

  --schritt     abgeholt (Abgang aus dem Lager in den Transit) oder eingebucht (bei Amazon angekommen). Nur vorwärts,
                ein Schritt nach dem anderen: erst abgeholt, dann eingebucht.
  --datum       wann es passiert ist, nicht in der Zukunft; eingebucht nicht vor dem Abholtag
  --beleg       Pflicht, 10 bis 500 Zeichen: woher die Information kommt, z. B.
                "Seller Central 30.10., FBA15MQCMGNC Receiving 3.521/3.920" oder ein Mail-Link
  --grund       Pflicht, ein Satz (10 bis 300 Zeichen): warum die Einsendung jetzt so steht
  --schluessel  eigener Idempotenz-Schlüssel; ohne wird er aus dem Inhalt gebildet. Derselbe Befehl zweimal bucht
                nie doppelt.
  --ausfuehren  eintragen. Ohne nur Vorschau: das Tool rechnet die Buchung durch und schreibt nichts.

Gebucht wird immer die volle Menge der Positionen, wie im Tool. Was Amazon schon gezählt hat, gehört in den Beleg.
Rückwärts, Abschließen, Mengen und Stornos gehen nur im Tool."""
EINSENDUNG_SCHRITTE = ("abgeholt", "eingebucht")
GRUND_MIN, GRUND_MAX = 10, 300  # wie im Tool (src/lib/einsendung-schluessel.ts)


def cmd_einsendung_status(args: list[str]) -> None:
    """Einsendung abgeholt/eingebucht melden (POST /einsendungen/<nr>/status). Standard: Vorschau; --ausfuehren schreibt."""
    if "--help" in args or "-h" in args:
        print(EINSENDUNG_HILFE)
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    schritt = _wert(args, "--schritt")
    datum = _wert(args, "--datum")
    beleg_roh = _wert(args, "--beleg")
    grund_roh = _wert(args, "--grund")
    schluessel = _wert(args, "--schluessel")
    if "--menge" in args:
        _falsch("--menge gibt es hier nicht: Abholen und Einbuchen buchen immer die volle Menge, wie im Tool. Was Amazon schon gezählt hat, gehört in --beleg.")
    nr = _ref(args, "einsendung-status", "IN-2026-0046")
    if schritt is None or schritt.strip().lower() not in EINSENDUNG_SCHRITTE:
        _falsch("--schritt erwartet abgeholt oder eingebucht.")
    schritt = schritt.strip().lower()
    if datum is None:
        _falsch("einsendung-status braucht --datum YYYY-MM-DD.")
    _tag_param(datum, "--datum")
    if datum > _heute_berlin():
        _falsch(f"Das Datum {_datum_text(datum, voll=True)} liegt in der Zukunft. Gemeldet wird, was passiert ist.")
    beleg = _beleg(beleg_roh)
    grund = re.sub(r"\s*[\r\n]+\s*", " ", grund_roh or "").strip()
    if len(grund) < GRUND_MIN:
        _falsch(f"--grund fehlt oder ist zu kurz: ein Satz, warum die Einsendung jetzt so steht ({GRUND_MIN} bis {GRUND_MAX} Zeichen).")
    if len(grund) > GRUND_MAX:
        _falsch(f"--grund darf höchstens {GRUND_MAX} Zeichen lang sein.")
    if schluessel is not None and not re.match(r"^[A-Za-z0-9._:-]{8,100}$", schluessel):
        _falsch("--schluessel: 8 bis 100 Zeichen aus Buchstaben, Ziffern, Punkt, Unterstrich, Doppelpunkt, Bindestrich.")
    body = {"schritt": schritt, "datum": datum, "beleg": beleg, "grund": grund}

    def senden(b: dict) -> dict:
        try:
            return call(f"{LESEN}/einsendungen/{nr}/status", b, method="POST", timeout=TIMEOUT_LESEN, plain_errors=True)
        except SystemExit as e:
            text = str(e.code)
            if text == "Tool antwortet 404.":  # Route fehlt (älteres Tool)
                raise SystemExit("Einsendungs-Status über den Schlüssel gibt es im Tool noch nicht. Bitte im Tool eintragen (Einsendung › Status).")
            raise SystemExit(f"Nicht eingetragen: {text}")

    if schluessel:
        res = senden({**body, "idempotenz_schluessel": schluessel, "vorschau": not ausfuehren})
    else:
        # Erst die Vorschau: sie löst die Nummer auf (Amazon-ID › IN-Nummer). Der Schlüssel kommt aus dem Inhalt mit der
        # IN-Nummer, damit beide Schreibweisen dieselbe Meldung sind.
        res = senden({**body, "vorschau": True})
        if ausfuehren:
            voll = (res.get("aenderung") or {}).get("einsendung") or urllib.parse.unquote(nr)
            key = _idempotenz({"tuer": "einsendung_status", "einsendung": voll, **body})
            res = senden({**body, "idempotenz_schluessel": key, "vorschau": False})
    a = res.get("aenderung") or {}
    amazon = f" ({a['amazonShipmentId']})" if a.get("amazonShipmentId") else ""
    kopf = f"{a.get('einsendung')}{amazon} · {a.get('schrittText')} am {_datum_text(a.get('datum'), voll=True)}"
    if a.get("wiederholt"):
        print(f"Schon eingetragen (gleiche Meldung, {_datum_text((a.get('gebuchtAm') or '')[:10], voll=True)}): {kopf}. Nichts neu geschrieben.")
    elif a.get("vorschau"):
        print(f"Vorschau, nichts geschrieben: {kopf}")
    else:
        print(f"Eingetragen: {kopf}")
    if a.get("statusVorher") != a.get("statusNachher"):
        print(f"Status: {a.get('statusVorherText') or a.get('statusVorher')} › {a.get('statusNachherText') or a.get('statusNachher')}")
    for b in a.get("bewegungenNeu") or []:
        menge = b.get("menge") or 0
        zeichen = "+" if menge > 0 else "−"
        print(f"  {b.get('text')}: {b.get('sku')} {zeichen}{_n(abs(menge))} St. {b.get('standort')} am {_datum_text(b.get('datum'), voll=True)}"
              f", bestandswirksam {JA_NEIN[bool(b.get('bestandswirksam'))]}")
    print(f"Beleg: {a.get('beleg')}")
    print(f"Grund: {a.get('grund')}")
    if a.get("vorschau") and not a.get("wiederholt"):
        print("Zum Eintragen denselben Befehl mit --ausfuehren aufrufen, nur nach Ja der Person.")
    if a.get("link"):
        print(f"Link: {a['link']}")


ABHOLEN_HILFE = """sendung-abholen: Abholung einer Direktlieferung erfassen (Tool-Tür T4, 30.10.2026).

  cbtool.py sendung-abholen <PO> [<PO> ...] --datum YYYY-MM-DD [--amazon FBA…] [--spediteur <name>]
                            --beleg "<satz>" --grund "<satz>" [--schluessel <id>] [--ausfuehren]

  <PO>          eine oder mehrere Bestellungen ohne Konfektionierer mit demselben Ziel (wörtlich oder eindeutiger Anfang),
                getrennt durch Leerzeichen oder Komma.
                Sie reisen danach in einer Sendung; keine andere Bestellung darf ungenannt in dieser Sendung reisen.
  --datum       Abholtag beim Lieferanten, nicht in der Zukunft, nicht vor dem Bestelldatum
  --amazon      Amazon-Shipment-ID (FBA…): Pflicht bei Lieferung direkt an Amazon FBA, sonst weglassen
  --spediteur   Name einer Spedition aus dem Tool; ohne bleibt der Spediteur der Sendung
  --beleg       Pflicht, 10 bis 500 Zeichen: woher die Information kommt, z. B. "Seller Central 30.10., FBA15MP34324"
  --grund       Pflicht, ein Satz (10 bis 300 Zeichen): warum die Abholung jetzt erfasst wird
  --schluessel  eigener Idempotenz-Schlüssel; ohne wird er aus dem Inhalt gebildet. Derselbe Befehl zweimal schreibt
                nie doppelt.
  --ausfuehren  eintragen. Holt erst die Vorschau und schreibt dann mit deren Stand; hat sich seither etwas geändert,
                schreibt das Tool nichts („Stand anders als in der Vorschau“). Ohne nur Vorschau, nichts geschrieben.

Offene Bestellungen gehen auf „In Transit“; schon unterwegs oder angeliefert: nur Nachtrag (Amazon-ID, Tag). Kein Bestand,
der Wareneingang bleibt „Angekommen“ bzw. bestellung-meilenstein --schritt eingang."""
AMAZON_RE = re.compile(r"^FBA[0-9A-Z]{6,12}$")


def cmd_sendung_abholen(args: list[str]) -> None:
    """Abholung erfassen (POST /sendungen/abholen). Standard: Vorschau; --ausfuehren schreibt."""
    if "--help" in args or "-h" in args:
        print(ABHOLEN_HILFE)
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    datum = _wert(args, "--datum")
    amazon = _wert(args, "--amazon")
    spediteur = _wert(args, "--spediteur")
    beleg_roh = _wert(args, "--beleg")
    grund_roh = _wert(args, "--grund")
    schluessel = _wert(args, "--schluessel")
    unbekannt = [a for a in args if a.startswith("--")]
    if unbekannt:
        _falsch(f"Unbekannt: {' '.join(unbekannt)}. --help zeigt alle Felder.")
    if not args:
        _falsch("sendung-abholen braucht mindestens eine Bestellung, z. B. PO-032.")
    nummern = []
    # Review K5: „PO-032,PO-033“ und „PO-032, PO-033“ gehen wie „PO-032 PO-033“.
    for teil in [t.strip() for a in args for t in a.split(",")]:
        if not teil:
            continue
        if not re.match(r"^[A-Za-z0-9._-]+$", teil):
            _falsch(f"„{teil}“ ist keine gültige Nummer (erlaubt Buchstaben, Ziffern, Punkt, Binde- und Unterstrich).")
        nummern.append(teil)
    if not nummern:
        _falsch("sendung-abholen braucht mindestens eine Bestellung, z. B. PO-032.")
    if len({n.lower() for n in nummern}) != len(nummern):
        _falsch("Jede Bestellung nur einmal nennen.")
    if len(nummern) > 20:
        _falsch("Höchstens 20 Bestellungen je Abholung.")
    if datum is None:
        _falsch("sendung-abholen braucht --datum YYYY-MM-DD (Abholtag).")
    _tag_param(datum, "--datum")
    if datum > _heute_berlin():
        _falsch(f"Das Abholdatum {_datum_text(datum, voll=True)} liegt in der Zukunft. Erfasst wird, was passiert ist.")
    if amazon is not None:
        amazon = amazon.strip().upper()
        if not AMAZON_RE.match(amazon):
            _falsch(f"--amazon erwartet eine Amazon-Shipment-ID wie FBA15MP34324, nicht „{amazon}“.")
    beleg = _beleg(beleg_roh)
    grund = re.sub(r"\s*[\r\n]+\s*", " ", grund_roh or "").strip()
    if len(grund) < GRUND_MIN:
        _falsch(f"--grund fehlt oder ist zu kurz: ein Satz, warum die Abholung jetzt erfasst wird ({GRUND_MIN} bis {GRUND_MAX} Zeichen).")
    if len(grund) > GRUND_MAX:
        _falsch(f"--grund darf höchstens {GRUND_MAX} Zeichen lang sein.")
    if schluessel is not None and not re.match(r"^[A-Za-z0-9._:-]{8,100}$", schluessel):
        _falsch("--schluessel: 8 bis 100 Zeichen aus Buchstaben, Ziffern, Punkt, Unterstrich, Doppelpunkt, Bindestrich.")
    body = {"bestellungen": nummern, "datum": datum, "beleg": beleg, "grund": grund}
    if amazon:
        body["amazon_shipment_id"] = amazon
    if spediteur is not None:
        body["spediteur"] = spediteur.strip()

    def senden(b: dict) -> dict:
        try:
            return call(f"{LESEN}/sendungen/abholen", b, method="POST", timeout=TIMEOUT_LESEN, plain_errors=True)
        except SystemExit as e:
            text = str(e.code)
            if text == "Tool antwortet 404." or text == "Tool antwortet 405.":  # Route fehlt (älteres Tool)
                raise SystemExit("Abholungen über den Schlüssel gibt es im Tool noch nicht. Bitte im Tool erfassen (Bestellung › ⋯ › Abholung erfassen).")
            raise SystemExit(f"Nicht eingetragen: {text}")

    # Immer erst die Vorschau: sie löst die Nummern auf („PO-032“ › volle Nummer) und liefert den Status je Bestellung.
    # Beim Schreiben geht dieser Stand als `erwartet` mit (Review K1): hat sich seither etwas geändert, bucht das Tool nichts.
    # Der Schlüssel kommt aus dem Inhalt mit den vollen Nummern, damit Kurzform und volle Nummer dieselbe Meldung sind.
    res = senden({**body, "vorschau": True, **({"idempotenz_schluessel": schluessel} if schluessel else {})})
    vorschau = res.get("aenderung") or {}
    if ausfuehren and not vorschau.get("wiederholt"):
        zeilen = vorschau.get("bestellungen") or []
        voll = [b.get("po") for b in zeilen] or nummern
        erwartet = {b.get("po"): b.get("statusVorher") for b in zeilen if b.get("po") and b.get("statusVorher")}
        key = schluessel or _idempotenz({"tuer": "sendung_abholen", **body, "bestellungen": voll})
        res = senden({**body, "idempotenz_schluessel": key, "vorschau": False, "erwartet": erwartet})
    a = res.get("aenderung") or {}
    amazon_txt = f" als {a['amazonShipmentId']}" if a.get("amazonShipmentId") else ""
    kopf = f"Abholung {_datum_text(a.get('abgeholtAm'), voll=True)}{amazon_txt}"
    if a.get("wiederholt"):
        print(f"Schon eingetragen (gleiche Meldung, {_datum_text((a.get('gebuchtAm') or '')[:10], voll=True)}): {kopf}. Nichts neu geschrieben.")
    elif a.get("vorschau"):
        print(f"Vorschau, nichts geschrieben: {kopf}")
    else:
        print(f"Eingetragen: {kopf}")
    for b in a.get("bestellungen") or []:
        wechsel = f"{b.get('statusVorherText')} › {b.get('statusNachherText')}" if b.get("statusVorher") != b.get("statusNachher") else f"{b.get('statusNachherText')} (nur Nachtrag)"
        um = ", in diese Sendung gelegt" if b.get("umgehaengt") else ""
        print(f"  {b.get('po')}: {wechsel}{um}")
    if a.get("spediteur"):
        print(f"Spediteur: {a['spediteur']}")
    if a.get("sendung"):
        print("Sendung danach: " + ", ".join(a["sendung"]))
    print(f"Beleg: {a.get('beleg')}")
    print(f"Grund: {a.get('grund')}")
    if a.get("vorschau") and not a.get("wiederholt"):
        print("Zum Eintragen denselben Befehl mit --ausfuehren aufrufen, nur nach Ja der Person.")
    if a.get("link"):
        print(f"Link: {a['link']}")


# ---- Sendungen

def _lage_text(s: dict) -> str | None:
    """Wo die Ware ist, rechnet das Tool. Älteres Tool ohne das Feld: None, dann bleibt die Ausgabe wie vorher. lage null: Amazon-Daten fehlen."""
    if "lage" not in s:
        return None
    if s["lage"] is None:
        return "Lage unbekannt, Amazon-Daten nicht geladen"
    return "Lage " + s["lage"] + (f" seit {_zeitpunkt(s['seit'])}" if s.get("seit") else "") + (f" ({s['widerspruch']})" if s.get("widerspruch") else "")


def _sendung_zeile(s: dict) -> str:
    teile = [s.get("nr") or "?", s.get("amazonId") or "ohne Amazon-ID", s.get("status") or "?"]
    if _lage_text(s):
        teile.append(_lage_text(s))
    if s.get("von"):
        teile.append(f"von {s['von']}")
    teile.append(f"ETA {_datum_text(s['eta'])}" if s.get("eta") else "ohne ETA")
    menge = f"{_n(s.get('stueck'))} St."
    if s.get("kartons") is not None:
        menge += f", {_n(s['kartons'])} Kartons"
    teile.append(menge)
    produkt = s.get("produkt") or ""
    weitere = len(s.get("positionen") or []) - 1
    if weitere > 0:
        produkt += f" (+{weitere} weitere)"
    teile.append(produkt)
    return " · ".join(teile)


def _menge_text(x) -> str:
    """Amazon-Menge: fehlt sie, ist sie unbekannt, nie 0."""
    return "unbekannt" if x is None else _n(x)


def _mengen_text(p: dict) -> str:
    return f"versandt {_menge_text(p.get('versandt'))} · eingebucht {_menge_text(p.get('eingebucht'))}"


def _amazon_text(p: dict) -> str:
    """`offen` ist hier Amazons Rest (versandt − eingebucht). Die Zulauf-Schätzung des Tools (sendinOpenUnits) zeigt dieser Befehl nicht."""
    return _mengen_text(p) + f" · offen {_menge_text(p.get('offen'))}" + (f" · {p['zustand']}" if p.get("zustand") else "") + (f" · {p['abweichung']}" if p.get("abweichung") else "")


MENGEN_AUSFALL = "Amazon-Mengen konnten gerade nicht geladen werden: die Zahlen sind unbekannt, nichts daraus schließen."


def _abweichungen(liste: list, ohne: list, res: dict) -> None:
    """Abweichungen je Position; das Tool entscheidet, was eine ist (positionMengen), hier wird nichts gerechnet."""
    if res.get("mengenNichtGeladen"):
        print(MENGEN_AUSFALL)
    elif not liste and not ohne:
        print("Keine Abweichung zwischen Tool und Amazon erkannt.")
    for s in liste:
        print(f"{s.get('nr')} · {s.get('amazonId') or 'ohne Amazon-ID'} · {s.get('status')}" + (f" · Amazon {s['amazon'].get('status')}, Stand {_zeitpunkt(s['amazon'].get('stand'))}" if s.get("amazon") else ""))
        for p in s.get("positionen") or []:
            if p.get("abweichung"):
                print(f"  {p.get('sku')} · {_amazon_text(p)}")
        for p in s.get("nurBeiAmazon") or []:
            print(f"  {p.get('sku')} · {_mengen_text(p)} · nur bei Amazon, nicht in der Einsendung")
    for a in ohne:
        kopf = f"{a.get('amazonId')} · {a.get('art')}" + (f" · {', '.join(a['bestellungen'])}" if a.get("bestellungen") else "")
        print(f"{kopf} · Amazon {a.get('amazonStatus')}, Stand {_zeitpunkt(a.get('stand'))}")
        for p in a.get("positionen") or []:
            if p.get("abweichung"):
                print(f"  {p.get('sku')} · {_amazon_text(p)}")
    if res.get("gekuerzt") or res.get("ohneEinsendungGekuerzt"):
        print("Gekürzt: mit --suche eingrenzen.")
    if res.get("mengenUnbekannt"):
        print(f"Nicht geprüft: {_n(res['mengenUnbekannt'])} Sendungen, deren Amazon-Mengen unbekannt sind.")


def cmd_sendungen(args: list[str]) -> None:
    status = _wahl(_wert(args, "--status"), "--status", ("offen", "alle"))
    suche = _wert(args, "--suche")
    limit = _zahl(_wert(args, "--limit"), "--limit", 1, 200)
    abweichung = _schalter(args, "--abweichung")
    _rest_leer(args)
    if abweichung:
        # Der Abgleich sucht vor allem in Abgeschlossenem: Standard alle, nicht offen.
        res = _ware_get("/sendungen", {"status": status or "alle", "suche": suche, "limit": limit or 200, "abweichung": "ja"})
        if "ohneEinsendung" not in res:
            raise SystemExit("Amazon-Mengen gibt es im Tool noch nicht.")
        _abweichungen(res.get("sendungen") or [], res.get("ohneEinsendung") or [], res)
        _stand(res)
        return
    res = _ware_get("/sendungen", {"status": status, "suche": suche, "limit": limit})
    liste = res.get("sendungen") or []
    art = "Offene Sendungen" if (status or "offen") == "offen" else "Sendungen"
    if not liste:
        print(f"Keine {'offenen ' if status != 'alle' else ''}Sendungen" + (f" zu „{suche}“" if suche else "") + ".")
    else:
        _kopf(art + (f" zu „{suche}“" if suche else ""), res, liste)
        _gruppen(liste, _sendung_zeile)
        if len(liste) <= WENIGE:
            for s in liste:
                print(f"  Link {s.get('nr')}: {s.get('link')}")
        _gekuerzt(res, liste)
    _stand(res)


def cmd_sendung(args: list[str]) -> None:
    res = _ware_get("/sendungen/" + _ref(args, "sendung", "IN-2026-0039 oder FBA15MM4GTB5"))
    a = res.get("ohneEinsendung")
    if a:
        print(f"{a.get('amazonId')} · keine Einsendung im Tool ({a.get('art')})")
        if _lage_text(a):
            print(_lage_text(a))
        _felder((
            ("Bestellungen", ", ".join(a.get("bestellungen") or []) or "keine trägt diese Amazon-ID"),
            ("Amazon-Status", a.get("amazonStatus") or "unbekannt"),
            ("Amazon-Lager", a.get("lager") or "unbekannt"),
            ("Amazon-Mengen, Stand", _zeitpunkt(a.get("stand")) or "unbekannt, der Abgleich hat diese Sendung nicht gespeichert"),
        ))
        if res.get("mengenNichtGeladen"):
            print(MENGEN_AUSFALL)
        if a.get("positionen"):
            print("Positionen:")
        else:
            print("Positionen: keine gespeichert, Mengen unbekannt.")
        for p in a.get("positionen") or []:
            print(f"  {p.get('sku')} · {p.get('produkt')} · {_amazon_text(p)}")
        _stand(res)
        return
    s = res.get("sendung") or {}
    print(f"{s.get('nr')} · {s.get('status')}")
    if _lage_text(s):
        print(_lage_text(s))
    _felder((
        ("Amazon-Shipment-ID", s.get("amazonId") or "noch keine"),
        ("Gruppe", s.get("gruppe")),
        ("Von", s.get("von")),
        ("ETA", _datum_text(s.get("eta"), voll=True)),
        ("Angelegt am", _datum_text(s.get("angelegtAm"), voll=True)),
        ("Stück", _n(s.get("stueck"))),
        ("Kartons", _n(s["kartons"]) if s.get("kartons") is not None else "keine Angabe"),
        ("Link", s.get("link")),
    ))
    # Ältere Tool-Stände liefern das Feld nicht: dann keine Mengenzeile, statt „unbekannt“ zu behaupten.
    hat_mengen = "amazon" in s
    if hat_mengen:
        am = s.get("amazon")
        if res.get("mengenNichtGeladen"):
            print(MENGEN_AUSFALL)
        else:
            print("Amazon-Mengen: " + (f"Stand {_zeitpunkt(am.get('stand'))}, Status {am.get('status')}" + (f", Lager {am['lager']}" if am.get("lager") else "") if am else "unbekannt, der Abgleich hat diese Sendung nicht gespeichert"))
    if s.get("positionen"):
        print("Positionen:")
        for p in s["positionen"]:
            kartons = f" · {_n(p['kartons'])} Kartons" if p.get("kartons") is not None else ""
            mengen = f" · {_amazon_text(p)}" if hat_mengen else ""
            print(f"  {p.get('sku')} · {p.get('produkt')} · {_n(p.get('stueck'))} St.{kartons}{mengen}")
    for p in s.get("nurBeiAmazon") or []:
        print(f"  {p.get('sku')} · {p.get('produkt')} · {_mengen_text(p)} · nur bei Amazon, nicht in der Einsendung")
    _stand(res)


# ---- Bestand

def _abruf_text(abruf: str | None) -> str | None:
    """`fba.abruf` (Abruf direkt von Amazon, ISO) in der Form des Tools (bestandStandSatz in bestand-alter.ts): `heute 06:10`
    bzw. `vom 18.11. 06:10, 1 Tag alt`, Berliner Zeit. None ohne Abruf (Openbridge, älteres Tool) oder unlesbar."""
    if not _text(abruf):  # Zahl, Objekt, null oder leer: wie ohne Feld
        return None
    m = re.match(r"^(\d{2})\.(\d{2})\.(\d{4}) (\d{2}:\d{2})$", _zeitpunkt(abruf) or "")
    if not m:
        return None
    tag = datetime(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    tage = (datetime.strptime(_heute_berlin(), "%Y-%m-%d") - tag).days
    if tage <= 0:
        return f"heute {m.group(4)}"
    return f"vom {m.group(1)}.{m.group(2)}. {m.group(4)}, {tage} {'Tag' if tage == 1 else 'Tage'} alt"


def _bestand_zeile(b: dict) -> str:
    teile = [b.get("sku") or "?", b.get("name") or "", b.get("marktplatz") or ""]
    f = b.get("fba")
    if f:
        zulauf = (f.get("zulaufWorking") or 0) + (f.get("zulaufShipped") or 0) + (f.get("zulaufReceiving") or 0)
        wann = _abruf_text(f.get("abruf")) or f"vom {_datum_text(f.get('datum'))}"
        teile.append(f"FBA {_n(f.get('verfuegbar'))} verfügbar, {_n(f.get('reserviert'))} reserviert, Amazon-Zulauf {_n(zulauf)} ({wann})")
    else:
        teile.append("FBA unbekannt")
    if b.get("lagerGesamt") is None:
        teile.append("Lager unbekannt")
    else:
        orte = ", ".join(f"{l.get('standort')} {_n(l.get('stueck'))}" for l in b.get("lager") or [])
        teile.append(f"Lager {_n(b['lagerGesamt'])}" + (f" ({orte})" if orte else ""))
    if b.get("beimHersteller"):
        teile.append(f"beim Hersteller {_n(b['beimHersteller'])}")
    teile.append(f"unterwegs {_n((b.get('unterwegs') or {}).get('stueck'))}")
    return " · ".join(t for t in teile if t)


def _bestand_einzeln(b: dict) -> None:
    f = b.get("fba")
    if f:
        print(f"    Amazon-Zulauf: working {_n(f.get('zulaufWorking'))}, shipped {_n(f.get('zulaufShipped'))}, receiving {_n(f.get('zulaufReceiving'))}")
    elif b.get("fbaHinweis"):
        print(f"    FBA: {b['fbaHinweis']}")
    for a in (b.get("unterwegs") or {}).get("anlieferungen") or []:
        spaet = f" (+{a['ueberfaelligTage']} T überfällig)" if a.get("ueberfaelligTage") else ""
        print(f"    unterwegs: {a.get('ref')} · {a.get('art')} · {_n(a.get('stueck'))} St. · ETA {_datum_text(a.get('eta')) or '–'}{spaet}")
    # Älteres Tool ohne die Felder: keine Zeile. nachLage teilt die Sendungen in „unterwegs“ auf. ohneEinsendung steht nicht in nachLage;
    # Art bestellung und Direktlieferungen können in „unterwegs“ stecken, nicht addieren.
    if "nachLage" in b:
        if b["nachLage"] is None:
            print("    Einsendungen nach Lage: unbekannt, die Amazon-Daten konnten gerade nicht geladen werden")
        else:
            teile = ", ".join(f"{stufe} {_n(stueck)}" for stufe, stueck in b["nachLage"].items())
            print(f"    Einsendungen nach Lage: {teile or 'nichts offen'}")
    if "ohneEinsendung" in b:
        if b["ohneEinsendung"] is None:
            print("    ohne Einsendung: unbekannt, die Amazon-Daten konnten gerade nicht geladen werden")
        for z in b["ohneEinsendung"] or []:
            print(f"    ohne Einsendung: {z.get('amazonId')} · {z.get('art')} · {_lage_text(z) or 'Lage unbekannt'} · {_mengen_text(z)} · offen {_menge_text(z.get('offen'))}")
        if b["ohneEinsendung"]:
            print("    ohne Einsendung steht nicht in der Lage-Aufteilung; Art bestellung und Direktlieferungen können in „unterwegs“ stecken, nicht addieren")
    print(f"    Link: {b.get('link')}")


def cmd_bestand(args: list[str]) -> None:
    suche = _wert(args, "--suche")
    # Ohne Suche sind es über 50 Produkte; die Voreinstellung des Tools (50) schnitte sonst ab.
    limit = _zahl(_wert(args, "--limit"), "--limit", 1, 200) or 200
    _rest_leer(args)
    res = _ware_get("/bestand", {"suche": suche, "limit": limit})
    liste = res.get("bestand") or []
    if not liste:
        print("Kein Bestand" + (f" zu „{suche}“" if suche else "") + ".")
    else:
        _kopf("Bestand" + (f" zu „{suche}“" if suche else ""), res, liste)
        for b in liste:
            print("  " + _bestand_zeile(b))
            if len(liste) <= WENIGE:
                _bestand_einzeln(b)
        _gekuerzt(res, liste)
        hinweise = sorted({b.get("hinweis") for b in liste if b.get("hinweis")})
        for h in hinweise:
            print(f"Hinweis: {h}")
    _stand(res)


# ---- Herkunft des Bestands

HERKUNFT_FEHLT = "Die Herkunft des Bestands gibt es im Tool noch nicht (Route /api/brain-read/bestand/<sku>/herkunft fehlt)."


def _bewegung_zeile(b: dict) -> str:
    menge = b.get("menge") or 0
    beleg = [b.get("bestellung"), b.get("einsendung"), b.get("amazonId")]
    teile = [_datum_text(b.get("datum"), voll=True) or "?", ("+" if menge > 0 else "") + _n(menge), b.get("art") or ""]
    teile += [x for x in beleg if x]
    if b.get("storno"):
        teile.append("Storno")
    if b.get("saldo") is not None:
        teile.append(f"Saldo {_n(b.get('saldo'))}")
    if b.get("grund"):
        teile.append(f"zählt nicht: {b['grund']}")
    return " · ".join(t for t in teile if t)


def cmd_bestand_herkunft(args: list[str]) -> None:
    if len(args) != 1 or not args[0].strip() or args[0].startswith("-"):
        _falsch("bestand-herkunft braucht genau eine SKU, wörtlich wie in der Ausgabe von bestand.")
    try:
        res = _ware_get("/bestand/" + urllib.parse.quote(args[0].strip(), safe="") + "/herkunft")
    except SystemExit as e:
        # Die Route antwortet bei unbekannter SKU mit Text; ohne Text fehlt die Route selbst (älteres Tool).
        if e.code == "Tool antwortet 404.":
            raise SystemExit(HERKUNFT_FEHLT)
        raise
    print(" · ".join(t for t in (res.get("sku"), res.get("name")) if t))
    abgleich = res.get("abgleich") or {}
    print(f"Abgleich mit dem Lagerbestand: {abgleich.get('text') or 'unbekannt'}")
    for l in res.get("lager") or []:
        if l.get("lagerbestand") is None:
            vergleich = "kein Lagerbestand zum Vergleichen"
        else:
            ergebnis = "stimmt" if l.get("stimmt") else "STIMMT NICHT"
            vergleich = f"Bewegungen {_n(l.get('summeBewegungen'))}, Lagerbestand {_n(l.get('lagerbestand'))}, {ergebnis}"
        print(f"{l.get('standort')}: {vergleich}")
        for b in l.get("bewegungen") or []:
            print("  " + _bewegung_zeile(b))
    if res.get("link"):
        print(f"Link: {res['link']}")
    _stand(res)


# ---- Reklamationsfälle (nur lesen, eingereicht wird nichts)

FAELLE_FEHLT = "Reklamationsfälle gibt es im Tool noch nicht (Route /api/brain-read/faelle fehlt)."
ARBEIT_UNBEKANNT = {
    "kein_recht": "Bestehende Arbeit unbekannt: Dieses Konto darf keine Aufgaben lesen.",
    "fehler": "Bestehende Arbeit unbekannt: Aufgaben konnten gerade nicht geladen werden.",
}


def _faelle_get(pfad: str) -> dict:
    try:
        return _ware_get(pfad)
    except SystemExit as e:
        # Die Route antwortet bei Unbekanntem mit Text; ohne Text fehlt die Route selbst (älteres Tool).
        if e.code == "Tool antwortet 404.":
            raise SystemExit(FAELLE_FEHLT)
        raise


def _arbeit_text(liste) -> str | None:
    if liste is None:
        return None
    if not liste:
        return "keine offene Aufgabe gefunden"
    return ", ".join(f"{a.get('nr')} ({a.get('fuer') or 'niemand'}, {a.get('status')})" for a in liste)


def _bezug_text(z: dict) -> str | None:
    return z.get("einsendung") or ", ".join(z.get("bestellungen") or []) or None


def _fall_zeile(f: dict) -> str:
    teile = [f.get("fbaId"), f.get("sku"), _bezug_text(f), f.get("stufe"), f"Amazon {f.get('status')}", f"{_n(f.get('eingebucht'))} von {_n(f.get('versandt'))} eingebucht", f"Rest {_n(f.get('rest'))}", f"Saldo {_n(f.get('saldo'))}"]
    return " · ".join(t for t in teile if t)


def _ungeprueft_zeile(u: dict) -> str:
    return " · ".join(t for t in (u.get("fbaId"), u.get("sku"), _bezug_text(u), u.get("grund")) if t)


def cmd_faelle(args: list[str]) -> None:
    _rest_leer(args)
    res = _faelle_get("/faelle")
    liste = res.get("faelle") or []
    je = ", ".join(f"{k} {_n(v)}" for k, v in (res.get("jeStufe") or {}).items())
    print(f"Reklamationsfälle: {_n(res.get('anzahl', len(liste)))}" + (f" ({je})" if je else "") + f". Zählt noch: {_n(res.get('zaehltNoch'))}.")
    for f in liste:
        print(_fall_zeile(f))
        print(f"  {f.get('vorschlag')}")
        for h in f.get("hinweise") or []:
            print(f"  Hinweis: {h}")
        arbeit = _arbeit_text(f.get("bestehendeArbeit"))
        if arbeit:
            print(f"  Bestehende Arbeit: {arbeit}")
    ungeprueft = res.get("ungeprueft") or []
    if ungeprueft:
        print(f"Ungeprüft, Mengen unbekannt ({_n(len(ungeprueft))}):")
        for u in ungeprueft:
            arbeit = _arbeit_text(u.get("bestehendeArbeit"))
            print("  " + _ungeprueft_zeile(u) + (f" · Arbeit: {arbeit}" if arbeit and u.get("bestehendeArbeit") else ""))
    if res.get("arbeit") in ARBEIT_UNBEKANNT:
        print(ARBEIT_UNBEKANNT[res["arbeit"]])
    _stand(res)


def cmd_fall(args: list[str]) -> None:
    if len(args) != 2 or any(not a.strip() or a.startswith("-") for a in args):
        _falsch("fall braucht FBA-ID und SKU, beide wörtlich wie in der Ausgabe von faelle oder sendung.")
    res = _faelle_get("/faelle/" + "/".join(urllib.parse.quote(a.strip(), safe="") for a in args))
    if res.get("keinFall"):
        k = res["keinFall"]
        print(f"{k.get('fbaId')} · {k.get('sku')}: kein Fall. {k.get('grund')}")
    elif res.get("ungeprueft"):
        print("Ungeprüft: " + _ungeprueft_zeile(res["ungeprueft"]))
    else:
        f = res.get("fall") or {}
        print(_fall_zeile(f))
        print(f.get("vorschlag"))
        if f.get("lager") or f.get("absender"):
            print(" · ".join(t for t in (f"Lager {f['lager']}" if f.get("lager") else None, f"Absender {f['absender']}" if f.get("absender") else None) if t))
        for n in f.get("nachbarn") or []:
            mengen = f"{_n(n.get('eingebucht'))} von {_n(n.get('versandt'))}, zählt {_n(n.get('beitrag'))}" if n.get("beitrag") is not None else "Mengen unbekannt"
            print(" · ".join(t for t in ("Nachbar " + str(n.get("fbaId")), n.get("status"), n.get("absender"), _datum_text(n.get("sendungsdatum")), mengen) if t))
        t = f.get("tage") or {}
        zustellung = _datum_text(t.get("zustellung")) or "unbekannt"
        print(f"Tage: Sendungsdatum {_datum_text(t.get('sendungsdatum')) or 'unbekannt'}, Zustellung {zustellung}" + ("" if t.get("zustellungSicher") else " (unsicher)") + f", Abschluss {_datum_text(t.get('abschluss')) or 'offen'}, reklamierbar ab {_datum_text(t.get('reklamierbarAb')) or 'unbekannt'}")
        print(f"Frist: {_datum_text(t.get('fristBis')) or 'unbekannt'} ({t.get('fristQuelle')}), warnt nur")
        for h in f.get("hinweise") or []:
            print(f"Hinweis: {h}")
    arbeit = _arbeit_text((res.get("fall") or res.get("ungeprueft") or {}).get("bestehendeArbeit"))
    if arbeit:
        print(f"Bestehende Arbeit: {arbeit}")
    if res.get("arbeit") in ARBEIT_UNBEKANNT:
        print(ARBEIT_UNBEKANNT[res["arbeit"]])
    _stand(res)


# ---- Bestellplanung

PLAN_STATUS = ("faellig", "ueberfaellig", "alle", "vorschlag", "angepasst", "bestaetigt")


def _plan_zeile(z: dict) -> str:
    teile = [z.get("sku") or "?", z.get("produkt") or ""]
    if z.get("lieferant"):
        teile.append(z["lieferant"])
    teile.append(z.get("marktplatz") or "")
    teile.append(f"bestellen bis {_datum_text(z.get('bestellenBis'))}" + (" (überfällig)" if z.get("ueberfaellig") else ""))
    teile.append(f"Ankunft {_datum_text(z.get('ankunft'))}")
    teile.append(f"{_n(z.get('menge'))} St.")
    teile.append(z.get("status") or "")
    weitere = len(z.get("bestellungen") or []) - 1
    if weitere > 0:
        teile.append(f"+{weitere} weitere geplant")
    return " · ".join(t for t in teile if t)


def cmd_bestellplanung(args: list[str]) -> None:
    status = _wahl(_wert(args, "--status"), "--status", PLAN_STATUS)
    suche = _wert(args, "--suche")
    markt = _wahl(_wert(args, "--marktplatz"), "--marktplatz", ("DE", "US", "alle"))
    limit = _zahl(_wert(args, "--limit"), "--limit", 1, 200)
    _rest_leer(args)
    res = _ware_get("/bestellplanung", {"status": status, "suche": suche, "marktplatz": markt, "limit": limit})
    liste = res.get("bestellplanung") or []
    rahmen = f"Marktplatz {res.get('marktplatz') or markt or 'alle'}" + (f", Status {status}" if status else "") + (f", zu „{suche}“" if suche else "")
    if not liste:
        print(f"Keine geplanten Bestellungen ({rahmen}).")
    else:
        _kopf(f"Bestellplanung, {rahmen}", res, liste)
        for z in liste:
            print("  " + _plan_zeile(z))
            if len(liste) <= WENIGE:
                for o in (z.get("bestellungen") or [])[1:]:
                    print(f"    danach: bestellen bis {_datum_text(o.get('bestellenBis'))} · Ankunft {_datum_text(o.get('ankunft'))} · {_n(o.get('menge'))} St. · {o.get('status')}")
        _gekuerzt(res, liste)
        print(f"Link: {liste[0].get('link')}")
    _stand(res)


# ---- Absatz

def _conv(z: dict) -> str:
    """Conversion wie das Tool; markiert, wenn Tage ohne Sitzungen mitzählen (Historie vor 11.07.2026)."""
    if z.get("conversionPct") is None:
        return "Conversion –"
    text = f"Conversion {_dez(z['conversionPct'])} %"
    if (z.get("sitzungsTage") or 0) < (z.get("datentage") or 0):
        text += f" (zu hoch: nur {_n(z.get('sitzungsTage'))} von {_n(z.get('datentage'))} Tagen mit Sitzungen)"
    return text


def _umsatz(z: dict) -> str:
    if z.get("umsatz") is None:
        return "Umsatz unbekannt"
    text = _eur(z["umsatz"])
    if (z.get("umsatzTage") or 0) < (z.get("datentage") or 0):
        text += f" (nur {_n(z.get('umsatzTage'))} von {_n(z.get('datentage'))} Tagen mit Umsatz)"
    return text


def _periode(p: str | None) -> str:
    return _datum_text(p) if p and re.match(r"^\d{4}-\d{2}-\d{2}$", p) else (p or "?")


def _amazon_zahlen(z: dict) -> str:
    return " · ".join((f"{_n(z.get('stueck'))} St.", _umsatz(z), f"{_n(z.get('sitzungen'))} Sitzungen", _conv(z)))


def cmd_absatz(args: list[str]) -> None:
    suche = _wert(args, "--suche")
    von = _tag_param(_wert(args, "--von"), "--von")
    bis = _tag_param(_wert(args, "--bis"), "--bis")
    kanal = _wahl(_wert(args, "--kanal"), "--kanal", ("amazon", "shop", "alle"))
    je = _wahl(_wert(args, "--je"), "--je", ("produkt", "tag", "woche"))
    _rest_leer(args)
    res = _ware_get("/absatz", {"suche": suche, "von": von, "bis": bis, "kanal": kanal, "je": je})
    zr = res.get("zeitraum") or {}
    print(f"Absatz {_datum_text(zr.get('von'), voll=True)} bis {_datum_text(zr.get('bis'), voll=True)}, je {res.get('je')}, Kanal {res.get('kanal')}" + (f", zu „{suche}“" if suche else "") + ":")
    zu_hoch = False
    a = res.get("amazon")
    if a is not None:
        zeilen = a.get("zeilen") or []
        g = a.get("gesamt") or {}
        print(f"Amazon gesamt ({_n(a.get('skus'))} SKU{'' if a.get('skus') == 1 else 's'}): {_amazon_zahlen(g)}")
        zu_hoch = (g.get("sitzungsTage") or 0) < (g.get("datentage") or 0)
        for z in zeilen:
            kopf = f"{z.get('sku')} · {z.get('produkt')}" if z.get("sku") else _periode(z.get("periode"))
            print(f"  {kopf} · {_amazon_zahlen(z)}")
            if z.get("link") and len(zeilen) <= WENIGE:
                print(f"    Link: {z['link']}")
        if not zeilen:
            print("  keine Amazon-Verkäufe im Zeitraum")
    sh = res.get("shops")
    if sh is not None:
        shops = sh.get("shops") or []
        produkte = sh.get("produkte") or []
        if suche:
            # Die Summen je Shop filtert das Tool nicht nach der Suche; die Produktzeilen schon (gleiche Regel wie
            # hier: SKU oder Name enthält den Text). Hier noch einmal gefiltert, damit nie eine fremde Zeile durchrutscht.
            s_klein = suche.strip().lower()
            produkte = [p for p in produkte if s_klein in (p.get("sku") or "").lower() or s_klein in (p.get("produkt") or "").lower()]
        if produkte:
            print("Shops je Produkt:")
            for p in produkte:
                teile = [p.get("shop") or "?"]
                if p.get("periode"):
                    teile.append(_periode(p["periode"]))
                teile += [p.get("sku") or "ohne SKU", p.get("produkt") or "", f"{_n(p.get('stueck'))} St.", f"{_n(p.get('bestellungen'))} Bestellungen"]
                if p.get("positionenOhneStueck"):
                    teile.append(f"{_n(p['positionenOhneStueck'])} Positionen ohne Stückzahl")
                print("  " + " · ".join(t for t in teile if t))
        elif suche:
            print(f"Shops: kein Verkauf zu „{suche}“.")
        if suche:
            kopf = "Shops gesamt (nicht nach Suche gefiltert):"
        else:
            kopf = "Shops:" if shops else "Shops: keine"
        if shops or not suche:
            print(kopf)
        for s in shops:
            teile = [s.get("shop") or "?"]
            if s.get("periode"):
                teile.append(_periode(s["periode"]))
            teile += [f"{_n(s.get('bestellungen'))} Bestellungen", f"Netto {_eur(s.get('umsatzNetto'))}"]
            if s.get("bestellungenOhneNetto"):
                teile.append(f"{_n(s['bestellungenOhneNetto'])} Bestellungen ohne Netto")
            print("  " + " · ".join(teile) + (f" · {s['link']}" if s.get("link") and len(shops) <= WENIGE else ""))
        if sh.get("hinweis"):
            print(f"Hinweis Shops: {sh['hinweis']}")
    if zu_hoch:
        print("Hinweis Conversion: Für Tage vor dem 11.07.2026 (alte Flieber-Historie) fehlen die Sitzungen. Werte mit „zu hoch“ "
              "zählen Stück ohne Sitzungen mit und können über 100 % liegen; nicht als echte Conversion lesen.")
    _stand(res)


# ---------------------------------------------------------------- Einsendung starten (Tür einsendung_starten, 06.11.2026)

EINSENDUNG_START_HILFE = """einsendung-starten: Einsendungs-Auftrag im Tool starten, derselbe Ablauf wie im Dialog (Tool-Tür einsendung_starten).

  cbtool.py einsendung-starten --lager <code> --bereit-ab YYYY-MM-DD --position SKU=<einheiten>[@JJJJ-MM-TT] [--position ...]
                               --beleg "<satz>" [--schluessel <id>] [--ausfuehren]

  --lager       Lager-Code wie im Tool
  --bereit-ab   ab wann die Ware versandbereit ist
  --position    SKU wörtlich und Einheiten; @Datum ist das MHD, wo das Tool es verlangt
  --beleg       Pflicht, 10 bis 500 Zeichen: woher der Auftrag kommt, mit Link
  --schluessel  eigener Idempotenz-Schlüssel; ohne wird er aus Inhalt und Tag gebildet. Derselbe Befehl am selben Tag
                startet nie zweimal.
  --ausfuehren  starten, nur nach Ja der Person. Ohne nur Vorschau: das Tool prüft den Antrag, ruft Amazon nicht und schreibt nichts.

Der Start ruft Amazon. Transport und kostenpflichtige Lager bestätigt eine Person im Tool, die Mail bleibt ein Entwurf.
Ob ein Konto starten darf, entscheidet das Tool: Heute ist die Tür für alle geschlossen (403), Personen arbeiten im Dialog.
Den Stand zeigt einsendung-stand <id>."""
EINSENDUNG_TUER = "/einsendungen/auftrag"
TIMEOUT_START = 65.0  # Die Route darf 60 s laufen. Bricht die Verbindung ab, startet derselbe Befehl nicht neu (Schlüssel).
EINSENDUNG_FEHLT = "Einsendungen über den Schlüssel starten gibt es im Tool noch nicht. Bitte im Tool anlegen."
AUSGANG_UNKLAR = "Ausgang unklar, nicht neu starten"
NICHT_ANGEKOMMEN = (401, 403, 404, 422, 423)  # Das Tool hat beim Ausführen sicher nichts gestartet.


def _einsendung_positionen(args: list[str]) -> list[dict]:
    positionen = []
    while "--position" in args:
        p = _wert(args, "--position")
        m = re.match(r"^\s*([A-Za-z0-9._-]+)\s*=\s*(\d+)\s*(?:@\s*(\d{4}-\d{2}-\d{2})\s*)?$", p or "")
        if not m or int(m.group(2)) <= 0:
            _falsch(f"--position erwartet SKU=Menge oder SKU=Menge@JJJJ-MM-TT, z. B. SKU-TEST-1=120, nicht „{p}“.")
        pos = {"sku": m.group(1), "einheiten": int(m.group(2))}
        if m.group(3):
            _tag_param(m.group(3), "--position")
            pos["mhd"] = m.group(3)
        positionen.append(pos)
    skus = [p["sku"].lower() for p in positionen]
    if not skus:
        _falsch("einsendung-starten braucht mindestens eine --position SKU=<einheiten>.")
    if len(set(skus)) != len(skus):
        _falsch("Jede SKU darf nur einmal in --position stehen.")
    return sorted(positionen, key=lambda p: p["sku"])


def _einsendung_auftrag(a: dict) -> None:
    """Stand eines Auftrags, gleich für einsendung-starten und einsendung-stand."""
    for p in a.get("positionen") or []:
        print(f"  {p.get('sku')}: {p.get('einheiten')} Einheiten, {p.get('kartons')} Kartons")
    print(f"Lager: {a.get('lager')} · {a.get('versandart')} · Schritt {a.get('schritt')}")
    print(f"Stand: {a.get('stand')}")
    if a.get("braucht_person"):
        print("Eine Person ist dran: im Tool unter Bewegungen die Karte der Einsendung öffnen. Bots bestätigen und brechen nicht ab.")
    if a.get("frist"):
        print(f"Frist: {a['frist']}")
    if a.get("klaerung"):
        print(f"Klärung: {a['klaerung']}")
    for x in a.get("abweichung") or []:
        print(f"Abweichung: {x}")
    if a.get("pruefliste"):
        print("Prüfliste:")
        for z in a["pruefliste"]:
            urteil = "nicht prüfbar" if z.get("passt") is None else ("passt" if z.get("passt") else "passt NICHT")
            print(f"  {z.get('feld')}: Tool {z.get('tool')}, Amazon {z.get('amazon') if z.get('amazon') is not None else 'unbekannt'} · {urteil}")
        if a.get("pruefliste_nur_im_tool"):
            print(f"  Dazu {a['pruefliste_nur_im_tool']} Zeilen nur im Tool (etwa Kosten).")
    for s in a.get("sendungen") or []:
        if s.get("fba_id"):
            print(f"Sendung: {s['fba_id']}" + (f" · {s['transporteur']}" if s.get("transporteur") else ""))


def cmd_einsendung_starten(args: list[str]) -> None:
    """Einsendung starten (POST /einsendungen/auftrag). Standard: Vorschau; --ausfuehren startet."""
    if "--help" in args or "-h" in args:
        print(EINSENDUNG_START_HILFE)
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    lager = _wert(args, "--lager")
    bereit = _wert(args, "--bereit-ab")
    beleg_roh = _wert(args, "--beleg")
    schluessel = _wert(args, "--schluessel")
    positionen = _einsendung_positionen(args)
    if args:
        _falsch(f"Unbekannt: {' '.join(args)}")
    if not lager or not lager.strip():
        _falsch("einsendung-starten braucht --lager <code>.")
    if bereit is None:
        _falsch("einsendung-starten braucht --bereit-ab YYYY-MM-DD.")
    _tag_param(bereit, "--bereit-ab")
    beleg = _beleg(beleg_roh)
    if schluessel is not None and not re.match(r"^[A-Za-z0-9._:-]{8,100}$", schluessel):
        _falsch("--schluessel: 8 bis 100 Zeichen aus Buchstaben, Ziffern, Punkt, Unterstrich, Doppelpunkt, Bindestrich.")
    body = {"antrag": {"lagerCode": lager.strip(), "bereitAb": bereit, "positionen": positionen}, "beleg": beleg}

    def senden(b: dict) -> dict:
        vorschau = b.get("vorschau") is True
        try:
            return call(f"{LESEN}{EINSENDUNG_TUER}", b, method="POST", timeout=TIMEOUT_START, plain_errors=True)
        except SystemExit as e:
            text = str(e.code)
            status = getattr(e, "status", None)
            if text == "Tool antwortet 404." and status == 404:  # Route fehlt (älteres Tool)
                raise SystemExit(EINSENDUNG_FEHLT)
            if vorschau or status in NICHT_ANGEKOMMEN:
                raise SystemExit(f"Nicht gestartet: {text}")
            # 5xx, 409, nicht erreichbar: Der Start kann gelaufen sein.
            raise SystemExit(text if text.startswith(AUSGANG_UNKLAR) else f"{AUSGANG_UNKLAR}: {text}")
        except (OSError, http.client.HTTPException) as e:  # Lese-Timeout, Verbindung abgerissen
            if vorschau:
                raise SystemExit(f"Nicht gestartet: Das Tool antwortet nicht ({e}).")
            raise SystemExit(f"{AUSGANG_UNKLAR}: Das Tool antwortet nicht ({e}). Mit demselben Befehl den Stand erfragen oder im Tool prüfen.")

    v = senden({**body, "vorschau": True}).get("aenderung") or {}
    if not ausfuehren or not v.get("anlegbar"):
        print(f"Vorschau, nichts gestartet: {v.get('lager')} · {v.get('versandart') or 'Versandart offen'}")
        for p in v.get("positionen") or []:
            print(f"  {p.get('sku')}: {p.get('einheiten')} Einheiten" + (f", {p['kartons']} Kartons" if p.get("kartons") is not None else ""))
        for b in v.get("befunde") or []:
            print(f"Befund: {b.get('text')}")
        for b in v.get("hinweise") or []:
            print(f"Hinweis: {b.get('text')}")
        print(f"Beleg: {v.get('beleg')}")
        if v.get("anlegbar"):
            print("Zum Starten denselben Befehl mit --ausfuehren aufrufen, nur nach Ja der Person. Der Start ruft Amazon.")
        elif ausfuehren:
            raise SystemExit("Nicht gestartet: Das Tool kann den Antrag so nicht anlegen (Befunde oben).")
        return
    key = schluessel or _idempotenz({"tuer": "einsendung_starten", "tag": _heute_berlin(), **body})
    a = senden({**body, "idempotenz_schluessel": key, "vorschau": False}).get("aenderung") or {}
    ids = a.get("auftrag_ids") or [a.get("auftrag_id")]
    if a.get("wiederholt"):
        print(f"Schon gestartet: Auftrag {', '.join(ids)}. Nichts neu geschrieben.")
    elif a.get("teilfehler"):
        print(f"Teilweise gestartet: Auftrag {', '.join(ids)}")
    else:
        print(f"Gestartet: Auftrag {', '.join(ids)}")
    if a.get("teilfehler"):
        print(f"Nicht alles lief ({AUSGANG_UNKLAR}): {a['teilfehler']}")
    if a.get("auftrag"):
        _einsendung_auftrag(a["auftrag"])
    print(f"Beleg: {a.get('beleg')}")
    for i in ids:
        print(f"Weiter: einsendung-stand {i}")


def cmd_einsendung_stand(args: list[str]) -> None:
    """Stand, Prüfliste und Klärung eines Auftrags (GET /einsendungen/auftrag/<id>). Nur lesen."""
    nr = _ref(args, "einsendung-stand", "die Auftrags-ID aus einsendung-starten")
    try:
        res = call(f"{LESEN}{EINSENDUNG_TUER}/{nr}", method="GET", timeout=TIMEOUT_LESEN, plain_errors=True)
    except SystemExit as e:
        raise SystemExit(EINSENDUNG_FEHLT if str(e.code) == "Tool antwortet 404." else str(e.code))
    except (OSError, http.client.HTTPException) as e:  # Lese-Timeout, Verbindung abgerissen
        raise SystemExit(f"Das Tool antwortet nicht ({e}). Gleich noch einmal versuchen.")
    a = res.get("auftrag") or {}
    print(f"Auftrag {a.get('id')}")
    _einsendung_auftrag(a)


WARE = {
    "bestellungen": cmd_bestellungen,
    "bestellung": cmd_bestellung,
    "bestellung-eta": cmd_bestellung_eta,
    "bestellung-meilenstein": cmd_bestellung_meilenstein,
    "einsendung-status": cmd_einsendung_status,
    "einsendung-starten": cmd_einsendung_starten,
    "einsendung-stand": cmd_einsendung_stand,
    "sendung-abholen": cmd_sendung_abholen,
    "sendungen": cmd_sendungen,
    "sendung": cmd_sendung,
    "bestand": cmd_bestand,
    "bestand-herkunft": cmd_bestand_herkunft,
    "faelle": cmd_faelle,
    "fall": cmd_fall,
    "bestellplanung": cmd_bestellplanung,
    "absatz": cmd_absatz,
}


# ---------------------------------------------------------------- Kosten: Kosten-Zugang für Claude (28.12.2026)
# Regeln, Grenzen und Gehaltssperre prüft das Tool. Hier nur: Liste schicken, Vorschau zeigen, und vor dem Buchen in der
# Datenbank von T3 nachsehen, ob eine PERSON in genau diesem Chat „Ja K-n“ geschrieben hat. Das schützt vor Versehen (eine
# Sitzung ohne Person, die Nachricht eines anderen Agenten), nicht vor Absicht.

CLAUDE_KEY_FILE = os.path.join(HOME, "claude-key")
T3_DB = os.path.expanduser("~/.t3/userdata/statev2.sqlite")
KOSTEN_FEHLT = "Den Kosten-Zugang gibt es im Tool noch nicht."


def _claude_key() -> str:
    key = _read(CLAUDE_KEY_FILE)
    if not key:
        raise SystemExit("Der Schlüssel des Kontos Claude fehlt (~/.cb-brain/claude-key). Der Schlüssel einer Person geht hier nicht.")
    return key


def _kosten_call(pfad: str, body=None, method: str = "POST") -> dict:
    try:
        res = call(f"{LESEN}/kosten{pfad}", body, method=method, key=_claude_key(), timeout=TIMEOUT_LESEN, plain_errors=True)
    except (OSError, http.client.HTTPException, ValueError):
        raise SystemExit("Das Tool hat nicht rechtzeitig geantwortet. Eine Vorschau darfst du wiederholen, sie bucht nichts.")
    v = res.get("vorgang")
    if not isinstance(v, dict) or not re.match(r"^K-[1-9][0-9]*$", str(v.get("nr"))):
        raise SystemExit("Unerwartete Antwort des Tools. Mit kosten-stand nachsehen, bevor du etwas wiederholst.")
    return v


def _eur(x, waehrung: str = "EUR") -> str:
    text = f"{float(x):,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"{text} {'€' if waehrung == 'EUR' else waehrung}"


KOSTEN_FELDER = (("quote", "Betrag"), ("quote_on", "Belegdatum"), ("quote_vat_rate", "Steuersatz"), ("due_on", "Zahltag"),
                 ("label", "Bezeichnung"), ("amount_net", "Netto"), ("vat_rate", "Steuersatz"), ("cycle", "Rhythmus"), ("first_due", "erster Tag"),
                 ("end_date", "Ende"), ("note", "Notiz"), ("geschaetzt", "geschätzt"), ("category_id", "Kategorie"))


def _kosten_wert(feld: str, zeile: dict) -> str:
    x = zeile.get(feld)
    if x is None and feld == "quote" and zeile.get("estimate") is not None:
        return f"{_eur(zeile['estimate'])} (Schätzung)"
    if x is None:
        return "–"
    if feld == "quote":
        return _eur(x, zeile.get("quote_currency") or "EUR")
    if feld == "amount_net":
        return _eur(x)
    if feld in ("quote_vat_rate", "vat_rate"):
        return f"{float(x) * 100:g} %".replace(".", ",")
    if feld in ("quote_on", "due_on", "first_due", "end_date"):
        return _datum_text(x, voll=True) or str(x)
    if isinstance(x, bool):
        return "ja" if x else "nein"
    return "geändert" if feld == "category_id" else str(x)


MONATE = ("Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember")


def _kontostand_zeigen(k) -> None:
    """Kontostand am Monatsende vorher › nachher: die ersten drei Monate mit Unterschied und der letzte."""
    if not isinstance(k, dict):
        return
    monate = k.get("monate")
    if not isinstance(monate, list) or not monate:
        print(f"Kontostand: Wirkung gerade nicht zu berechnen ({k.get('grund') or 'ohne Grund'}).")
        return
    name = lambda m: f"{MONATE[int(m['monat'][5:7]) - 1]} {m['monat'][:4]}"
    anders = [m for m in monate if abs(m["nachher"] - m["vorher"]) >= 0.005]
    if not anders:
        print(f"Kontostand: keine Änderung bis Ende {name(monate[-1])}.")
        return
    print("Kontostand am Monatsende, alle Gesellschaften, gerechnet wie auf der Cashflow-Seite:")
    for m in anders[:3] + ([anders[-1]] if len(anders) > 3 else []):
        d = m["nachher"] - m["vorher"]
        print(f"   {name(m)}: {_eur(m['vorher'])} › {_eur(m['nachher'])} ({_eur(abs(d))} {'mehr' if d > 0 else 'weniger'})")


def _kosten_zeigen(v: dict) -> None:
    for z in v.get("zeilen") or []:
        alt, setzen = z.get("alt") or {}, z.get("setzen") or {}
        was = z.get("was") or z.get("titel")
        if z.get("aktion") == "unveraendert":
            print(f"{z.get('zeile')}. {was}: steht schon so")
            continue
        if z.get("aktion") == "loeschen":
            print(f"{z.get('zeile')}. {was}: wird wieder entfernt")
            continue
        neu = {**alt, **setzen}
        print(f"{z.get('zeile')}. {was}{': neu' if z.get('aktion') == 'neu' else ''}")
        teile = 0
        for feld, name in KOSTEN_FELDER:
            if feld not in setzen:
                continue
            if feld == "category_id":
                if alt.get(feld) == neu.get(feld):
                    continue
                kat = z.get("kategorie") or {}
                a, b = kat.get("alt") or "–", kat.get("neu") or "geändert"
            else:
                a, b = _kosten_wert(feld, alt), _kosten_wert(feld, neu)
            if a == b:
                continue
            teile += 1
            print(f"   {name}: {b}" if a == "–" else f"   {name}: {a} › {b}")
        if not teile:
            print("   nur Beleg oder Quelle geändert")
        if z.get("beleg"):
            print(f"   Beleg: {z['beleg']}")
        for h in z.get("hinweise") or []:
            print(f"   Hinweis: {h}")
    _kontostand_zeigen(v.get("kontostand"))
    if v.get("art") == "aendern":
        print(f"Für die Grenze von 15.000 € am Tag zählen {_eur(v.get('summe') or 0)} (Unterschiede, laufende Kosten aufs Jahr gerechnet).")


def cmd_kosten(args: list[str]) -> None:
    datei = _wert(args, "--datei")
    if not datei or args:
        _falsch("kosten braucht genau --datei <liste.json>.")
    try:
        with open(os.path.expanduser(datei), encoding="utf-8") as fh:
            daten = json.load(fh)
    except (OSError, ValueError) as e:
        raise SystemExit(f"Liste nicht lesbar: {e}")
    zeilen = daten.get("zeilen") if isinstance(daten, dict) else daten
    if not isinstance(zeilen, list):
        raise SystemExit("Die Datei braucht eine Liste oder {\"zeilen\": [...]}.")
    try:
        v = _kosten_call("", {"zeilen": zeilen})
    except SystemExit as e:
        raise SystemExit(KOSTEN_FEHLT if str(e.code) == "Tool antwortet 404." else f"Keine Vorschau: {e.code}")
    print(f"Vorschau {v['nr']}, nichts gebucht:")
    _kosten_zeigen(v)
    print(f"Zum Buchen schreibt die Person selbst in diesen Chat: Ja {v['nr']}   (gilt 24 Stunden)")


def _ja_aus_t3(nr: str, seit: str) -> dict:
    """Die Nachricht „Ja K-n“ einer Person aus diesem T3-Chat, nach der Vorschau. Alles Unklare bricht ab."""
    thread = os.environ.get("T3CODE_THREAD_ID")
    if not thread:
        raise SystemExit("Buchen geht nur in einem Chat in T3 auf dem Mac. Nur dort ist zu sehen, wer das Ja geschrieben hat.")
    ab = datetime.fromisoformat(seit.replace("Z", "+00:00"))
    muster = re.compile(r"\s*ja,?\s+" + re.escape(nr) + r"\s*[.!]?\s*", re.I)
    import sqlite3
    try:
        db = sqlite3.connect("file:" + urllib.parse.quote(T3_DB) + "?mode=ro", uri=True, timeout=5)
        try:
            zeilen = db.execute("select payload_json from orchestration_v2_projection_messages where role = 'user' and thread_id = ? order by created_at desc limit 200", (thread,)).fetchall()
        finally:
            db.close()
        for (roh,) in zeilen:
            m = json.loads(roh)
            # Fehlt eines dieser Felder, hat T3 sein Format geändert: ablehnen statt raten.
            wer, weg, text, am, mid = m["createdBy"], m["creationSource"], m["text"], m["createdAt"], m["id"]
            if wer != "user" or weg != "web" or m.get("senderThreadId") or m.get("scheduledTaskId"):
                continue
            if muster.fullmatch(text) and datetime.fromisoformat(am.replace("Z", "+00:00")) > ab:
                return {"nachricht": mid, "text": text.strip(), "am": am}
    except (sqlite3.Error, KeyError, TypeError, AttributeError, ValueError) as e:
        raise SystemExit(f"Nicht gebucht: Die Nachrichten in T3 sind nicht lesbar ({type(e).__name__}). Ohne geprüftes Ja bucht der Befehl nicht.")
    raise SystemExit(f"Nicht gebucht: In diesem Chat hat noch keine Person „Ja {nr}“ geschrieben (die ganze Nachricht, nach der Vorschau). Nachrichten anderer Agenten zählen nicht.")


def _kosten_nr(args: list[str], was: str) -> str:
    nr = _ref(args, was, "K-12").upper()
    if not re.match(r"^K-[1-9][0-9]*$", nr):
        _falsch(f"„{nr}“ ist kein Vorgang, z. B. K-12.")
    return nr


def cmd_kosten_stand(args: list[str]) -> None:
    v = _kosten_call("/" + _kosten_nr(args, "kosten-stand") + "?kontostand=1", method="GET")
    mit = f", zurückgenommen mit {v['zurueckgenommen_mit']}" if v.get("zurueckgenommen_mit") else ""
    print(f"{v['nr']}: {'Rücknahme von ' + str(v.get('zurueck_zu')) + ', ' if v.get('art') == 'zurueck' else ''}{v.get('stand')}{mit}")
    _kosten_zeigen(v)


def cmd_kosten_buchen(args: list[str]) -> None:
    nr = _kosten_nr(args, "kosten-buchen")
    v = _kosten_call(f"/{nr}", method="GET")
    if v.get("stand") == "gebucht":
        print(f"{nr} ist schon gebucht.")
        return
    ja = _ja_aus_t3(nr, str(v.get("erstellt_am")))
    try:
        v = _kosten_call(f"/{nr}", {"aktion": "buchen", "ja": ja})
    except SystemExit as e:
        raise SystemExit(f"Nicht bestätigt: {e.code}\nStand prüfen mit: kosten-stand {nr}")
    if v.get("stand") != "gebucht":
        raise SystemExit(f"{nr} steht auf „{v.get('stand')}“, nicht gebucht.")
    if v.get("wiederholt"):
        print(f"{nr} war schon gebucht, nichts doppelt.")
        return
    print(f"Gebucht: {nr}" + (f" (Rücknahme von {v['zurueck_zu']})." if v.get("art") == "zurueck" else f". Zurücknehmen mit: kosten-zurueck {nr}"))
    _kosten_zeigen(v)


def cmd_kosten_zurueck(args: list[str]) -> None:
    nr = _kosten_nr(args, "kosten-zurueck")
    v = _kosten_call(f"/{nr}", {"aktion": "zurueck"})
    print(f"Vorschau {v['nr']}, nimmt {nr} zurück, nichts gebucht:")
    _kosten_zeigen(v)
    print(f"Zum Buchen schreibt die Person selbst in diesen Chat: Ja {v['nr']}")


KOSTEN_BEFEHLE = {"kosten": cmd_kosten, "kosten-buchen": cmd_kosten_buchen, "kosten-zurueck": cmd_kosten_zurueck, "kosten-stand": cmd_kosten_stand}


# ---------------------------------------------------------------- Journal: Betriebs-Journal (Spec betriebs-journal.md, 29.10.2026)

JOURNAL = "/api/brain-read/journal"
JOURNAL_ARTEN = ("ereignis", "entscheidung", "zusage", "uebergabe")  # freigabe schreibt nur eine Tür, nie der Befehl
JOURNAL_LESE_ARTEN = JOURNAL_ARTEN + ("freigabe", "fakten", "station", "termin", "bewegung", "abholung", "bestellung", "einsendung", "angebot", "feedback")
JOURNAL_BEREICHE = ("supply_chain", "sales", "finanzen", "team", "allgemein", "privat")  # wie im Tool (konto-rechte.ts)
JOURNAL_REF_ARTEN = ("bestellung", "aufgabe", "einsendung", "sendung", "mail", "journal", "sonstiges")
JOURNAL_TEXT_MIN, JOURNAL_TEXT_MAX = 10, 1000
JOURNAL_FEHLT = "Das Journal gibt es im Tool noch nicht (Route fehlt). Bis dahin nichts eintragen; Übergaben wie bisher."


def _zeit_kurz(wert: str | None) -> str:
    """ISO-Zeitpunkt → `29.10. 14:12` (Berlin)."""
    t = _zeitpunkt(wert) or "?"
    m = re.match(r"^(\d{2}\.\d{2}\.)\d{4}( \d{2}:\d{2})?$", t)
    return f"{m.group(1)}{m.group(2) or ''}" if m else t


def _journal_zeile(e: dict, detail: bool = False) -> str:
    """J-1234 · 29.10. 14:12 · Silver · uebergabe · Text · CB-460 · (Beleg) — Fakten ohne Nummer, mit ihrer Quelle als Art."""
    teile = [e["nr"]] if e.get("nr") else []
    teile.append((_zeitpunkt(e.get("passiertAm")) or "?") if detail else _zeit_kurz(e.get("passiertAm")))
    teile.append(e.get("von") or "?")
    art = e.get("art") or "?"
    if e.get("faelligAm"):
        art += f" bis {_datum_text(e['faelligAm'], voll=detail)}"
    teile.append(art)
    if detail and e.get("bereich"):
        teile.append(e["bereich"])
    teile.append(e.get("text") or "")
    if (detail or e.get("art") == "uebergabe") and e.get("ref"):
        teile.append(e["ref"])
    zeile = " · ".join(teile)
    if e.get("beleg") and (detail or (e.get("quelle") == "journal" and e.get("kanal") != "trigger")):
        zeile += f" · ({e['beleg']})"
    elif e.get("beleg") and e.get("kanal") == "schluessel":
        zeile += f" · (Beleg: {e['beleg']})"
    if detail and e.get("link"):
        zeile += f" · {e['link']}"
    return zeile


def _journal_call(pfad: str, body=None, method: str = "POST") -> dict:
    try:
        return call(pfad, body, method=method, timeout=TIMEOUT_LESEN, plain_errors=True, bei_404=None)
    except SystemExit as e:
        text = str(e.code)
        if text == "Tool antwortet 404.":
            raise SystemExit(JOURNAL_FEHLT)
        raise


def _journal_abfrage(args: list[str]) -> tuple[str, bool]:
    """Pfad und ausführliche Ausgabe. Bisherige Aufrufe behalten ihr Zeilenformat."""
    nr = _wert(args, "--nr")
    if nr is not None:
        _rest_leer(args)
        if not re.fullmatch(r"J-[1-9][0-9]{0,11}(,J-[1-9][0-9]{0,11}){0,19}", nr, re.I):
            _falsch("--nr erwartet eine bis 20 Journal-Nummern (J-123,J-124).")
        return JOURNAL + "/" + nr.upper(), True
    weiter = _wert(args, "--weiter")
    if weiter is not None:
        _rest_leer(args)
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,8192}", weiter):
            _falsch("--weiter erwartet eine unveränderte Seitenmarke.")
        return JOURNAL + "?" + urllib.parse.urlencode({"weiter": weiter}), True
    q = {}
    for feld in ("seit", "von", "ref", "limit", "suche", "projekt"):
        w = _wert(args, "--" + feld)
        if w is not None:
            if not w.strip():
                _falsch(f"--{feld} braucht einen Wert.")
            q[feld] = w.strip()
    if sum(feld in q for feld in ("suche", "ref", "projekt")) > 1:
        _falsch("Nur eines von --suche, --ref oder --projekt angeben.")
    if "suche" in q and not 2 <= len(q["suche"]) <= 100:
        _falsch("--suche erwartet 2 bis 100 Zeichen.")
    if len(q.get("projekt", "")) > 100:
        _falsch("--projekt erwartet eine Nummer oder einen Namen bis 100 Zeichen.")
    form = _wahl(_wert(args, "--form"), "--form", ("lage", "kurz", "voll"))
    if form:
        q["form"] = form
    if _schalter(args, "--mit-aufgaben"):
        q["mit_aufgaben"] = "1"
    art = _wahl(_wert(args, "--art"), "--art", JOURNAL_LESE_ARTEN)
    if art:
        q["art"] = art
    bereich = _wahl(_wert(args, "--bereich"), "--bereich", JOURNAL_BEREICHE)
    if bereich:
        q["bereich"] = bereich
    _rest_leer(args)
    if "limit" in q:
        _zahl(q["limit"], "--limit", 1, 200)
    if "seit" in q and not re.match(r"^(alles|\d{1,4}[dhDH]|\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:\d{2})?)?)$", q["seit"]):
        _falsch(f"--seit erwartet 2d, 12h, YYYY-MM-DD, einen Zeitpunkt oder alles, nicht „{q['seit']}“.")
    detail = bool({"form", "suche", "projekt", "mit_aufgaben"} & q.keys()) or q.get("seit") == "alles"
    return JOURNAL + ("?" + urllib.parse.urlencode(q) if q else ""), detail


def _journal_kurz(e: dict) -> str:
    # Die Kurzform kommt bereits in Berliner Ortszeit, ohne UTC-Offset.
    teile = [e.get("nr"), e["am"].replace("T", " "), e.get("von"), e["art"], e.get("ref"), e["text"]]
    if e.get("faellig"):
        teile.append("fällig " + e["faellig"])
    if e.get("mehr"):
        teile.append("gekürzt")
    return " · ".join(t for t in teile if t)


def cmd_journal(args: list[str]) -> None:
    """Ein Abruf pro Aufruf. Die Seitenmarke enthält bereits alle Filter."""
    pfad, detail = _journal_abfrage(args)
    res = _journal_call(pfad, method="GET")
    if isinstance(res.get("zeilen"), list):
        for satz in res.get("lage", []):
            print(satz)
        if not res["zeilen"] and not res.get("lage"):
            print("Keine Journal-Einträge gefunden.")
        for e in res["zeilen"]:
            print(_journal_kurz(e))
    elif isinstance(res.get("eintraege"), list):
        eintraege = res["eintraege"]
        seit = (res.get("stand") or {}).get("seit")
        ab = _zeitpunkt(seit) if detail else _zeit_kurz(seit)
        print(f"Journal seit {ab}: {len(eintraege)} Einträge" if seit else f"Journal: {len(eintraege)} Einträge")
        for e in eintraege:
            print(_journal_zeile(e, detail))
        if res.get("fehlen"):
            print("Nicht verfügbar: " + ", ".join(res["fehlen"]))
    else:
        raise SystemExit("Unvollständige Antwort des Journals.")
    if res.get("hinweis"):
        print(res["hinweis"])
    if res.get("weiter"):
        print(f"Weitere Einträge mit --weiter {res['weiter']}")


def _journal_body(args: list[str], automatisch: bool = False) -> dict:
    """Gleiche Feldprüfung für manuelle und automatisch dokumentierte Vorgänge."""
    quelle = _wert(args, "--quelle") if automatisch else None
    art = _wert(args, "--art")
    text_roh = _wert(args, "--text")
    beleg_roh = _wert(args, "--beleg")
    ref = _wert(args, "--ref")
    ref_art = _wahl(_wert(args, "--ref-art"), "--ref-art", JOURNAL_REF_ARTEN)
    faellig = _wert(args, "--faellig")
    bereich = _wahl(_wert(args, "--bereich"), "--bereich", JOURNAL_BEREICHE)
    passiert = _wert(args, "--passiert")
    schluessel = _wert(args, "--schluessel")
    _rest_leer(args)
    if art is None or art.strip().lower() not in JOURNAL_ARTEN:
        _falsch("--art erwartet ereignis, entscheidung, zusage oder uebergabe (Freigaben schreibt nur eine Tür des Tools).")
    art = art.strip().lower()
    text = re.sub(r"\s*[\r\n]+\s*", " ", text_roh or "").strip()
    if not JOURNAL_TEXT_MIN <= len(text) <= JOURNAL_TEXT_MAX:
        _falsch(f"--text: ein bis zwei Sätze, was passiert ist ({JOURNAL_TEXT_MIN} bis {JOURNAL_TEXT_MAX} Zeichen). Ort und Beleg nennen, nicht den Inhalt kopieren.")
    if art == "ereignis" and re.match(r"^aufgabe\s+cb-?\d", text, re.IGNORECASE):
        _falsch("Aufgaben-Ereignisse schreibt das Tool selbst (Trigger). Für Zusatzinfo: aufgabe-aendern CB-123 --notiz \"…\".")
    beleg = _beleg(beleg_roh)
    if art == "uebergabe" and not (ref and re.match(r"^(cb-?)?\d+$", ref.strip(), re.IGNORECASE)):
        _falsch("Eine Übergabe zeigt auf die Aufgabe, die die Arbeit trägt: erst aufgabe-neu (für Max „Mac: …“), dann --ref CB-123. Offenes lebt nur in Aufgaben.")
    if art == "zusage" and not faellig:
        _falsch("Eine Zusage braucht --faellig YYYY-MM-DD: bis wann sie gilt.")
    if faellig is not None:
        _tag_param(faellig, "--faellig")
    if passiert is not None and not re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$", passiert.strip()):
        _falsch(f"--passiert erwartet YYYY-MM-DDTHH:MM (Berliner Zeit), nicht „{passiert}“.")
    if ref is not None and (not ref.strip() or re.search(r"\s", ref.strip()) or len(ref.strip()) > 100):
        _falsch("--ref ist eine Nummer ohne Leerzeichen (PO-032, CB-123, IN-2026-0039, J-12, Thread-ID).")
    if ref_art and not ref:
        _falsch("--ref-art geht nur zusammen mit --ref.")
    if schluessel is not None and not re.match(r"^[A-Za-z0-9._:-]{8,100}$", schluessel):
        _falsch("--schluessel: 8 bis 100 Zeichen aus Buchstaben, Ziffern, Punkt, Unterstrich, Doppelpunkt, Bindestrich.")
    if automatisch:
        if not bereich or bereich == "privat" or any(v is not None for v in (ref_art, passiert, schluessel)):
            _falsch("Automatisch nur mit Geschäftsbereich, ohne --ref-art, --passiert und --schluessel.")
        if quelle is not None and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:-]{2,159}", quelle):
            _falsch("--quelle braucht die stabile Vorgangs-ID ohne Leerzeichen.")
        if art == "ereignis" and not quelle:
            _falsch("Ein automatisches Ereignis braucht eine eindeutige --quelle.")
        if any(re.search(r"cbw_|bearer\s|github_pat_|ghp_", v, re.I) for v in (text, beleg, ref or "", quelle or "")):
            _falsch("Keine Zugangsdaten ins Journal übernehmen.")
        if quelle:
            schluessel = _idempotenz({"tuer": "journal-auto", "art": art, "quelle": quelle})
    body = {"art": art, "text": text, "beleg": beleg}
    for feld, wert in (("ref", ref and ref.strip()), ("ref_art", ref_art), ("faellig_am", faellig), ("bereich", bereich), ("passiert_am", passiert and passiert.strip())):
        if wert:
            body[feld] = wert
    # Schlüssel aus dem Inhalt und dem Berliner Tag: derselbe Befehl am selben Tag ist dieselbe Zeile.
    body["idempotenz_schluessel"] = schluessel or _idempotenz({"tuer": "journal", "tag": _heute_berlin(), **body})
    return body


def cmd_journal_neu(args: list[str]) -> None:
    """Eine Zeile ins Journal (POST /journal). Kein Vorschau-Schritt: eine Journal-Zeile bucht nichts."""
    body = _journal_body(args)
    unklar = "Keine Bestätigung erhalten. Vor erneutem Eintragen das Journal prüfen."
    try:
        res = _journal_call(JOURNAL, body)
    except (OSError, http.client.HTTPException, ValueError):
        raise SystemExit(unklar)
    except SystemExit as e:
        if str(e.code) == JOURNAL_FEHLT:
            raise
        if str(e.code).startswith("Tool nicht erreichbar") or getattr(e, "status", None) in (500, 502, 504):
            raise SystemExit(f"{unklar} {e.code}")
        raise SystemExit(f"Nicht eingetragen: {e.code}")
    e = res.get("eintrag") if isinstance(res, dict) else None
    if not isinstance(e, dict) or not e.get("nr"):
        raise SystemExit(unklar)
    print(("Schon eingetragen (gleicher Befehl): " if res.get("wiederholt") else "Eingetragen: ") + _journal_zeile(e))
    if e.get("link") and e.get("quelle") == "journal":
        print(f"Link (Journal-Seite folgt): {e['link']}")


def _journal_ablage(key: str):
    """Eine lokale Warteschlange je Zugang. Kein Schlüssel und keine Geschäftsdaten im Git-Ordner."""
    import hashlib, sqlite3
    ordner = os.path.join(HOME, "journal-versand")
    os.makedirs(ordner, mode=0o700, exist_ok=True)
    if os.path.islink(ordner) or os.stat(ordner).st_mode & 0o077:
        raise SystemExit("Das lokale Journal-Verzeichnis muss privat sein (0700).")
    name = hashlib.sha256(("journal-versand:" + key).encode()).hexdigest()
    db = sqlite3.connect(os.path.join(ordner, name + ".sqlite3"), timeout=3)
    db.execute("pragma secure_delete=on")
    db.execute("""create table if not exists versand(
        id text primary key, inhalt text not null, daten text, nr text, erstellt integer not null,
        ab integer not null, versuche integer not null default 0)""")
    db.execute("create index if not exists faellig on versand(ab) where daten is not null")
    db.execute("create index if not exists erledigt on versand(erstellt) where daten is null")
    return db


def _journal_vormerken(db, body: dict) -> str:
    """Vor dem Netzaufruf speichern. Auch parallele Aufrufe behalten die erste Ereigniszeit."""
    jetzt = _jetzt()
    zeit = int(jetzt.timestamp())
    ident = body["idempotenz_schluessel"]
    inhalt = _idempotenz(body)
    with db:
        db.execute("delete from versand where daten is null and erstellt < ?", (zeit - 14 * 86400,))
        alt = db.execute("select inhalt from versand where id=?", (ident,)).fetchone()
        if alt and alt[0] != inhalt:
            raise SystemExit("Dieselbe Vorgangs-ID hat bereits einen anderen Inhalt. Journal prüfen.")
        if not alt:
            if db.execute("select count(*) from versand where daten is not null").fetchone()[0] >= 10000:
                raise SystemExit("Journal-Warteschlange voll. Nichts vorgemerkt. Zugang und journal-sync prüfen.")
            daten = dict(body, passiert_am=jetzt.isoformat(timespec="milliseconds"))
            db.execute("insert into versand(id,inhalt,daten,erstellt,ab) values(?,?,?,?,?)",
                       (ident, inhalt, json.dumps(daten, ensure_ascii=False), zeit, zeit))
    return ident


def _journal_naechster(db, bevorzugt: str | None):
    """Kurze Reservierung ohne Datenbanksperre während des HTTP-Aufrufs. Nach Abbruch wieder fällig."""
    zeit = int(_jetzt().timestamp())
    with db:
        db.execute("begin immediate")
        row = None
        if bevorzugt:
            row = db.execute("select id,daten,versuche from versand where id=? and daten is not null and ab<=?",
                             (bevorzugt, zeit)).fetchone()
        if not row:
            row = db.execute("select id,daten,versuche from versand where daten is not null and ab<=? order by ab limit 1",
                             (zeit,)).fetchone()
        if row:
            db.execute("update versand set ab=?,versuche=versuche+1 where id=?", (zeit + 60, row[0]))
        return row


def _journal_zustellen(db, key: str, bevorzugt: str | None) -> bool:
    # Am Arbeitsplatz bleibt die Laufzeit begrenzt. Kein Polling, kein Abruf der Historie.
    ende = time.monotonic() + 6
    for _ in range(5):
        rest = ende - time.monotonic()
        if rest < 0.5 or token() != key or tool_url() != DEFAULT_URL:
            break
        row = _journal_naechster(db, bevorzugt)
        if not row:
            break
        ident, daten, versuche = row
        nr, status = None, None
        try:
            res = call(JOURNAL, json.loads(daten), key=key, timeout=min(4, rest), plain_errors=True)
            e = res.get("eintrag") if isinstance(res, dict) else None
            if isinstance(e, dict) and re.fullmatch(r"J-[1-9][0-9]*", str(e.get("nr"))):
                nr = e["nr"]
        except SystemExit as exc:
            status = getattr(exc, "status", None)
        except (OSError, http.client.HTTPException, ValueError):
            pass
        with db:
            if nr:
                db.execute("update versand set nr=?,daten=null where id=?", (nr, ident))
            elif status and 400 <= status < 500 and status not in (408, 425, 429):
                # Endgültige Ablehnung: keine automatische Wiederholung oder Ablage von abgewiesenen Texten.
                db.execute("delete from versand where id=? and versuche=? and daten is not null", (ident, versuche + 1))
                print(f"Journal abgelehnt (HTTP {status}, Vorgang {ident[-10:]}). Bitte prüfen.", file=sys.stderr)
                return False
            else:
                ab = int(_jetzt().timestamp()) + min(900, 10 * 2 ** min(versuche, 7))
                db.execute("update versand set ab=? where id=? and versuche=? and daten is not null",
                           (ab, ident, versuche + 1))
        if not nr:
            break
    return True


def _journal_versand(body: dict | None) -> None:
    import sqlite3
    from contextlib import closing
    key = token()
    if not key or tool_url() != DEFAULT_URL:
        raise SystemExit("Journal-Automatik braucht den persönlichen Zugang zum Firmen-Tool.")
    try:
        with closing(_journal_ablage(key)) as db:
            ident = _journal_vormerken(db, body) if body else None
            ok = _journal_zustellen(db, key, ident)
            if ident:
                row = db.execute("select nr from versand where id=?", (ident,)).fetchone()
                if not row:
                    raise SystemExit("Kein Journaleintrag bestätigt.")
                if row[0]:
                    print("Journal bestätigt: " + row[0])
                else:
                    raise SystemExit(f"Journal lokal vorgemerkt (Vorgang {ident[-10:]}). Noch keine Bestätigung. Nicht erneut anlegen.")
            n = db.execute("select count(*) from versand where daten is not null").fetchone()[0]
            if n or not ident:
                print(f"Journal lokal ausstehend: {n}")
            if not ok or (not ident and n):
                raise SystemExit(1)
    except (sqlite3.Error, OSError):
        raise SystemExit("Lokaler Journalversand gestört. Speicherplatz und Zugriffsrechte prüfen.")


def cmd_journal_auto(args: list[str]) -> None:
    _journal_versand(_journal_body(args, automatisch=True))


def cmd_journal_sync(args: list[str]) -> None:
    _rest_leer(args)
    _journal_versand(None)


JOURNAL_BEFEHLE = {
    "journal": cmd_journal,
    "journal-neu": cmd_journal_neu,
    "journal-auto": cmd_journal_auto,
    "journal-sync": cmd_journal_sync,
}


# ---------------------------------------------------------------- Kontakt: Kontaktgeschichte vor jeder Mail (Bauplan Bots Phase 2, 04.11.2026)
# Das Tool ordnet zu und baut die Gmail-Suche (EINE Definition, kontakt-core.ts); Mails liest nur der Bot selbst.

KONTAKT = "/api/brain-read/kontakt"
KONTAKT_FEHLT = "Die Kontakt-Abfrage gibt es im Tool noch nicht (Route /api/brain-read/kontakt fehlt). Bis dahin die Mail-Suche selbst bauen: in:anywhere (from:@domain OR to:@domain)."
_ADRESSE_RE = re.compile(r"^[a-z0-9._%+-]{1,64}@[a-z0-9-]+(\.[a-z0-9-]+)+$")  # wie im Tool (kontakt-core.ts)
_DOMAIN_RE = re.compile(r"^@?(https?://)?(www\.)?[a-z0-9-]+(\.[a-z0-9-]+)+(/.*)?$")


def kontakt_param(eingabe: str) -> tuple[str, str]:
    """„pia@fillhub.de“ › adresse, „fillhub.de“/„@fillhub.de“/„https://fillhub.de“ › domain, sonst firma."""
    w = eingabe.strip()
    k = re.sub(r"^mailto:", "", w.lower())
    if _ADRESSE_RE.match(k):
        return "adresse", k
    if " " not in k and _DOMAIN_RE.match(k):
        return "domain", k
    return "firma", w


def _kontakt_text(r: dict) -> None:
    zu = r.get("zuordnung") or []
    if zu:
        for z in zu:
            name = z.get("name") or "?"
            extra = ", ".join(x for x in (z.get("rechtlicher_name"), z.get("rolle"), z.get("land")) if x)
            kopf = "Bekannt im Tool" if r.get("bekannt_im_tool") else "Zugeordnet (unsicher)"
            print(f"{kopf}: {name}" + (f" ({extra})" if extra else "") + f" · über {z.get('ueber')} · {z.get('link')}")
    else:
        print("Im Tool unbekannt (kein Lieferant oder Partner passt).")
    if zu and not r.get("bekannt_im_tool"):
        print("Achtung: nur über den Namen zugeordnet, unsicher. Die Mail-Suche entscheidet.")
    print(r.get("anrede") or "")
    print(f"Mail-Suche (mit der eigenen Gmail-Verbindung ausführen): {r.get('mail_suche')}")
    ks = r.get("kontakte") or []
    if ks:
        print("Kontakte: " + "; ".join(f"{k.get('name') or '?'} <{k.get('email') or 'keine Mail'}>" + (f" ({k['kanal']})" if k.get("kanal") else "") for k in ks))
    offen = r.get("offen") or {}
    for b in offen.get("bestellungen") or []:
        print(f"  Offen: {b['po']} · {b.get('produkt')} · {b.get('status')}" + (f" · ETA {_datum_text(b['eta'])}" if b.get("eta") else "") + (f" · {b['als']}" if b.get("als") else ""))
    for s_ in offen.get("sendungen") or []:
        print(f"  Offen: {s_['nr']} · {s_.get('status')} · von {s_.get('von')}" + (f" · ETA {_datum_text(s_['eta'])}" if s_.get("eta") else ""))
    if offen.get("weitere"):
        print(f"  und {offen['weitere']} weitere offene")
    j = r.get("journal")
    if j is None:
        # null heißt kein Zugang oder Ladefehler; den Fehler nennt das Tool in `luecken` (unten ausgegeben).
        if not any(l.startswith("Journal gerade nicht ladbar") for l in r.get("luecken") or []):
            print("Journal: kein Zugang für dieses Konto.")
    elif j:
        print("Letzte Journal-Zeilen:")
        for e in j:
            print("  " + " · ".join(x for x in (e.get("nr"), _datum_text(e.get("am")), e.get("art"), e.get("text"), e.get("ref")) if x))
    if r.get("wiki"):
        print(f"Wiki: {r['wiki'].get('titel')} · {r['wiki'].get('link')}")
    for l in r.get("luecken") or []:
        print(f"Lücke: {l}")
    if r.get("hinweis"):
        print(r["hinweis"])


def cmd_kontakt(args: list[str]) -> None:
    """Kontaktgeschichte (GET /kontakt): vor jeder Mail an einen Kontakt, auch bei Serien je Empfänger."""
    als_json = _schalter(args, "--json")
    if len(args) != 1 or args[0].startswith("-"):
        _falsch("kontakt erwartet genau eine Angabe: Mail-Adresse, Domain oder Firmenname, z. B. kontakt pia@fillhub.de.")
    feld, wert = kontakt_param(args[0])
    r = call(f"{KONTAKT}?{urllib.parse.urlencode({feld: wert})}", method="GET", timeout=TIMEOUT_LESEN, plain_errors=True, bei_404=KONTAKT_FEHLT)
    if als_json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    _kontakt_text(r)


# ---------------------------------------------------------------- Kasse: Bruno-Kaffeekasse (Vertrag vertrag-kasse.md, 16.10.2026)
# Das Skript rechnet nichts: Beträge, Fälligkeit, Zinsen und wer was darf entscheidet das Tool (kasse-core.ts).
# Es liest keine Bilder und nimmt keine Dateien: Claude liest den Screenshot und übergibt nur Betrag, Datum, Empfänger.

KASSE = "/api/brain-read/kasse"
KASSE_FEHLT = "Die Kasse ist im Tool noch nicht da."
KASSE_MAX_CENT = 100_000  # wie im Tool (kasse-core.ts, MAX_CENT)
KASSE_EMPFAENGER_MAX = 80
KASSE_GRUND_MAX = 300
KASSE_NAME_MAX = 80
WOCHENTAG = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
AMPEL_TEXT = {"gruen": "grün", "gelb": "gelb", "rot": "rot"}


def _cent(wert: str | None) -> int:
    """„6,60“, „6.60“, „6,6“, „6“, „6,60 €“ → 660. Alles andere ist ein Bedienfehler vor jedem Netzaufruf."""
    if wert is None:
        _falsch("kasse-melden braucht --betrag, z. B. --betrag 6,60.")
    w = re.sub(r"\s+", "", wert).replace("€", "").replace("EUR", "")
    m = re.match(r"^(\d{1,6})(?:[,.](\d{1,2}))?$", w)
    if not m:
        _falsch(f"--betrag erwartet Euro wie 6,60, nicht „{wert}“.")
    cent = int(m.group(1)) * 100 + int((m.group(2) or "0").ljust(2, "0"))
    if not 1 <= cent <= KASSE_MAX_CENT:
        _falsch(f"--betrag muss zwischen 0,01 € und {KASSE_MAX_CENT // 100} € liegen, nicht „{wert}“.")
    return cent


def _kasse_text(wert: str | None, name: str, hoechstens: int, pflicht: bool = True) -> str | None:
    """Wie im Tool normalisiert (Leerraum zu einem Leerzeichen, außen getrimmt), gezählt in UTF-16-Einheiten wie JavaScript."""
    if wert is None:
        if pflicht:
            _falsch(f"{name} fehlt.")
        return None
    t = re.sub(r"\s+", " ", wert).strip()
    if not t:
        _falsch(f"{name} ist leer.")
    if len(t.encode("utf-16-le")) // 2 > hoechstens:
        _falsch(f"{name} darf höchstens {hoechstens} Zeichen lang sein.")
    return t


def _kasse_tag(wert: str | None, name: str, pflicht: bool = True) -> str | None:
    if wert is None:
        if pflicht:
            _falsch(f"{name} fehlt (YYYY-MM-DD).")
        return None
    return _tag_param(wert, name)


def _ct(c) -> str:
    """660 → „6,60 €“, 123456 → „1.234,56 €“ (ganze Cent, kein Gleitkomma)."""
    c = int(c or 0)
    vz, c = ("-" if c < 0 else ""), abs(c)
    return vz + f"{c // 100:,}".replace(",", ".") + f",{c % 100:02d} €"


def _wann(wert: str | None) -> str:
    """ISO-Zeitpunkt → „Di 20.10. 12:00“ (Europe/Berlin)."""
    if not wert:
        return "?"
    try:
        t = datetime.fromisoformat(wert.strip().replace("Z", "+00:00"))
    except ValueError:
        return wert
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    if BERLIN:
        t = t.astimezone(BERLIN)
    return f"{WOCHENTAG[t.weekday()]} {t:%d.%m.} {t:%H:%M}"


def _wtag(tag: str | None) -> str:
    """„2026-10-19“ → „Mo 19.10.“"""
    try:
        d = datetime.strptime(tag or "", "%Y-%m-%d")
    except ValueError:
        return tag or "?"
    return f"{WOCHENTAG[d.weekday()]} {d:%d.%m.}"


def _offen(stand: dict) -> int:
    """Was eine Meldung decken müsste: fällig (mit Zinsen) plus bald fällig. Dieselbe Zahl, gegen die das Tool die Abweichung misst."""
    return int(stand.get("faelligCent") or 0) + int(stand.get("baldCent") or 0)


def _posten_zeile(p: dict) -> str:
    n = len(p.get("aufgaben") or [])
    zins = int(p.get("wertCent") or 0) - int(p.get("sollCent") or 0)
    teile = [_wtag(p.get("tag")), f"{n} Aufgabe{'' if n == 1 else 'n'} × {p.get('satz')} € = {_ct(p.get('sollCent'))}" + (f" + {_ct(zins)} Zinsen" if zins > 0 else "")]
    status = p.get("status")
    if status == "erlassen":
        e = p.get("erlass") or {}
        teile.append("erlassen" + (f" („{e['grund']}“)" if e.get("grund") else ""))
    elif status == "bald":
        teile.append(f"fällig {_wann(p.get('faelligAb'))}")
    elif status == "faellig":
        teile.append(f"offen {_ct(p.get('restCent'))}, fällig seit {_wann(p.get('faelligAb'))}")
    elif status == "gemeldet":
        teile.append("gemeldet" + (f", offen {_ct(p.get('restCent'))}" if p.get("restCent") else ""))
    else:
        teile.append(status or "?")
    if p.get("vorlaeufig"):
        teile.append("vorläufig")
    return " · ".join(teile)


def _meldung_zeile(m: dict, mit_name: bool = False) -> str:
    teile = [f"Nr. {m.get('nr')}"]
    if mit_name:
        # Der Name kommt nur, wenn das Tool ihn mitliefert; sonst das Kürzel des Kontos (nie raten).
        teile.append(m.get("name") or m.get("zahlerName") or f"Konto {str(m.get('zahler') or '?')[:8]}")
    teile += [_ct(m.get("cent")), m.get("beleg") or "?"]
    status = m.get("status")
    if status == "offen":
        teile.append(f"offen, ohne Widerspruch bestätigt ab {_wann(m.get('bestaetigtAb'))}")
    elif status == "widersprochen":
        w = m.get("widerspruch") or {}
        teile.append("widersprochen" + (f": {w['grund']}" if w.get("grund") else ""))
    else:
        teile.append(status or "?")
    if mit_name and m.get("offenVorherCent") is not None and m.get("offenVorherCent") != m.get("cent"):
        teile.append(f"offen waren {_ct(m['offenVorherCent'])}")
    return " · ".join(teile)


def _stand_kurz(s: dict) -> str:
    """Ein Satz nach einer Buchung: offen jetzt, Erinnerung an oder aus."""
    f = int(s.get("faelligCent") or 0)
    text = f"Offen jetzt: {_ct(_offen(s))}"
    if f:
        text += f", davon fällig {_ct(f)}; Erinnerung läuft weiter"
        if s.get("naechste"):
            text += f", {_wann(s['naechste'].get('at'))} werden es {_ct(s['naechste'].get('cent'))}"
    else:
        text += ". Nichts fällig, Erinnerungen aus"
    return text + "."


def _kasse_call(body: dict | None) -> dict:
    if body is None:
        return call(KASSE, method="GET", plain_errors=True, bei_404=KASSE_FEHLT)
    return call(KASSE, body, plain_errors=True, bei_404=KASSE_FEHLT)


def cmd_kasse(args: list[str]) -> None:
    _rest_leer(args)
    res = _kasse_call(None)
    s = res.get("stand") or {}
    jetzt = datetime.now(BERLIN) if BERLIN else datetime.now()
    print(f"Kasse {s.get('name') or '?'} · Stand {WOCHENTAG[jetzt.weekday()]} {jetzt:%d.%m. %H:%M}")
    f = int(s.get("faelligCent") or 0)
    if f:
        seit = sorted(p.get("faelligAb") for p in s.get("posten") or [] if p.get("status") == "faellig" and p.get("faelligAb"))
        zins = int(s.get("davonZinsenCent") or 0)
        print(f"Fällig: {_ct(f)}" + (f" seit {_wann(seit[0])}" if seit else "") + (f" (davon {_ct(zins)} Zinsen)" if zins else ""))
    else:
        print("Fällig: nichts")
    if s.get("baldCent"):
        print(f"Noch nicht fällig: {_ct(s['baldCent'])} (je Tag erst bei seiner 12:00, ohne Zinsen)")
    print(f"Offen gesamt (fällig + bald): {_ct(_offen(s))}")
    h = s.get("heute")
    if h is None:
        print("Heute: Wochenende, zählt nicht")
    elif not h.get("cent"):
        print("Heute: 0,00 €")
    else:
        n = len(h.get("aufgaben") or [])
        print(f"Heute: {_ct(h['cent'])} ({n} Aufgabe{'' if n == 1 else 'n'} × {h.get('satz')} €, Ampel {AMPEL_TEXT.get(h.get('ampel'), h.get('ampel'))})")
    if s.get("naechste"):
        print(f"Ohne Meldung {_wann(s['naechste'].get('at'))}: {_ct(s['naechste'].get('cent'))}")
    if s.get("gemeldetCent"):
        print(f"Gemeldet, noch nicht bestätigt: {_ct(s['gemeldetCent'])}")
    if s.get("guthabenCent"):
        print(f"Guthaben: {_ct(s['guthabenCent'])} (wird auf die nächsten Tage angerechnet)")
    print(f"Seit Start insgesamt: {_ct(s.get('gesamtCent'))}")
    posten = [p for p in s.get("posten") or [] if p.get("sollCent") and p.get("status") != "bezahlt"]
    bezahlt = sum(1 for p in s.get("posten") or [] if p.get("sollCent") and p.get("status") == "bezahlt")
    if posten:
        print("Tage mit Betrag:")
        for p in posten:
            print("  " + _posten_zeile(p))
    if bezahlt:
        print(f"Bezahlt: {bezahlt} Tag{'' if bezahlt == 1 else 'e'}")
    meldungen = s.get("meldungen") or []
    if meldungen:
        zeigen = [m for m in meldungen if m.get("status") != "bestaetigt"] + [m for m in meldungen if m.get("status") == "bestaetigt"][-5:]
        print("Meldungen:")
        for m in sorted(zeigen, key=lambda x: x.get("nr") or 0):
            print("  " + _meldung_zeile(m))
    pruefen = res.get("zuPruefen") or []
    if pruefen:
        print("Zu prüfen (du bist Kassenwart; ohne Widerspruch gilt jede Meldung ab der genannten Zeit):")
        for m in pruefen:
            print("  " + _meldung_zeile(m, mit_name=True))


def cmd_kasse_melden(args: list[str]) -> None:
    cent = _cent(_wert(args, "--betrag"))
    datum = _kasse_tag(_wert(args, "--datum"), "--datum")
    empfaenger = _kasse_text(_wert(args, "--empfaenger"), "--empfaenger", KASSE_EMPFAENGER_MAX)
    fuer = _kasse_text(_wert(args, "--fuer"), "--fuer", KASSE_NAME_MAX, pflicht=False)
    _rest_leer(args)
    body = {"aktion": "melden", "cent": cent, "datum": datum, "empfaenger": empfaenger}
    if fuer is not None:  # nur gesetzte Felder: das Tool lehnt unbekannte und leere ab
        body["fuer"] = fuer
    res = _kasse_call(body)
    if res.get("schonGebucht"):
        print(f"Schon gemeldet (Nr. {res['schonGebucht']}), nichts doppelt gebucht. " + _stand_kurz(res.get("stand") or {}))
        return
    g = (res.get("gebucht") or [{}])[0]
    z = res.get("zahler") or res.get("stand") or {}
    m = next((x for x in z.get("meldungen") or [] if x.get("nr") == g.get("nr")), {})
    if g.get("von") and g.get("von") != g.get("zahler"):
        print(f"Für {z.get('name') or '?'} gemeldet (Nr. {g.get('nr')}): {_ct(g.get('cent'))}, sofort bestätigt (vom Kassenwart).")
    else:
        print(f"Gemeldet (Nr. {g.get('nr')}): {_ct(g.get('cent'))}, „{g.get('beleg') or '?'}“. "
              f"Der Kassenwart kann bis {_wann(m.get('bestaetigtAb'))} widersprechen, sonst gilt es.")
    ab = res.get("abweichungCent")  # gegen offen gesamt (fällig + noch nicht fällig), wie das Tool rechnet
    if ab and ab > 0:
        print(f"Abweichung: {_ct(ab)} mehr als offen war; das wird Guthaben für die nächsten Tage.")
    elif ab and z.get("faelligCent"):
        print(f"Abweichung: {_ct(z['faelligCent'])} vom Fälligen bleiben offen; Erinnerung und Zinsen laufen darauf weiter.")
    elif ab:
        print(f"Fälliges ist gedeckt; {_ct(-ab)} für noch nicht fällige Tage bleiben offen (je Tag ab seiner 12:00).")
    print(_stand_kurz(z))


def cmd_kasse_widersprechen(args: list[str]) -> None:
    nr = _zahl(_wert(args, "--meldung"), "--meldung", 1, 2_000_000_000)
    grund = _kasse_text(_wert(args, "--grund"), "--grund", KASSE_GRUND_MAX)
    _rest_leer(args)
    if nr is None:
        _falsch("kasse-widersprechen braucht --meldung <nr>.")
    res = _kasse_call({"aktion": "widersprechen", "meldung": nr, "grund": grund})
    z = res.get("zahler") or {}
    print(f"Widersprochen (Nr. {nr}), Grund „{grund}“. Steht im Verlauf.")
    print(f"{z.get('name') or 'Zahler'}: " + _stand_kurz(z))


def cmd_kasse_erlassen(args: list[str]) -> None:
    fuer = _kasse_text(_wert(args, "--fuer"), "--fuer", KASSE_NAME_MAX)
    tag = _kasse_tag(_wert(args, "--tag"), "--tag")
    bis = _kasse_tag(_wert(args, "--bis"), "--bis", pflicht=False)
    grund = _kasse_text(_wert(args, "--grund"), "--grund", KASSE_GRUND_MAX)
    _rest_leer(args)
    body = {"aktion": "erlassen", "fuer": fuer, "tag": tag, "grund": grund}
    if bis is not None:
        body["bis"] = bis
    res = _kasse_call(body)
    z = res.get("zahler") or {}
    soll = {p.get("tag"): p.get("sollCent") for p in z.get("posten") or []}
    tage = [b.get("tag") for b in res.get("gebucht") or [] if b.get("tag")]
    liste = ", ".join(f"{_wtag(t)} ({_ct(soll.get(t))})" for t in tage) or "?"
    print(f"Erlassen: {z.get('name') or fuer} {liste}, Grund „{grund}“. Steht im Verlauf.")
    print(_stand_kurz(z))


KASSE_BEFEHLE = {
    "kasse": cmd_kasse,
    "kasse-melden": cmd_kasse_melden,
    "kasse-widersprechen": cmd_kasse_widersprechen,
    "kasse-erlassen": cmd_kasse_erlassen,
}


# ---------------------------------------------------------------- Projekte: Projekt-Akte (Tool-Release 05.11.2026)
# Das Tool rechnet und prüft (docs/architecture/projekt-akte-kopf.md, projekt-akte-schritte.md). Das Skript prüft nur, was
# es zum Senden braucht; jede Ablehnung des Tools geht wörtlich hinaus, ohne Zusatz. Kein Rechte-Nachbau hier (konto-rechte.ts).

PROJEKTE_FEHLT = "Die Projekt-Akte gibt es im Tool noch nicht (Route /api/brain-read/projekte fehlt)."
SCHRITT_AKTIONEN = ("beginnen", "erledigen", "entfaellt", "wieder_offen", "problem", "loesen")
BEZUG_ARTEN = ("aufgabe", "bestellung", "einsendung", "produkt")
SCHLUESSEL_FORM = "--schluessel: 8 bis 100 Zeichen aus Buchstaben, Ziffern, Punkt, Unterstrich, Doppelpunkt, Bindestrich."
ZUSTAND_TEXT = {"startbar": "startbar", "blockiert": "blockiert", "laeuft": "läuft", "wartet": "wartet", "erledigt": "erledigt", "entfaellt": "trifft nicht zu"}
PROJEKT_HILFE = """Projekt-Akte schreiben (Tool-Türen projekt_bezug und projekt_schritte, 05.11.2026).

projekt-bezug <projekt> (--aufgabe CB-218 | --bestellung PO-032 | --einsendung IN-2026-0039 | --produkt <sku>)
              --beleg <satz> [--loesen] [--schluessel <id>] [--ausfuehren]
  Ordnet genau ein Objekt dem Projekt zu; --loesen nimmt die Zuordnung zurück. Produkte nur Personen.
projekt-schritte <projekt> --beleg <satz> [--schluessel <id>] [--ausfuehren] und genau eines von:
  --art <art> --titel <text> [--sku <sku>] [--schritt-schluessel <s>] [--hinweis <text>] [--braucht S-1,<s>]
                 ein Schritt anlegen oder verfeinern
  --liste <datei|-> JSON-Liste, höchstens 60: [{"art": "...", "titel": "...", "sku": "...", "schluessel": "...",
                 "hinweis": "...", "braucht_vorher": ["S-1"]}]; neue Art: "art": {"neu": {"schluessel": "...", "name": "...",
                 "zustaendigkeit": "...", "dokument": false}}
  --pflichtpunkte  nur fehlende Pflichtpunkte nachziehen (das Tool ergänzt sie bei jedem Anlegen selbst)
schritt-aktion S-412 --aktion <aktion> --beleg <satz> [--schluessel <id>] [--ausfuehren]
  beginnen        [--am]
  erledigen       [--am] [--fundort] [--freigabe-von --freigabe-beleg]    --beleg ist der Beleg des Schritts
  entfaellt       --grund [--am] [--freigabe-von --freigabe-beleg]        „trifft nicht zu“
  wieder_offen    --grund
  problem         --grund
  loesen
  --am: Zeitpunkt mit Zone, z. B. 2026-11-04T15:30:00+01:00, höchstens 14 Tage zurück. --freigabe-beleg: Mail-ID, J-n oder
  Slack-Link. Bots erledigen mit Freigabe einer zuständigen Person.
schritt-uebernehmen S-412 --fuer <name> [--frist YYYY-MM-DD] [--titel <text>] --beleg <satz> [--schluessel <id>] [--ausfuehren]
  Legt die Aufgabe für die Person an; der Schritt folgt ab dann der Aufgabe.

--beleg: 10 bis 500 Zeichen, woher die Information kommt, mit Link, wo es einen gibt. Ohne --ausfuehren nur Vorschau, nichts
geschrieben; mit --ausfuehren eintragen, nur nach Ja der Person. Der Idempotenz-Schlüssel kommt aus dem Inhalt: derselbe
Befehl bucht nicht doppelt, die Ausgabe sagt dann „Schon eingetragen“. Eine bewusst neue Buchung mit gleichem Inhalt (etwa
nach wieder_offen): neuer Beleg oder eigener --schluessel. Die Nummern einer Vorschau sind nicht endgültig."""


def _projekt_call(pfad: str, body=None, method: str = "GET") -> dict:
    try:
        return call(LESEN + pfad, body, method=method, timeout=TIMEOUT_LESEN, plain_errors=True)
    except SystemExit as e:
        if str(e.code) == "Tool antwortet 404.":  # Route fehlt; „Projekt … gibt es nicht“ kommt mit Text
            raise SystemExit(PROJEKTE_FEHLT)
        raise


def _projekt_ref(args: list[str], was: str) -> str:
    """P-n, Name, Namensanfang oder SKU; Namen dürfen Leerzeichen und Klammern tragen. Als Pfadteil kodiert."""
    if len(args) != 1 or args[0].startswith("--"):
        _falsch(f"{was} braucht genau ein Projekt, z. B. P-6." + (f" Unbekannt: {' '.join(args)}" if args else ""))
    ref = args[0].strip()
    if not ref.strip("."):  # „.“ und „..“ würde der Weg zum Tool als Pfad auflösen
        _falsch(f"„{args[0]}“ ist kein Projekt (P-n, Name oder SKU).")
    return urllib.parse.quote(ref, safe="")


def _schritt_nr(args: list[str], was: str) -> str:
    if len(args) != 1:
        _falsch(f"{was} braucht genau einen Schritt, z. B. S-412." + (f" Unbekannt: {' '.join(args)}" if args else ""))
    m = re.match(r"^(?:[sS]-?)?(\d{1,9})$", args[0].strip())
    if not m:
        _falsch(f"„{args[0]}“ ist kein Schritt (erwartet S-412).")
    return f"S-{m.group(1)}"


def _schluessel(wert: str | None) -> str | None:
    if wert is not None and not re.match(r"^[A-Za-z0-9._:-]{8,100}$", wert):
        _falsch(SCHLUESSEL_FORM)
    return wert


def _dran_text(w: dict | None) -> str:
    """„Maxi, Mats seit 21.08.“, „wartet auf Lüschow“ steht dahinter, wenn die Arbeit woanders liegt."""
    w = w or {}
    text = ", ".join(w.get("personen") or []) or "niemand"
    if w.get("wartetAuf"):
        text += f", wartet auf {w['wartetAuf']}"
    if w.get("seit"):
        text += f" seit {'etwa ' if w.get('seitUngenau') else ''}{_datum_text(w['seit'])}"
    return text


def _naechster_text(n: dict | None) -> str | None:
    if not n:
        return None
    return f"{n.get('text')} ({n.get('quelle')})" + (f", fällig {_datum_text(n['faellig'])}" if n.get("faellig") else "")


def _stand_text(st: dict | None) -> str:
    if not st:
        return "kein Stand"
    return f"{_datum_text(st.get('am'))}: {st.get('text')} ({st.get('quelle')})"


def _offen_text(p: dict) -> str:
    return "offen" if p.get("offen") else "abgeschlossen"


def _projekt_zeile(x: dict) -> str:
    """P-6 · Name · offen · Stand 05.11.: Text (J-410) · dran: Maxi, Mats · nächster Schritt: Text (S-148) · hängt."""
    p, z = x.get("projekt") or {}, x.get("zeile") or {}
    teile = [p.get("nr") or "?", p.get("name") or "?", _offen_text(p), "Stand " + _stand_text(z.get("stand")), "dran: " + _dran_text(z.get("werDran"))]
    if z.get("naechsterSchritt"):
        teile.append("nächster Schritt: " + _naechster_text(z["naechsterSchritt"]))
    if z.get("blocker"):
        teile.append(f"Blocker: {len(z['blocker'])}")
    if z.get("befunde"):
        teile.append(f"Befunde: {len(z['befunde'])}")
    if z.get("haengt"):
        teile.append("hängt")
    return " · ".join(teile)


def _befund_zeile(b: dict) -> str:
    teile = [b.get("art") or "?", b.get("ref") or "?", f"seit {_datum_text(b.get('seit'))}"]
    if b.get("projekte"):
        teile.append(", ".join(b["projekte"]))
    if b.get("besitzer"):
        teile.append(b["besitzer"])
    if b.get("naechsterSchritt"):
        teile.append(f"nächster Schritt: {b['naechsterSchritt']}")
    if b.get("link"):
        teile.append(b["link"])
    return " · ".join(teile)


def cmd_projekte(args: list[str]) -> None:
    """Alle Projekte des Kontos (GET /projekte?alle=1); --ausnahmen, --neu-seit und --ref sind die anderen Lesarten des Tools."""
    ausnahmen = _schalter(args, "--ausnahmen")
    neu_seit = _tag_param(_wert(args, "--neu-seit"), "--neu-seit")
    ref = _wert(args, "--ref")
    _rest_leer(args)
    if sum((ausnahmen, neu_seit is not None, ref is not None)) > 1:
        _falsch("Höchstens eines von --ausnahmen, --neu-seit, --ref.")
    if ref is not None:
        res = _projekt_call("/projekte?" + urllib.parse.urlencode({"ref": ref.strip()}))
        treffer = res.get("treffer") or []
        if not treffer:
            print(f"{ref.strip()} gehört zu keinem Projekt.")
        else:
            print(f"{ref.strip()} gehört zu ({len(treffer)}):")
            for t in treffer:
                print(f"  {t.get('projekt')} · {t.get('name')} · {'offen' if t.get('offen') else 'abgeschlossen'} · {t.get('art')} {t.get('ref')} · über {t.get('herkunft')}")
    elif ausnahmen or neu_seit is not None:
        res = _projekt_call("/projekte" + (f"?neu_seit={neu_seit}" if neu_seit else ""))
        befunde = res.get("befunde") or []
        titel = f"Neue Befunde seit {_datum_text(neu_seit, voll=True)}" if neu_seit else "Befunde"
        print(f"{titel} ({len(befunde)}):" if befunde else f"{titel}: keine.")
        for b in befunde:
            print("  " + _befund_zeile(b))
        z = res.get("zaehler") or {}
        print(f"Projekte: {_n(z.get('projekte'))}, offen {_n(z.get('offen'))}, hängen {_n(z.get('haengen'))}. Aufgaben ohne Projekt {_n(z.get('aufgabenOhneProjekt'))}, Journal ohne Bezug {_n(z.get('journalOhneBezug'))}.")
    else:
        res = _projekt_call("/projekte?alle=1")
        liste = res.get("projekte") or []
        print(f"Projekte ({len(liste)}):" if liste else "Keine Projekte sichtbar.")
        for x in liste:
            print("  " + _projekt_zeile(x))
    _stand(res)


def _schritt_block(s: dict) -> None:
    zaehler = ", ".join(f"{ZUSTAND_TEXT.get(k, k)} {_n(v)}" for k, v in (s.get("zaehler") or {}).items() if v)
    print(f"Schritte: {s.get('fortschritt')}" + (f" ({zaehler})" if zaehler else ""))
    if s.get("alle") is not None:
        for x in s["alle"]:
            teile = [x.get("nr") or "?", ZUSTAND_TEXT.get(x.get("zustand"), x.get("zustand") or "?"), x.get("titel") or "?"]
            if x.get("verantwortlich"):
                teile.append(", ".join(x["verantwortlich"]))
            if x.get("aufgabe"):
                teile.append(x["aufgabe"])
            if x.get("blockiertDurch"):
                teile.append("braucht " + ", ".join(str(b) for b in x["blockiertDurch"]))
            if x.get("pflicht"):
                teile.append("Pflicht")
            if x.get("dokument"):
                teile.append(f"Dokument {x['dokument'].get('stand')}")
            if x.get("schluessel"):
                teile.append(f"[{x['schluessel']}]")
            print("  " + " · ".join(teile))
    else:
        for x in s.get("dran") or []:
            teile = [x.get("nr") or "?", ZUSTAND_TEXT.get(x.get("zustand"), x.get("zustand") or "?"), x.get("titel") or "?"]
            if x.get("personen"):
                teile.append(", ".join(x["personen"]))
            if x.get("aufgabe"):
                teile.append(x["aufgabe"])
            if x.get("frist"):
                teile.append(f"Frist {_datum_text(x['frist'])}")
            if x.get("wartet_auf"):
                teile.append(f"wartet auf {x['wartet_auf']}")
            if x.get("seit"):
                teile.append(f"seit {_datum_text(x['seit'])}")
            if x.get("pflicht"):
                teile.append("Pflicht")
            print("  " + " · ".join(teile))
        if s.get("weitere"):
            print(f"  und {s['weitere']} weitere; alle mit --schritte-alle")
    if s.get("fehlende_pflichtpunkte"):
        print("Fehlende Pflichtpunkte:")
        for p in s["fehlende_pflichtpunkte"]:
            print(f"  {p.get('schluessel')} · {p.get('name')} · Quelle: {p.get('quelle')}")
    if s.get("dokumente_fehlen"):
        print(f"Dokumente fehlen: {_n(s['dokumente_fehlen'])}")


def cmd_projekt(args: list[str]) -> None:
    alle = _schalter(args, "--schritte-alle")
    ref = _projekt_ref(args, "projekt")
    res = _projekt_call(f"/projekte/{ref}" + ("?schritte=alle" if alle else ""))
    p, z = res.get("projekt") or {}, res.get("zeile") or {}
    print(f"{p.get('nr')} · {p.get('name')} · {_offen_text(p)}")
    _felder((
        ("Ziel", p.get("ziel")),
        ("Besitzer", p.get("besitzer")),
        ("Ziel bis", _datum_text(p.get("zielBis"), voll=True)),
        ("Ergebnis", p.get("ergebnis")),
        ("Letzter Stand", _stand_text(z.get("stand"))),
        ("Nächster Schritt", _naechster_text(z.get("naechsterSchritt"))),
        ("Wer dran", _dran_text(z.get("werDran"))),
        ("Hängt", "ja" if z.get("haengt") else None),
    ))
    for titel, liste, zeile in (
        ("Blocker", z.get("blocker"), lambda b: f"{b.get('ref')} · {b.get('text')}"),
        ("Befunde", z.get("befunde"), _befund_zeile),
        ("Hinweise", z.get("hinweise"), str),
    ):
        if liste:
            print(f"{titel}:")
            for x in liste:
                print("  " + zeile(x))
    if res.get("schritte"):
        _schritt_block(res["schritte"])
    else:
        print("Schritte: keine Angabe")
    weitere = res.get("weitere") or {}
    print("Bezüge:")
    bezuege = (
        ("Aufgaben", res.get("aufgaben"), str, "aufgaben"),
        ("Produkte", res.get("produkte"), lambda x: f"{x.get('sku') or 'ohne SKU'} · {x.get('name') or '?'}", "produkte"),
        ("Bestellungen", res.get("bestellungen"), lambda x: " · ".join(str(t) for t in (x.get("po"), x.get("status"), x.get("produkt"), f"Termin {_datum_text(x['termin'])}" if x.get("termin") else "ohne Termin", x.get("naechsterSchritt")) if t), "bestellungen"),
        ("Einsendungen", res.get("einsendungen"), lambda x: " · ".join(str(t) for t in (x.get("nr"), x.get("status"), f"ETA {_datum_text(x['eta'])}" if x.get("eta") else "ohne ETA", x.get("warnung")) if t), "einsendungen"),
        ("Journal", res.get("journal"), str, "journal"),
    )
    for titel, liste, zeile, feld in bezuege:
        mehr = f" (und {weitere[feld]} weitere)" if weitere.get(feld) else ""
        if liste:
            print(f"  {titel}{mehr}:")
            for x in liste:
                print("    " + zeile(x))
        else:
            print(f"  {titel}: keine")
    v = res.get("verweise") or {}
    voll = lambda w: tool_url() + w if w and w.startswith("/") else w
    _felder((("Journal", voll(v.get("journal"))), ("Wiki", voll(v.get("wiki"))), ("Drive", v.get("drive")), ("Link", f"{tool_url()}/projekte/{p.get('nr')}")))
    _stand(res)


def _buchen_kopf(a: dict, was: str, neu: str) -> None:
    """Erste Zeile jeder Buchung, in der Reihenfolge wiederholt › unverändert › Vorschau › gebucht."""
    if a.get("wiederholt"):
        am = _datum_text((a.get("gebuchtAm") or a.get("gebucht_am") or "")[:10], voll=True)
        print(f"Schon eingetragen (gleicher Befehl{', ' + am if am else ''}): {was}. Nichts neu geschrieben.")
    elif a.get("unveraendert"):
        print(f"Schon so, nichts zu ändern: {was}")
    elif a.get("vorschau"):
        print(f"Vorschau, nichts geschrieben: {was}")
    else:
        print(f"{neu}: {was}")


def _buchen_fuss(a: dict, beleg: str) -> None:
    print(f"Beleg: {beleg}")
    if a.get("journal"):
        print(f"Journal: {a['journal']}")
    if a.get("vorschau") and not a.get("wiederholt") and not a.get("unveraendert"):
        print("Zum Eintragen denselben Befehl mit --ausfuehren aufrufen, nur nach Ja der Person.")
    if a.get("link"):
        print(f"Link: {a['link']}")


def _hilfe(args: list[str]) -> bool:
    if "--help" in args or "-h" in args:
        print(PROJEKT_HILFE)
        return True
    return False


def cmd_projekt_bezug(args: list[str]) -> None:
    """Zuordnen (POST) oder lösen (DELETE) /projekte/<ref>/bezuege. Standard: Vorschau; --ausfuehren schreibt."""
    if _hilfe(args):
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    loesen = _schalter(args, "--loesen")
    beleg_roh = _wert(args, "--beleg")
    schluessel = _schluessel(_wert(args, "--schluessel"))
    ziele = {art: _wert(args, "--" + art) for art in BEZUG_ARTEN}
    ref = _projekt_ref(args, "projekt-bezug")
    gesetzt = [(art, z.strip()) for art, z in ziele.items() if z is not None]
    if len(gesetzt) != 1:
        _falsch("Genau eines von --aufgabe, --bestellung, --einsendung, --produkt angeben.")
    art, ziel = gesetzt[0]
    beleg = _beleg(beleg_roh)
    richtung = "loesen" if loesen else "setzen"
    body = {art: ziel, "beleg": beleg, "vorschau": not ausfuehren}
    if schluessel or ausfuehren:
        body["idempotenz_schluessel"] = schluessel or _idempotenz({"tuer": "projekt_bezug", "richtung": richtung, "projekt": urllib.parse.unquote(ref), art: ziel, "beleg": beleg})
    a = _projekt_call(f"/projekte/{ref}/bezuege", body, method="DELETE" if loesen else "POST").get("aenderung") or {}
    was = f"{a.get('art')} {a.get('ziel')} {'aus' if loesen else 'zu'} {a.get('projekt')}"
    _buchen_kopf(a, was, "Gelöst" if loesen else "Zugeordnet")
    _buchen_fuss(a, beleg)


def _schritte_aus_liste(pfad: str) -> list:
    try:
        roh = sys.stdin.read() if pfad == "-" else open(pfad, encoding="utf-8").read()
        liste = json.loads(roh)
    except OSError as e:
        _falsch(f"--liste: Datei nicht lesbar ({e.strerror}).")
    except ValueError as e:
        _falsch(f"--liste: kein gültiges JSON ({e}).")
    if not isinstance(liste, list):
        _falsch("--liste erwartet eine JSON-Liste von Schritten.")
    return liste


def _eintrag_text(x) -> str:
    """Einträge der Antwort sind je nach Liste S-n oder Objekt; Nummern und Schlüssel wörtlich."""
    if not isinstance(x, dict):
        return str(x)
    teile = [str(x[k]) for k in ("nr", "schluessel", "art") if x.get(k)]
    return " · ".join(t for i, t in enumerate(teile) if t not in teile[:i]) or json.dumps(x, ensure_ascii=False)


def cmd_projekt_schritte(args: list[str]) -> None:
    """Schritte anlegen und verfeinern (POST /projekte/<ref>/schritte). Standard: Vorschau; --ausfuehren schreibt."""
    if _hilfe(args):
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    nur_pflicht = _schalter(args, "--pflichtpunkte")
    beleg_roh = _wert(args, "--beleg")
    schluessel = _schluessel(_wert(args, "--schluessel"))
    liste_pfad = _wert(args, "--liste")
    art = _wert(args, "--art")
    titel = _wert(args, "--titel")
    sku = _wert(args, "--sku")
    eigener = _wert(args, "--schritt-schluessel")
    hinweis = _wert(args, "--hinweis")
    braucht = _wert(args, "--braucht")
    ref = _projekt_ref(args, "projekt-schritte")
    einzeln = any(x is not None for x in (art, titel, sku, eigener, hinweis, braucht))
    if sum((nur_pflicht, liste_pfad is not None, einzeln)) != 1:
        _falsch("Genau eines: --art mit --titel (ein Schritt), --liste oder --pflichtpunkte.")
    beleg = _beleg(beleg_roh)
    if nur_pflicht:
        schritte = []
    elif liste_pfad is not None:
        schritte = _schritte_aus_liste(liste_pfad)
    else:
        if art is None or titel is None:
            _falsch("Ein Schritt braucht --art und --titel (ein prüfbares Ergebnis).")
        s = {"art": art, "titel": titel}
        for feld, wert in (("sku", sku), ("schluessel", eigener), ("hinweis", hinweis)):
            if wert is not None:
                s[feld] = wert
        if braucht is not None:
            s["braucht_vorher"] = [b.strip() for b in braucht.split(",") if b.strip()]
        schritte = [s]
    body = {"schritte": schritte, "beleg": beleg, "vorschau": not ausfuehren}
    if schluessel or ausfuehren:
        # Mit dem Berliner Tag: das Anlegen ist im Tool selbst idempotent, und ein Lauf an einem späteren Tag soll neue Pflichtpunkte finden.
        body["idempotenz_schluessel"] = schluessel or _idempotenz({"tuer": "projekt_schritte", "was": "anlegen", "tag": _heute_berlin(), "projekt": urllib.parse.unquote(ref), "schritte": schritte, "beleg": beleg})
    a = _projekt_call(f"/projekte/{ref}/schritte", body, method="POST")
    angelegt, pflicht, geaendert, gleich, neu = (a.get(k) or [] for k in ("angelegt", "pflichtpunkte_ergaenzt", "geaendert", "unveraendert", "neue_arten"))
    was = f"{a.get('projekt')}: {len(angelegt)} neu, {len(geaendert)} geändert, {len(gleich)} unverändert"
    # Die Tür meldet hier kein Feld „unveraendert“ als Wahrheitswert: nichts Neues, nichts Geändertes heißt schon so.
    a = {**a, "unveraendert": not (angelegt or geaendert or neu)}
    _buchen_kopf(a, was, "Eingetragen")
    vorschau = a.get("vorschau") and not a.get("wiederholt")
    for x in angelegt:  # Vorschau: Nummern wurden zurückgerollt und gelten nicht
        print("  + " + _eintrag_text({k: v for k, v in x.items() if k != "nr"} if vorschau and isinstance(x, dict) else x))
    for x in geaendert:
        print("  ~ " + _eintrag_text(x))
    if pflicht:
        print("Pflichtpunkte ergänzt:")
        for x in pflicht:
            nr = "" if vorschau or not x.get("nr") else f"{x['nr']} · "
            print(f"  {nr}{x.get('art')} · Quelle: {x.get('quelle') or '–'}")
    if neu:
        print("Neue Arten: " + ", ".join(_eintrag_text(x) for x in neu))
    _buchen_fuss(a, beleg)


def cmd_schritt_aktion(args: list[str]) -> None:
    """Aktion an einem Schritt (POST /schritte/<S-n>). Standard: Vorschau; --ausfuehren schreibt."""
    if _hilfe(args):
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    aktion_roh = _wert(args, "--aktion")
    beleg_roh = _wert(args, "--beleg")
    schluessel = _schluessel(_wert(args, "--schluessel"))
    felder = {feld: _wert(args, opt) for opt, feld in (("--am", "am"), ("--grund", "grund"), ("--fundort", "fundort"), ("--freigabe-von", "freigabe_von"), ("--freigabe-beleg", "freigabe_beleg"))}
    nr = _schritt_nr(args, "schritt-aktion")
    if aktion_roh is None:
        _falsch("schritt-aktion braucht --aktion: " + ", ".join(SCHRITT_AKTIONEN) + ".")
    aktion = _wahl(aktion_roh.strip().replace("-", "_").replace("ä", "ae"), "--aktion", SCHRITT_AKTIONEN)
    beleg = _beleg(beleg_roh)
    inhalt = {"aktion": aktion, "beleg": beleg}
    inhalt.update({k: v for k, v in felder.items() if v is not None})
    body = {**inhalt, "vorschau": not ausfuehren}
    if schluessel or ausfuehren:
        body["idempotenz_schluessel"] = schluessel or _idempotenz({"tuer": "projekt_schritte", "was": "aktion", "schritt": nr, **inhalt})
    a = _projekt_call(f"/schritte/{nr}", body, method="POST")
    was = f"{a.get('nr')} ({a.get('projekt')}) · {a.get('aktion')}"
    _buchen_kopf(a, was, "Gebucht")
    vorher = ZUSTAND_TEXT.get(a.get("vorher"), a.get("vorher"))
    if a.get("zustand"):
        print(f"Zustand: {vorher} › {ZUSTAND_TEXT.get(a['zustand'], a['zustand'])}")
    elif vorher:
        print(f"Zustand jetzt: {vorher}")
    if a.get("gemacht_von"):
        print(f"Gemacht von: {a['gemacht_von']}")
    if a.get("dokument"):
        print(f"Dokument: {a['dokument']}")
    _buchen_fuss(a, beleg)


def cmd_schritt_uebernehmen(args: list[str]) -> None:
    """Schritt übernehmen (POST /aufgaben mit schritt): Aufgabe für die Person. Standard: Vorschau; --ausfuehren schreibt."""
    if _hilfe(args):
        return
    ausfuehren = _schalter(args, "--ausfuehren")
    fuer = _wert(args, "--fuer")
    frist = _tag_param(_wert(args, "--frist"), "--frist")
    titel = _wert(args, "--titel")
    beleg_roh = _wert(args, "--beleg")
    schluessel = _schluessel(_wert(args, "--schluessel"))
    nr = _schritt_nr(args, "schritt-uebernehmen")
    if fuer is None or not fuer.strip():
        _falsch("schritt-uebernehmen braucht --fuer <name>: die Person, die den Schritt übernimmt.")
    beleg = _beleg(beleg_roh)
    inhalt = {"schritt": nr, "fuer": fuer.strip(), "beleg": beleg}
    for feld, wert in (("frist", frist), ("titel", titel)):
        if wert is not None:
            inhalt[feld] = wert
    body = {**inhalt, "vorschau": not ausfuehren}
    if schluessel or ausfuehren:
        body["idempotenz_schluessel"] = schluessel or _idempotenz({"tuer": "projekt_schritte", "was": "uebernehmen", **inhalt})
    a = _projekt_call("/aufgaben", body, method="POST")
    s = a.get("schritt") or {}
    vorschau = a.get("vorschau") and not a.get("wiederholt")
    was = f"{s.get('nr')} an {fuer.strip()}" + ("" if vorschau or not a.get("aufgabe") else f" als {a['aufgabe']}")  # Vorschau: Nummer zurückgerollt
    if frist:
        was += f", Frist {_datum_text(frist, voll=True)}"
    _buchen_kopf(a, was, "Übernommen")
    if a.get("titel"):
        print(f"Titel: {a['titel']}")
    if s.get("zustand"):
        print(f"Zustand{' jetzt' if vorschau else ''}: {ZUSTAND_TEXT.get(s['zustand'], s['zustand'])}")
    _buchen_fuss(a, beleg)


PROJEKT_BEFEHLE = {
    "projekte": cmd_projekte,
    "projekt": cmd_projekt,
    "projekt-bezug": cmd_projekt_bezug,
    "projekt-schritte": cmd_projekt_schritte,
    "schritt-aktion": cmd_schritt_aktion,
    "schritt-uebernehmen": cmd_schritt_uebernehmen,
}


def main(argv: list[str]) -> None:
    global HILFE
    if len(argv) < 2:
        print(__doc__)
        return
    cmd, args = argv[1], argv[2:]
    if cmd == "setup" and args:
        cmd_setup(args[0], args[1] if len(args) > 1 else None)
    elif cmd == "ping":
        cmd_ping()
    elif cmd == "search" and args:
        cmd_search(args[0], int(args[1]) if len(args) > 1 else 5)
    elif cmd == "drop" and args:
        via = _pop_option(args, "--via")
        text = " ".join(args).strip()
        if text.startswith("-") or text.lower() in {"help", "hilfe", "?"}:
            # 14.09.: „/drop --help“ landete wortwörtlich in der Inbox. Optionen und Hilfe-Wörter sind kein Wissen.
            print("Nicht eingeworfen: Das sieht nach einer Option oder Hilfe-Anfrage aus.\n" + __doc__)
            raise SystemExit(2)
        cmd_drop(text, via)
    elif cmd == "drop-file" and args:
        started = _pop_option(args, "--started")
        scanned = _pop_option(args, "--scanned")
        cmd_drop_files(args, float(started) if started else None, int(scanned) if scanned else None)
    elif cmd == "aufgaben":
        cmd_aufgaben(args)
    elif cmd == "aufgabe":
        cmd_aufgabe(args)
    elif cmd == "aufgabe-neu":
        cmd_aufgabe_neu(args)
    elif cmd == "aufgabe-aendern":
        cmd_aufgabe_aendern(args)
    elif cmd == "erledigt":
        cmd_erledigt(args)
    elif cmd in WARE:
        HILFE = "Ware:"
        WARE[cmd](args)
    elif cmd in KOSTEN_BEFEHLE:
        HILFE = "Kosten:"
        KOSTEN_BEFEHLE[cmd](args)
    elif cmd in JOURNAL_BEFEHLE:
        HILFE = "Journal:"
        JOURNAL_BEFEHLE[cmd](args)
    elif cmd in PROJEKT_BEFEHLE:
        HILFE = "Projekte:"
        PROJEKT_BEFEHLE[cmd](args)
    elif cmd == "kontakt":
        HILFE = "Kontakt:"
        cmd_kontakt(args)
    elif cmd in KASSE_BEFEHLE:
        HILFE = "Kasse:"
        KASSE_BEFEHLE[cmd](args)
    else:
        print(__doc__)
        raise SystemExit(2)


if __name__ == "__main__":
    main(sys.argv)

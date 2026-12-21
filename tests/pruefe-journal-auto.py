"""Offline. Echte SQLite-Dateien und HTTP-Anfragen, nur der Transport ist ersetzt."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest.mock import patch


def laden(home):
    pfad = Path(__file__).resolve().parents[1] / "scripts" / "cbtool.py"
    spec = importlib.util.spec_from_file_location("cbtool", pfad)
    cb = importlib.util.module_from_spec(spec)
    with patch.dict(os.environ, {"HOME": str(home)}, clear=True):
        spec.loader.exec_module(cb)
    cb.tool_url = lambda: cb.DEFAULT_URL
    cb._jetzt = lambda: jetzt
    cb.HILFE = "Journal:"
    return cb


def transport(req, timeout):
    assert req.full_url == cb.DEFAULT_URL + "/api/brain-read/journal"
    assert req.get_method() == "POST" and 0 < timeout <= 4
    daten = json.loads(req.data)
    ident = (req.get_header("Authorization"), daten["idempotenz_schluessel"])
    with sperre:
        anfragen.append((ident, daten))
        if isinstance(fehler, int):
            raise urllib.error.HTTPError(req.full_url, fehler, "Test", {}, io.BytesIO(b"{}"))
        if fehler == "leer":
            return io.BytesIO(b"{}")
        # Die eindeutige Kombination aus Verfasser und Schlüssel gilt auch nach unklarer Antwort.
        alt, nr = journal.setdefault(ident, (daten, f"J-{len(journal)+1}"))
        assert alt == daten
        if fehler == "timeout":
            raise TimeoutError
    time.sleep(0.002)
    return io.BytesIO(json.dumps({"eintrag": {"nr": nr}}).encode())


def eintrag(i):
    return ["--art", "entscheidung", "--bereich", "team", "--quelle", f"fall:{i}",
            "--text", f"Die Lieferung {i} wird aufgeteilt.", "--beleg", "Sitzung vom 21.12.2026"]


def lauf(args, sync=False):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(out):
        try:
            cb.main(["cbtool.py", "journal-sync" if sync else "journal-auto", *args])
        except SystemExit as exc:
            return False, out.getvalue() + str(exc.code)
        return True, out.getvalue()


def gleichzeitig(n):
    zugang.kennung = "test-konto-" + str(n % 12)
    # Zwei Chats pro Konto melden denselben Vorgang. Ein Chat kann ihn gerade noch zustellen.
    try:
        cb.cmd_journal_auto(eintrag(n // 24))
    except SystemExit as exc:
        if "lokal vorgemerkt" not in str(exc):
            raise


jetzt = datetime(2026, 12, 21, 22, 59, 55, tzinfo=timezone.utc)
sperre, zugang = threading.Lock(), threading.local()
anfragen, journal = [], {}
with tempfile.TemporaryDirectory() as home, patch("urllib.request.urlopen", transport):
    cb = laden(home)
    cb.token = lambda: zugang.kennung
    zugang.kennung = "offline-konto"
    for args in (eintrag(1) + ["--schluessel", "gewaehlt"], eintrag(1) + ["--ref-art", "mail"],
                 eintrag(1) + ["--passiert", "2026-12-21T12:00"], eintrag(1)[:3] + ["privat"] + eintrag(1)[4:],
                 eintrag(1)[:-1] + ["Schlüssel cbw_test unzulässig"], ["--art", "ereignis"] + eintrag(1)[2:4] + eintrag(1)[6:]):
        assert not lauf(args)[0]
    assert not anfragen and not Path(cb.HOME).exists()
    fehler = "timeout"
    ok, out = lauf(eintrag(1))
    assert not ok and "lokal vorgemerkt" in out and len(journal) == 1
    assert not lauf([], sync=True)[0] and len(anfragen) == 1
    jetzt += timedelta(seconds=20)
    fehler = None
    zugang.kennung = "anderes-konto"
    assert lauf([], sync=True)[0] and len(anfragen) == 1
    zugang.kennung = "offline-konto"
    assert lauf([], sync=True)[0] and len(anfragen) == 2 and anfragen[0] == anfragen[1]
    assert "J-1" in lauf(eintrag(1))[1] and len(anfragen) == 2
    assert not lauf(eintrag(1)[:-1] + ["Anderer Inhalt im Beleg"])[0] and len(anfragen) == 2
    for path in Path(cb.HOME).rglob("*.sqlite3"):
        assert not path.parent.stat().st_mode & 0o077
        assert b"offline-konto" not in path.read_bytes() and b"Die Lieferung" not in path.read_bytes()
    for fehler in (400, 401, 403, 409):
        ok, out = lauf(eintrag(fehler))
        assert not ok and str(fehler) in out
        assert lauf([], sync=True)[0]
    for fehler in (429, 502, "leer"):
        assert "lokal vorgemerkt" in lauf(eintrag(fehler))[1]
    jetzt += timedelta(minutes=2)
    fehler = None
    assert "J-" in lauf(eintrag(9))[1] and len(journal) == 5
    with contextlib.closing(cb._journal_ablage(cb.token())) as db:
        # Prozess nach Reservierung abgebrochen. Nach Ablauf derselben Reservierung weiterarbeiten.
        for i in range(10, 17):
            cb._journal_vormerken(db, cb._journal_body(eintrag(i), True))
        assert cb._journal_naechster(db, None)
    assert not lauf([], sync=True)[0] and len(journal) == 10
    jetzt += timedelta(seconds=61)
    assert lauf([], sync=True)[0] and len(journal) == 12
    print("OK · Rechte, Kontowechsel, Abbruch, Konflikt, Tageswechsel, Pause und begrenztes Nachsenden")

    journal.clear()
    anfragen.clear()
    with ThreadPoolExecutor(max_workers=24) as pool, contextlib.redirect_stdout(io.StringIO()):
        list(pool.map(gleichzeitig, range(1200)))
    assert len(anfragen) == len(journal) == 600, (len(anfragen), len(journal))
    assert len({konto for konto, _ in journal}) == 12
    print("OK · 12 Konten, 24 parallele Aufrufer, 1.200 Meldungen, genau 600 Zustellungen")

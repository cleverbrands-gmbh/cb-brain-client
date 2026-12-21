"""Simulierter Suchausfall beim Abschied. Kein Netz oder echtes HOME."""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import tempfile
from unittest.mock import patch

with tempfile.TemporaryDirectory() as home:
    os.environ.update(HOME=home, CB_NO_AUTOUPDATE="1")
    state = Path(home, ".cb-brain")
    state.mkdir()
    (state / "tool-key").write_text("test")
    main = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "brain-context.py"))["main"]
    main.__globals__.update(im_cb_bereich=lambda cwd: True, begruessung=lambda: "", _kasse_faellig=lambda t: False,
                            lade_cbtool=lambda: (lambda: "test", lambda: "https://test.invalid"))
    prompt = json.dumps({"prompt": "Vielen Dank, das war es, fertig für heute!", "session_id": "test"})
    for first in (True, False):
        out = StringIO()
        with patch("urllib.request.urlopen", side_effect=TimeoutError()) as request, patch("sys.stdin", StringIO(prompt)), redirect_stdout(out):
            main()
        request.assert_called_once()
        for hint in ("/erledigt", "/offen"):
            assert (hint in out.getvalue()) == first, hint
print("OK: Beide Sitzungshinweise erscheinen bei Suchausfall genau einmal.")

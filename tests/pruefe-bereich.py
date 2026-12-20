#!/usr/bin/env python3
"""Prüfskript für die Grenze des Kontext-Hooks: außerhalb eines Ordners mit dem Abschnitt
„CleverBrands-Wiki“ geht nichts an die Firmensuche. Ohne Framework, ohne Netz, eigenes HOME.
Aufruf: /usr/bin/python3 tests/pruefe-bereich.py   (Exit 0 = alles grün)"""
import importlib.util, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, "scripts", "brain-context.py")
fehler = 0


def pruefe(name: str, ok: bool) -> None:
    global fehler
    print(("ok    " if ok else "FEHLER ") + name)
    fehler += 0 if ok else 1


tmp = os.path.realpath(tempfile.mkdtemp())
home = os.path.join(tmp, "home")
os.makedirs(os.path.join(home, ".cb-brain"))
os.environ.update(HOME=home, CB_NO_AUTOUPDATE="1")
for name in ("CLAUDE_CONFIG_DIR", "CB_HOOK_UEBERALL"):
    os.environ.pop(name, None)
spec = importlib.util.spec_from_file_location("brain_context", HOOK)
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)


def ordner(*teile, datei=None, text="## CleverBrands-Wiki\n\n- Regel\n"):
    pfad = os.path.join(tmp, *teile)
    os.makedirs(pfad, exist_ok=True)
    if datei:
        ziel = os.path.join(pfad, datei)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        with open(ziel, "w", encoding="utf-8") as fh:
            fh.write(text)
    return pfad


fremd = ordner("cleverclick", "projekt")
pruefe("fremder Ordner ohne Abschnitt: still", not bc.im_cb_bereich(fremd))
pruefe("Abschnitt in CLAUDE.md des Ordners", bc.im_cb_bereich(ordner("cb1", datei="CLAUDE.md")))
pruefe("Abschnitt in AGENTS.md", bc.im_cb_bereich(ordner("cb2", datei="AGENTS.md")))
pruefe("Abschnitt in .claude/CLAUDE.md", bc.im_cb_bereich(ordner("cb3", datei=os.path.join(".claude", "CLAUDE.md"))))
ordner("cb4", datei="CLAUDE.md")
pruefe("Unterordner erbt vom Ordner darüber", bc.im_cb_bereich(ordner("cb4", "a", "b")))
pruefe("Erwähnung im Fließtext zählt nicht", not bc.im_cb_bereich(
    ordner("cb5", datei="CLAUDE.md", text="Siehe Abschnitt ## CleverBrands-Wiki im anderen Repo\n")))
pruefe("ähnliche Überschrift zählt nicht", not bc.im_cb_bereich(
    ordner("cb6", datei="CLAUDE.md", text="## CleverBrands-Wikipedia\n")))
pruefe("fehlender Ordner: still", not bc.im_cb_bereich(os.path.join(tmp, "gibt", "es", "nicht")))

def repo(name, url, worktree=False):
    pfad = ordner(name)
    os.makedirs(os.path.join(pfad, ".git"), exist_ok=True)
    with open(os.path.join(pfad, ".git", "config"), "w") as fh:
        fh.write('[core]\n\tbare = false\n[remote "origin"]\n\turl = ' + url + "\n")
    if not worktree:
        return pfad
    wt = os.path.join(pfad, ".git", "worktrees", "w")
    os.makedirs(wt)
    with open(os.path.join(wt, "commondir"), "w") as fh:
        fh.write("../..\n")
    baum = ordner(name + "-baum")
    with open(os.path.join(baum, ".git"), "w") as fh:
        fh.write("gitdir: " + wt + "\n")
    return baum


pruefe("Repo des Firmenkontos (https) zählt ohne Abschnitt", bc.im_cb_bereich(repo("r1", "https://github.com/cleverbrands-gmbh/shop.git")))
pruefe("Repo des Firmenkontos (ssh) zählt", bc.im_cb_bereich(repo("r2", "git@github.com:CleverBrands-GmbH/shop.git")))
pruefe("Unterordner eines Firmen-Repos zählt", bc.im_cb_bereich(ordner("r1", "src", "a")))
pruefe("Worktree eines Firmen-Repos zählt", bc.im_cb_bereich(repo("r3", "https://github.com/cleverbrands-gmbh/shop.git", worktree=True)))
pruefe("fremdes Repo zählt nicht", not bc.im_cb_bereich(repo("r4", "https://github.com/anderefirma/cleverbrands-gmbh.git")))
pruefe("ähnlicher Kontoname zählt nicht", not bc.im_cb_bereich(repo("r5", "https://github.com/cleverbrands-gmbh-fake/x.git")))
pruefe("fremder Host mit github.com im Namen zählt nicht", not bc.im_cb_bereich(repo("r7", "https://notgithub.com/cleverbrands-gmbh/x.git")))
pruefe("github.com nur im Pfad zählt nicht", not bc.im_cb_bereich(repo("r8", "https://gitlab.example.com/mirror/github.com/cleverbrands-gmbh/x.git")))
pruefe("SSH-Alias github-cb zählt", bc.im_cb_bereich(repo("r9", "git@github-cb:cleverbrands-gmbh/x.git")))
pruefe("SSH mit fremdem Host zählt nicht", not bc.im_cb_bereich(repo("r10", "git@notgithub.com:cleverbrands-gmbh/x.git")))
r11 = repo("r11", "https://github.com/privat/meins.git")
with open(os.path.join(r11, ".git", "config"), "a") as fh:
    fh.write('[remote "upstream"]\n\turl = https://github.com/cleverbrands-gmbh/shop.git\n'
             '[submodule "x"]\n\turl = https://github.com/cleverbrands-gmbh/teil.git\n')
pruefe("privates Repo mit Firmen-Submodul und zweitem Remote zählt nicht", not bc.im_cb_bereich(r11))
pruefe("Überschrift mit kleinem b und BOM zählt", bc.im_cb_bereich(ordner("cb7", datei="CLAUDE.md", text="\ufeff## Cleverbrands-Wiki\n")))
# Benutzerordner: weder sein Name noch eine Regeldatei dort macht alles darunter zum Firmenordner.
heim2 = ordner("Users", "anna.cleverbrands")
os.environ["HOME"] = heim2
os.environ["CLAUDE_CONFIG_DIR"] = ordner("Users", "anna.cleverbrands", ".claude-privat")  # anderes Profil aktiv
ordner("Users", "anna.cleverbrands", datei=os.path.join(".claude", "CLAUDE.md"))
ordner("Users", "anna.cleverbrands", datei="CLAUDE.md")
pruefe("„cleverbrands“ im Namen des Benutzerordners zählt nicht", not bc.im_cb_bereich(ordner("Users", "anna.cleverbrands", "privat")))
pruefe("versteckter Profilordner mit „cleverbrands“ zählt nicht", not bc.im_cb_bereich(ordner("Users", "anna.cleverbrands", ".claude-cleverbrands", "x")))
pruefe("Benutzerordner selbst mit Abschnitt in ~/CLAUDE.md zählt", bc.im_cb_bereich(heim2))
with open(os.path.join(heim2, ".cb-brain-konten-test"), "wb") as fh:
    fh.write("x".encode("utf-16"))
pruefe("Firmenordner unter dem Benutzerordner zählt", bc.im_cb_bereich(ordner("Users", "anna.cleverbrands", "projects", "cleverbrands", "shop")))
os.environ["HOME"] = home
del os.environ["CLAUDE_CONFIG_DIR"]
with open(os.path.join(home, ".cb-brain", "konten"), "w") as fh:
    fh.write("# weitere Konten\nZusatzKonto\n")
pruefe("Konto aus ~/.cb-brain/konten zählt", bc.im_cb_bereich(repo("r6", "https://github.com/zusatzkonto/x.git")))
os.remove(os.path.join(home, ".cb-brain", "konten"))
pruefe("Ordnername mit „cleverbrands“ im Pfad zählt", bc.im_cb_bereich(ordner("CleverBrands-Exports", "a")))
os.environ["CB_HOOK_UEBERALL"] = "1"
pruefe("CB_HOOK_UEBERALL=1 stellt das alte Verhalten her", bc.im_cb_bereich(fremd))
del os.environ["CB_HOOK_UEBERALL"]
profil = ordner("profil", datei="CLAUDE.md")
os.environ["CLAUDE_CONFIG_DIR"] = profil
pruefe("Abschnitt im Claude-Profil gilt überall", bc.im_cb_bereich(fremd))
del os.environ["CLAUDE_CONFIG_DIR"]

# Ganzer Hook als Prozess: Ein Schlüssel liegt vor, die Tool-Adresse zeigt auf einen toten Port.
# Im fremden Ordner darf der Hook gar nicht erst versuchen zu senden und nur einmal den Hinweis zeigen.
with open(os.path.join(home, ".cb-brain", "tool-key"), "w") as fh:
    fh.write("cbw_" + "a" * 32)
with open(os.path.join(home, ".cb-brain", "tool-url"), "w") as fh:
    fh.write("http://127.0.0.1:9")
PROMPT = "Bitte fasse mir die vertraulichen Zahlen dieses anderen Kunden zusammen, danke."


def hook(cwd):
    env = {"HOME": home, "PATH": os.environ.get("PATH", ""), "CB_NO_AUTOUPDATE": "1"}
    r = subprocess.run([sys.executable, HOOK], input=json.dumps({"prompt": PROMPT, "cwd": cwd, "session_id": "s1"}),
                       capture_output=True, text=True, timeout=20, env=env, cwd=cwd)
    return r.returncode, r.stdout


rc, out = hook(fremd)
pruefe("fremder Ordner: Exit 0 und einmaliger Hinweis", rc == 0 and "bleibt das Plugin hier still" in out)
pruefe("fremder Ordner: kein Wiki-Kontext, keine anderen Hinweise", "brain-context" not in out and out.count("<cb-plugin>") == 1)
rc, out = hook(fremd)
pruefe("zweiter Aufruf im fremden Ordner: ganz still", rc == 0 and out == "")
rc, out = hook(ordner("cb1"))
pruefe("CleverBrands-Ordner: Hook arbeitet (Sitzungshinweis kommt)", rc == 0 and "<cb-plugin>" in out)

# Beweis, dass außerhalb nichts gesendet wird: urlopen ist im Modul ersetzt und darf nie laufen.
gesendet = []
bc.urllib.request.urlopen = lambda *a, **k: gesendet.append(a) or (_ for _ in ()).throw(OSError("aus"))
sys.stdin = __import__("io").StringIO(json.dumps({"prompt": PROMPT, "cwd": fremd, "session_id": "s2"}))
bc.main()
pruefe("fremder Ordner: kein einziger Netzaufruf", gesendet == [])
sys.stdin = __import__("io").StringIO(json.dumps({"prompt": PROMPT, "cwd": ordner("cb1"), "session_id": "s3"}))
bc.main()
pruefe("CleverBrands-Ordner: die Suche wird versucht", len(gesendet) >= 1)

print("\n" + ("ALLES GRÜN" if not fehler else f"{fehler} FEHLER"))
sys.exit(1 if fehler else 0)

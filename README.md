# cb-brain-client

Claude-Code-Plugin für das CleverBrands-Wiki. Spricht nur mit dem Tool (`company-interface`), kein GitHub-Konto, kein weiterer Login.

## Voraussetzung

Python 3.9 oder neuer, also alles, was macOS ab Werk mitbringt. Prüfen mit `python3 --version`. Wenn ein Befehl des Plugins mit einer Python-Meldung abbricht, hilft die Version im Fehlertext weiter; bis v0.1.6 brauchte das Plugin 3.10 und brach auf der macOS-Systemversion 3.9 ab (Issue #1).

## Einrichten (drei Schritte, aus dem Tool heraus)

1. Im Tool: Wiki › **Verbinden** › Schlüssel erzeugen.
2. Im Terminal, im Ordner deines Vaults:

   ```
   claude plugin marketplace add cleverbrands-gmbh/cb-brain-client && claude plugin install cb-brain-client@cleverbrands
   ```

3. In Claude Code: `/wiki-setup <schlüssel>`.

Danach: `/drop <Text>` wirft ins Wiki, `/wiki <Frage>` fragt es, `/wiki-extract` schlägt vor, was aus deinem Vault ins Wiki gehört. `/aufgaben` arbeitet die eigenen Aufgaben aus dem Tool ab, `/offen` legt am Ende einer Sitzung offene Punkte als Aufgaben an (nur nach Ja), `/ware` liest Bestellungen, Sendungen, Bestand, Bestellplanung und Absatz und verschiebt den bestätigten Termin einer PO (nur nach Ja), `/kasse` zeigt die Kaffeekasse und meldet Zahlungen, `/erledigt` trägt abgeschlossene Arbeit für die Bruno-Punkte ein (nur nach Ja), `/journal` zeigt, was im Betrieb passiert ist, und trägt Übergaben, Zusagen und Entscheidungen ein (nur nach Ja), `/kontakt` holt vor jeder Mail die Kontaktgeschichte, `/projekte` liest die Projekt-Akte und bucht Bezüge und Schritte (nur nach Ja). Jede Frage bekommt automatisch Wiki-Treffer als Kontext.

## Aufgaben (ab v0.2.0)

`/aufgaben` zeigt die eigenen Aufgaben aus dem Tool und arbeitet sie ab: „was steht an“, „CB-123“, „ist erledigt“, „verschieb auf Freitag“, „leg an: …“. Jede Änderung läuft unter dem Namen, dem der Schlüssel gehört. Ändert sich eine bestehende Frist, fragt Claude nach einem Satz Grund und übergibt ihn wörtlich (`aufgabe-aendern CB-123 --faellig YYYY-MM-DD --grund "…"`, Pflicht im Tool ab 19.10.2026, ab v0.5.0). Neue Aufgaben entstehen nur auf ausdrückliche Anweisung, Löschen geht nur im Tool. Derselbe Schlüssel wie fürs Wiki, keine weitere Einrichtung.

## Ergebnis beim Erledigen (ab v0.8.0)

Ab Mo 26.10.2026 wird im Tool keine Aufgabe ohne Ergebnis erledigt: ein Satz, was herauskam und wo es liegt, mit Link zum Beleg (PR, Mail, Drive), wo es einen gibt. `aufgabe-aendern CB-123 --erledigt --ergebnis "…"` und `erledigt --titel … --groesse … --ergebnis "…"`; ohne `--ergebnis` lehnt das Skript ab dem Stichtag selbst ab. Claude schlägt Satz und Link vor (den Link sucht es selbst, erfindet nie einen) und schreibt erst nach Ja. `aufgabe CB-123` und `aufgaben --status erledigt` zeigen das Ergebnis. Prüfskript: `/usr/bin/python3 tests/pruefe-ergebnis.py`. Braucht das Tool mit der Spalte `ergebnis` (company-interface PR #442).

## Erledigte Arbeit (ab v0.7.0)

Die Bruno-Punkte zählen seit 20.10.2026 jede erledigte Aufgabe nach Größe: klein 1, mittel 3, groß 5 (ohne Größe = mittel). Damit auch Arbeit zählt, die vorher keine Aufgabe war, schlägt Claude am Ende einer Antwort einen Eintrag vor, sobald ein Arbeitsschritt abgeschlossen ist: „**Erledigt:** <Titel> (<Größe>). Eintragen?“ Die Größe schätzt Claude (klein unter 1 Stunde, mittel etwa ein halber Tag, groß ab einem Tag). Eingetragen wird erst nach Ja, nur für die Person selbst und am heutigen Tag: `erledigt --titel "…" --groesse klein|mittel|gross [--notiz "…"]`. Gibt es schon eine offene Aufgabe dazu, setzt Claude diese erledigt (`aufgabe-aendern CB-123 --erledigt --groesse …`). `aufgabe-neu` und `aufgabe-aendern` kennen `--groesse`. Damit die Regel auch ankommt, wo der CLAUDE.md-Abschnitt älter ist, gibt der Kontext-Hook sie einmal je Sitzung als Hinweis mit (kein Netz; Stempel `~/.cb-brain/erledigt-regel`, Sitzungs-IDs mit Zeitpunkt, älter als sieben Tage fallen weg). Prüfskript: `/usr/bin/python3 tests/pruefe-erledigt.py`. Braucht das Tool mit der Spalte `groesse` (company-interface, Punkte nach Größe); davor lehnt es die Felder ab.

## Offene Punkte (ab v0.4.0)

`/offen` sammelt am Ende einer Sitzung, was dort offen geblieben ist (eigene Zusagen, nächste Schritte, Warten auf andere), prüft mit `aufgaben --suche` auf Dubletten und zeigt eine kurze Liste mit Titel, Person und Frist. Angelegt wird erst nach ausdrücklichem Ja; zu einer schon offenen Aufgabe schlägt es eine Notiz vor. Besteht ein Prompt nur aus einem Abschied („danke, das wars“, „Feierabend!“), erinnert der Kontext-Hook Claude einmal je Sitzung daran; ein Abschiedswort in einer Arbeitsanweisung („Schick das bis morgen an Mats“) zählt nicht. Stempel `~/.cb-brain/offen-angeboten`: eine Zeile je Sitzungs-ID mit Zeitpunkt, Einträge älter als sieben Tage fallen weg.

Prüfskripte (ohne Framework, ohne Netz, macOS-Python 3.9): `/usr/bin/python3 tests/pruefe-offen.py` und `/usr/bin/python3 tests/pruefe-grund.py` (Body von `aufgabe-aendern` mit und ohne `--grund`), `/usr/bin/python3 tests/pruefe-kasse.py` (Kasse), `/usr/bin/python3 tests/pruefe-journal.py` (Journal), `/usr/bin/python3 tests/pruefe-stand.py` (Kontextzeile mit Stand), `/usr/bin/python3 tests/pruefe-sendung-mengen.py` (Amazon-Mengen in `sendung`), `/usr/bin/python3 tests/pruefe-bestand-stand.py` (Stand des Amazon-Bestands in `bestand`).

## Kaffeekasse (ab v0.6.0)

`/kasse` zeigt den eigenen Stand der Bruno-Kaffeekasse (fällig mit Zinsen, noch nicht fällig, nächste 12:00) und meldet eine Zahlung: PayPal an info@cleverbrands.de (Firmenkonto, für alle, auch für Mats), Screenshot in Claude Code ziehen, „hab eingezahlt“. Claude liest Betrag, Datum und Empfänger selbst ab, nennt eine Abweichung zum Fälligen oder einen anderen Empfänger und meldet erst nach Ja (`kasse-melden --betrag 6,60 --datum YYYY-MM-DD --empfaenger "CleverBrands GmbH"`). Ins Tool geht nur diese eine Zeile; das Bild wird nie hochgeladen oder gespeichert, das Skript liest keine Bilder. Der Kassenwart (Mats, für Mats' Beträge Max) widerspricht (`kasse-widersprechen --meldung 41 --grund "…"`), erlässt Tage (`kasse-erlassen --fuer Jannes --tag YYYY-MM-DD --grund "…"`) oder meldet Barzahlungen für andere (`--fuer`). Wer was darf, entscheidet das Tool.

Der Kontext-Hook zeigt Mo bis Fr höchstens einmal je Stunde den Satz des Tools, wenn ab 12:00 etwas fällig ist oder ab 08:00 eine Meldung auf den Kassenwart wartet; nach der Meldung hört er auf. Er fragt höchstens alle 15 Minuten (Zeitlimit 1,5 s) und außerhalb von 08:00 bis 18:59 gar nicht. Stempel: `~/.cb-brain/kasse-hinweis`. Prüfskript: `/usr/bin/python3 tests/pruefe-kasse.py`.

## Ware (ab v0.3.0)

`/ware` liest aus dem Tool, was zur Ware gehört: Bestellungen und ihr Stand („Wo steht PO-049?“), Sendungen zu Amazon, Bestand je Produkt (FBA, Lager, unterwegs), die Bestellplanung und den Absatz auf Amazon und in den Shops. Dazu Deals, Coupons und Preisaktionen bei Amazon (`aktionen`), sobald das Tool sie für das Konto freigibt. Dieselben Zahlen wie im Tool. Schreiben kann `/ware` viererlei, alles nur nach Ja der Person: den bestätigten Termin einer offenen PO verschieben (`bestellung-eta`, mit Grund; der Eintrag steht im Verlauf der PO, markiert „über cbtool“), einen Meilenstein oder Wareneingang melden (`bestellung-meilenstein`, mit Beleg), eine Einsendung als abgeholt oder eingebucht melden (`einsendung-status`, mit Beleg und Grund) und die Abholung einer Direktlieferung erfassen (`sendung-abholen`, mit Amazon-ID, Beleg und Grund); jeweils erst Vorschau, geschrieben wird nur mit `--ausfuehren`. Reichweite und Prognose bleiben im Tool (Bestandsprognose), Finanzen (EK, Zahlungen, Cashflow) gibt es über Claude nicht. Derselbe Schlüssel, keine weitere Einrichtung.

`/journal` liest das Betriebs-Journal des Tools, reine Historie: was seit einem Zeitpunkt passiert ist (Einträge von Personen, Claude Code und Silver, dazu Stationen, Termine, Bewegungen und Aufgaben-Wechsel aus dem Tool). Für einen Überblick reicht `journal --form lage`. Mit `journal --form kurz --suche Verpackung --seit alles` gezielt suchen, bei Bedarf mit `journal --weiter <Marke>` blättern und den Beleg mit `journal --nr J-123` holen. Die neuen Abfragen benötigen das Lesemodell vom 21.12.2026. Was offen ist, steht in den Aufgaben; eine Übergabe ist eine Aufgabe plus eine Journal-Zeile mit `--ref CB-123`. Eintragen (`journal-neu`, mit Beleg) nur nach Ja: Mails, Entscheidungen, Zusagen, Übergaben; Aufgaben-Ereignisse schreibt das Tool selbst. Braucht das Tool mit der Migration `2026-10-30-betriebs-journal.sql`. Prüfskript: `/usr/bin/python3 tests/pruefe-journal.py`.

### Automatische Einträge aus CB Home

Die Regeln in CB Home bestimmen, welche abgeschlossenen Geschäftsvorgänge der Agent selbst meldet. Der Client liest keine Chats. `journal-auto` nimmt dieselben Felder wie `journal-neu` für Art, Bereich, Kurztext, Beleg, Bezug und Fälligkeit. Der Bereich ist Pflicht, private Einträge sind ausgeschlossen. `--quelle` bezeichnet genau einen Vorgang, zum Beispiel die ID einer versandten Nachricht. Bei Ereignissen ist sie Pflicht. Die Kombination aus Konto, Art und Vorgangs-ID schützt vor Doppelmeldungen. Ohne ID zählt der gleiche Inhalt am selben Berliner Tag. Mehrere Konten bleiben unabhängig.

Vor dem Versand legt der Client die Daten im privaten Ordner `~/.cb-brain/journal-versand` in SQLite ab, getrennt nach persönlichem Schlüssel. Nach einer Bestätigung bleiben für 14 Tage nur Prüfwerte, J-Nummer und Zeitangaben. Beim nächsten Eintrag räumt der Client ältere Bestätigungen auf. Ein Wechsel des Schlüssels trennt auch ausstehende Einträge. Sie gehen nie an das neue Konto.

Bei unklarer Antwort bleiben Text und Beleg lokal, bis der nächste automatische Vorgang oder `journal-sync` die Zustellung wiederholt. Pro Aufruf kommen höchstens fünf Vorgänge dran. Die Pause wächst von zehn Sekunden auf höchstens 15 Minuten. Der Client läuft nicht im Hintergrund. Nach einem Prozessabbruch läuft eine Reservierung nach einer Minute ab. Der Server akzeptiert Nachträge bis 14 Tage. Endgültige Ablehnungen werden gemeldet und der lokale Inhalt entfernt. Bei 10.000 noch offenen Einträgen nimmt der Client keine weiteren an und meldet das ausdrücklich.

Offline prüfen mit `/usr/bin/python3 tests/pruefe-journal-auto.py`. Der Test simuliert den Server, nutzt mehrere Konten, eine echte lokale Warteschlange und parallele Aufrufer.

`/kontakt` ist vor jeder Mail Pflicht, auch bei Serien je Empfänger: `cbtool.py kontakt <adresse|domain|firma>` fragt das Tool, wer der Kontakt ist (Lieferant oder Partner, über Kontakt-Mail, Domain oder Name), was offen ist, die letzten Journal-Zeilen und die Wiki-Seite, und liefert `mail_suche`, die fertige Gmail-Suche. Das Tool liest keine Mails; die Suche läuft über die eigene Gmail-Verbindung. Nur über den Namen zugeordnet heißt unsicher: erst die Mail-Suche entscheidet über die Anrede. Braucht das Tool mit der Route `/api/brain-read/kontakt`. Prüfskript: `/usr/bin/python3 tests/pruefe-kontakt.py`.

`/projekte` liest die Projekt-Akte des Tools (`projekte`, `projekt <P-n>`) und bucht nach Ja Zuordnungen (`projekt-bezug`) und Schritte (`projekt-schritte`, `schritt-aktion`, `schritt-uebernehmen`), jeweils erst als Vorschau. Die Rechte entscheidet das Tool je Konto. Prüfskript: `/usr/bin/python3 tests/pruefe-projekte.py`.

## Wenn der Wiki-Kontext fehlt

Der Kontext-Hook arbeitet nur in Ordnern, in denen der Abschnitt „CleverBrands-Wiki“ gilt (Regeldatei im Ordner, darüber oder im Claude-Profil, angelegt von `/wiki-setup`). Ohne den Abschnitt zählt ein Ordner auch, wenn sein Git-Repo zu einem Firmenkonto gehört oder ein Ordnername im Pfad „cleverbrands“ enthält. Außerhalb sendet er nichts an die Firmensuche. Prüfskript: `/usr/bin/python3 tests/pruefe-bereich.py`.

Der Kontext-Hook blockiert nie und meldet sich nicht, wenn etwas schiefgeht. Was er gefunden hat, steht in `~/.cb-brain/logs/hook.log`, sobald er das Skript nicht laden kann.

## Was liegt wo

- `hooks/hooks.json` · `scripts/brain-context.py`: Kontext-Hook (UserPromptSubmit), nie blockierend, Zeitlimit 6 s (Kasse 1,5 s, Suche mit dem Rest, höchstens 4 s); startet einmal am Tag das Selbst-Update, erinnert beim Abschied einmal je Sitzung an `/offen`, gibt einmal je Sitzung die Regel für `/erledigt`-Vorschläge mit, zeigt höchstens einmal je Stunde den Kassen-Hinweis.
- `scripts/selbst-update.py`: Selbst-Update über die `claude`-CLI, läuft losgelöst im Hintergrund.
- `scripts/cbtool.py`: Kern (setup, ping, search, drop, drop-file, aufgaben, aufgabe, aufgabe-neu, aufgabe-aendern, erledigt, bestellungen, bestellung, sendungen, sendung, bestand, bestand-herkunft, faelle, fall, bestellplanung, absatz, aktionen, kasse, kasse-melden, kasse-widersprechen, kasse-erlassen, journal, journal-neu, projekte, projekt, projekt-bezug, projekt-schritte, schritt-aktion, schritt-uebernehmen). Schlüssel in `~/.cb-brain/tool-key`, Tool-Adresse optional in `~/.cb-brain/tool-url` oder `CB_TOOL_URL`.
- `skills/*`: die neun Befehle.
- `CHANGELOG.md`: was sich je Version geändert hat.
- `CLAUDE-abschnitt.md`: der Abschnitt, den `/wiki-setup` in die CLAUDE.md des Vaults hängt. `/wiki-setup` hängt ihn nur an, wenn er fehlt; wer ihn schon hat, ergänzt die Zeilen zu `/ware`, `/aufgaben`, `/offen`, `/kasse` und `/erledigt` von Hand oder löscht den Abschnitt und ruft `/wiki-setup` erneut auf.

## Neue Version ausliefern

Das Plugin aktualisiert sich selbst (ab v0.3.1): Der Kontext-Hook startet höchstens einmal am Tag im Hintergrund `scripts/selbst-update.py`, das den Marketplace `cleverbrands` neu holt und `claude plugin update cb-brain-client@cleverbrands` aufruft. Nach einem Update sagt Claude es beim nächsten Prompt einmal an; aktiv ist die neue Version ab dem nächsten Start von Claude Code oder nach `/reload-plugins`. Das ist nötig, weil Claude Code den Marketplace trotz Auto-Update nicht zuverlässig neu holt.

Eine Änderung kommt nur an, wenn die Versionsnummer steigt; bei gleicher Nummer meldet `plugin update` „already at the latest version“. Deshalb bei jeder Änderung `version` in `.claude-plugin/plugin.json` und `.claude-plugin/marketplace.json` gleich hochzählen und einen Eintrag in `CHANGELOG.md` schreiben. Wer noch eine Version vor 0.3.1 hat, ruft einmal `claude plugin marketplace update cleverbrands && claude plugin update cb-brain-client@cleverbrands` auf; danach läuft es von selbst.

- Abschalten: Umgebungsvariable `CB_NO_AUTOUPDATE=1`.
- Log: `~/.cb-brain/logs/update.log`, eine Zeile je Lauf (Zeit, Version vorher und nachher, Ergebnis). Wann zuletzt geprüft wurde, steht in `~/.cb-brain/update-check`; Löschen der Datei erzwingt die Prüfung beim nächsten Prompt.

Keine Geheimnisse im Repo. Der Schlüssel entsteht im Tool und liegt nur bei der Person.

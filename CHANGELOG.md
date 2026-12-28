# Changelog

## 0.25.0 (28.12.2026)

- Neu: `kosten`, `kosten-buchen`, `kosten-zurueck`, `kosten-stand` und der Skill `/kosten`. Claude ändert Kosten und Zahltage an Bestellungen und Fixkosten in Listen: erst Vorschau mit einer Nummer, gebucht wird, wenn die Person im selben T3-Chat „Ja K-12“ schreibt. Jede Liste lässt sich zurücknehmen.
- Vor dem Buchen liest der Befehl in der lokalen Datenbank von T3 nach, ob das Ja von einer Person stammt. Nachrichten anderer Agenten zählen nicht. Außerhalb von T3 bucht er nicht.
- Braucht einen eigenen Schlüssel des Kontos Claude (`~/.cb-brain/claude-key`) und das Tool mit der Migration `2026-12-30-kosten-zugang.sql`.
- Prüfskript `tests/pruefe-kosten.py`.

## 0.24.0 (21.12.2026)

- CB Home kann abgeschlossene Geschäftsvorgänge mit `journal-auto` dokumentieren. Eine lokale Warteschlange schützt vor parallelen Doppelmeldungen und unklaren Antworten. `journal-sync` sendet fällige Einträge desselben Zugangs nach.
- Die Automatik startet nur durch den gezielten Befehl. Die bisherigen Leseaufrufe und die manuelle Eingabe über `journal-neu` bleiben unverändert.

## 0.23.1 (21.12.2026)

- Eine fällige Kassenabfrage läuft parallel zur Wiki-Suche. Bei einem Ausfall der Suche erscheinen die Hinweise zu `/erledigt` und `/offen` weiterhin einmal je Sitzung.

## 0.23.0 (21.12.2026)

- Das Journal unterstützt einen Überblick, Kurzlisten, Suche, Projektfilter und längere Zeiträume. Mit der Seitenmarke lässt sich die nächste Seite abrufen, mit J-Nummern der vollständige Eintrag samt Beleg. Bestehende Aufrufe behalten ihr Ausgabeformat.
- Nach dem Eintragen braucht der Client eine Antwort mit J-Nummer, bevor er Erfolg meldet.

## 0.22.0 (19.12.2026)

- Der Kontext-Hook arbeitet nur noch in CleverBrands-Ordnern. Er sendet und zeigt etwas, wenn der Abschnitt „CleverBrands-Wiki“ in einer Regeldatei gilt: `CLAUDE.md`, `AGENTS.md`, `CLAUDE.local.md` oder `.claude/CLAUDE.md` im Arbeitsordner oder einem Ordner darüber, oder `CLAUDE.md` im Claude-Profil. Das sind die Stellen, die `/wiki-setup` anlegt. Überall sonst geht keine Eingabe an die Firmensuche, und Kasse, Bruno-Regel und `/offen`-Erinnerung bleiben aus.
- Ein Ordner gilt auch ohne den Abschnitt als CleverBrands-Ordner, wenn sein Git-Repo ein Remote bei einem Firmenkonto hat (`cleverbrands-gmbh`, `maximiliandannemann-cb`, weitere in `~/.cb-brain/konten`) oder ein Ordnername unterhalb des Benutzerordners „cleverbrands“ enthält. Es zählt nur das Remote `origin` bei github.com, kein Submodul und kein zweites Remote. Die Suche nach oben endet vor dem Benutzerordner. So fehlen die Wiki-Treffer nicht in einem frisch geklonten Firmen-Repo.
- Wer das Plugin in einem Ordner nutzt, der so nicht erkennbar ist, bekommt einmal je Rechner einen Hinweis mit dem Verweis auf `/wiki-setup`. Danach bleibt der Hook dort still.
- Die Befehle (`/wiki`, `/ware`, `/aufgaben` und die anderen) funktionieren weiter in jedem Ordner. Sie senden nur, was die Person ausdrücklich fragt.
- `CB_HOOK_UEBERALL=1` stellt das frühere Verhalten wieder her.
- Das Selbst-Update hält auch die Team-Skills (`team@cb-skills`) aktuell, wenn sie im Profil installiert sind. Wer sie nicht hat, bekommt sie dadurch nicht.
- Prüfskript `tests/pruefe-bereich.py`.

## 0.21.0 (19.11.2026)

- `bestand` sagt einmal, von wann der Amazon-Bestand ist, und zwar mit dem Satz des Tools: „Bestand: Amazon-Bestand heute 06:10 (Amazon direkt)“ oder im Rückfall „Bestand: Amazon-Bestand vom 17.11. (Openbridge), 2 Tage alt“. Die zweite Angabe „Amazon-Bestand vom <Tag>“ daneben fällt dann weg.
- Je Produkt steht beim Abruf direkt von Amazon die Uhrzeit in derselben Form („heute 06:10“, „vom 18.11. 06:10, 1 Tag alt“) statt „vom <Tag>“. Ohne Abruf (Openbridge) bleibt es „vom <Tag>“.
- Ist der Bestand alt, steht das Datum trotzdem nur einmal da: Der Hinweis des Tools erscheint unter „Hinweis:“ ohne die Standangabe, die schon vorne steht („Hinweis: Die Prognose rechnet ihn als heutigen Bestand …“).
- In der Stand-Zeile erscheinen keine technischen Feldnamen mehr. Angaben des Tools, die das Plugin noch nicht kennt, lässt es weg; alle heutigen Angaben aller Befehle bleiben, wie sie waren.
- Kommt eines der neuen Felder leer oder in unerwarteter Form, bricht `bestand` nicht ab, sondern zeigt den Stand wie bisher.
- `/ware`: Den Stand des Bestands wörtlich aus dem Tool nennen, nicht umformulieren.
- Prüfskript `tests/pruefe-bestand-stand.py`.
- Braucht das Tool mit `bestandStand` in `/api/brain-read/bestand` (company-interface, Auftrag 495). Mit einem älteren Tool bleibt die Ausgabe wie bisher.

## 0.20.0 (06.11.2026)

- Neu: `faelle`: Reklamationsfälle ab Stufe `pruefen` mit Rest, Saldo, Vorschlag und bestehender Arbeit, dazu die Zahl der Fälle, die noch zählen, und ungeprüfte Positionen (Mengen unbekannt, nie Rest 0).
- Neu: `fall <FBA-ID> <sku>`: eine Position mit Nachbarn im Saldo, Tagen und Frist (Annahme, warnt nur), oder der Grund, warum es kein Fall ist.
- Nur lesen: Eingereicht wird nichts, entscheiden tut ein Mensch.
- Prüfskript `tests/pruefe-faelle.py`.
- Braucht das Tool mit `/api/brain-read/faelle` (company-interface, Branch `feat/reklamationsfaelle`). Mit einem älteren Tool sagen beide Befehle „gibt es im Tool noch nicht“.
## 0.19.0 (06.11.2026)

- Neu: `einsendung-starten --lager <code> --bereit-ab YYYY-MM-DD --position SKU=<n>[@JJJJ-MM-TT] --beleg "<satz>"`: startet einen Einsendungs-Auftrag im selben Ablauf wie der Dialog des Tools. Ohne `--ausfuehren` nur Vorschau (kein Aufruf bei Amazon, nichts geschrieben). Der Schlüssel kommt aus Inhalt und Tag, `--schluessel` setzt einen eigenen. Transport und kostenpflichtige Lager bestätigt weiter eine Person im Tool, die Mail bleibt ein Entwurf.
- Die Tür ist im Tool noch für alle geschlossen: Jedes Konto bekommt 403, der Text des Tools steht wörtlich in der Ausgabe. Personen arbeiten im Dialog.
- Neu: `einsendung-stand <id>`: Stand, Prüfliste und Klärung eines Auftrags und ob eine Person dran ist. Kosten und EK zeigt nur die Karte im Tool.
- Beim Ausführen heißt 5xx, 409, Timeout oder Abbruch der Verbindung „Ausgang unklar, nicht neu starten“, nicht „Nicht gestartet“. Legt das Tool mehrere Aufträge an, stehen alle IDs in der Ausgabe, auch bei einem Teilfehler.
- `bestellung-meilenstein` bekommt `--ueberlieferung` und `--notiz` (nur Wareneingang, nur Personen). Beide gehen in den Schlüssel ein, eine normale Meldung behält ihren Schlüssel. Vor der Migration im Tool antwortet es 503 mit verständlichem Text.
- Prüfskript `tests/pruefe-einsendung-starten.py`, `tests/pruefe-meilenstein.py` erweitert.
- Braucht das Tool mit `/api/brain-read/einsendungen/auftrag` (company-interface, Branch `feat/einsendung-tuer-abgeschaltet`). Mit einem älteren Tool sagt der Befehl „gibt es im Tool noch nicht“.

## 0.17.0 (06.11.2026)

- `sendungen` und `sendung` zeigen je Sendung die Lage: wo die Ware ist (Angelegt, Eingeplant, Abgeholt, Zugestellt, Wird eingebucht, Abgeschlossen, Storniert), seit wann und einen Widerspruch, wenn es einen gibt. Der Status daneben bleibt die Buchung im Tool.
- `bestand` zeigt bei wenigen Treffern, wie sich die Sendungen in „unterwegs“ auf die Lagen verteilen, und daneben Amazon-Sendungen ohne Einsendung. Die stehen nicht in der Aufteilung; Art `bestellung` und Direktlieferungen können in „unterwegs“ stecken, also nicht addieren. Fehlen die Amazon-Daten, stehen Lage, Aufteilung und ohne Einsendung als „unbekannt“.
- Prüfskript `tests/pruefe-sendung-lage.py`.
- Braucht das Tool mit `src/lib/sendung-lauf.ts` (company-interface, Branch `feat/sendung-lage`). Mit einem älteren Tool bleibt die Ausgabe wie bisher.

## 0.16.0 (06.11.2026)

- Neu: `bestand-herkunft <sku>`: alle Bewegungen der SKU je Lager mit laufendem Saldo, ohne Zeitgrenze, mit PO-, Einsendungs- und Amazon-Nummer wörtlich. Sagt ausdrücklich, ob die Rechnung je Lager gleich dem Tool-Bestand ist (keine Zählung), und je Zeile, warum sie nicht zählt (#677).
- Prüfskript `tests/pruefe-bestand-herkunft.py`.
- Braucht das Tool mit `/api/brain-read/bestand/<sku>/herkunft` (company-interface, Branch `feat/lesezugang-reichweite-herkunft`). Mit einem älteren Tool sagt der Befehl „gibt es im Tool noch nicht“.
- Die Reichweite in `bestand` kommt noch nicht: Sie hängt am Tool (#327).

## 0.15.0 (06.11.2026)

- `sendung <IN-Nummer oder FBA-ID>` zeigt je Position versandt, eingebucht, offen und den Zustand („noch unterwegs“, „zugestellt“, „wird gerade eingebucht“, „abgeschlossen“) samt Stand der Amazon-Daten. Fehlende Mengen stehen als „unbekannt“, nie als 0. `offen` ist hier Amazons Rest (versandt minus eingebucht). Die Zulauf-Schätzung des Tools heißt im JSON `sendinOpenUnits` und erscheint in dieser Ausgabe nicht.
- `sendung <FBA-ID>` einer Direktlieferung ohne Einsendung nennt die Bestellung und, soweit gespeichert, die Mengen.
- Neu: `sendungen --abweichung` (Standard `--status alle`, `--limit 200`): Sendungen, bei denen Tool und Amazon auseinanderliegen. Eine Abweichung gibt es erst ab Zustellung, ein Rest zählt erst bei CLOSED. Am Ende, wie viele wegen unbekannter Mengen nicht geprüft sind. Was eine Abweichung ist, entscheidet das Tool.
- Prüfskript `tests/pruefe-sendung-mengen.py`.
- Braucht das Tool mit `src/lib/amazon-mengen.ts` (company-interface, Branch `feat/sendung-mengen`). Mit einem älteren Tool bleibt `sendung` wie bisher, `sendungen --abweichung` sagt „gibt es im Tool noch nicht“.

## 0.14.0 (05.11.2026)

- Neu: `/projekte` und die Projekt-Akte des Tools. `cbtool.py projekte [--ausnahmen | --neu-seit YYYY-MM-DD | --ref <nummer>]` (Kennung, Name, Stand, wer dran ist) und `cbtool.py projekt <P-n|Name|SKU> [--schritte-alle]` (Ziel, Stand, Schritte, Pflichtpunkte, Bezüge, `Stand:`-Zeile).
- Schreiben, ohne `--ausfuehren` nur Vorschau: `projekt-bezug` (Tür `projekt_bezug`, zuordnen und mit `--loesen` lösen), `projekt-schritte` (anlegen, verfeinern, Pflichtpunkte nachziehen), `schritt-aktion` (beginnen, erledigen, entfaellt, wieder_offen, problem, loesen) und `schritt-uebernehmen` (Aufgabe für eine Person; alle Tür `projekt_schritte`). `--help` zeigt alle Felder.
- Beleg (10 bis 500 Zeichen) ist Pflicht. Der Idempotenz-Schlüssel kommt aus dem Inhalt, `--schluessel` setzt einen eigenen. Das Tool entscheidet über die Rechte; seine Ablehnung geht wörtlich hinaus (403 für Bots, die eine Tür nicht haben).
- Skill `skills/projekte/SKILL.md`, Prüfskript `tests/pruefe-projekte.py`.
- Braucht das Tool mit der Projekt-Akte (company-interface, Release #669). Davor sagt der Befehl „gibt es im Tool noch nicht“.

## 0.13.0 (04.11.2026)

- Neu: `/kontakt` und `cbtool.py kontakt <adresse|domain|firma> [--json]`. Kontaktgeschichte vor jeder Mail: das Tool ordnet die Adresse, Domain oder Firma einem Lieferanten oder Partner zu (über Kontakt-Mail, Domain, Firmenname) und nennt offene Bestellungen und Sendungen, die letzten Journal-Zeilen, die Wiki-Seite und die fertige Gmail-Suche `mail_suche`. Das Tool liest keine Mails: die Suche führt jeder mit seiner eigenen Gmail-Verbindung aus.
- Skill `skills/kontakt/SKILL.md`: vor jeder Mail Pflicht, auch bei Serien je Empfänger; bekannt (Tool oder Mail-Treffer) heißt keine Vorstellung; nach dem Entwurf die Anrede prüfen.
- Prüfskript `tests/pruefe-kontakt.py`.
- Braucht das Tool mit der Route `/api/brain-read/kontakt` (company-interface, Branch `feat/kontaktgeschichte`). Davor sagt der Befehl „gibt es im Tool noch nicht“ und nennt die Ersatz-Suche.

## 0.12.1 (04.11.2026)

- Wiki-Kontext mit Stand: Jede Zeile im `<brain-context>` nennt den Stand des Treffers (`[lieferant · Stand 02.11.2026]`); ein Treffer, der nur aus überholten Aussagen besteht, heißt `überholt, gilt nicht mehr`. Die Felder `date` und `ueberholt` liefert das Tool ab Branch `feat/wiki-recency` (company-interface); mit einem älteren Tool bleibt die Zeile wie bisher.
- `/wiki`: Bei Widerspruch gilt die jüngere Aussage, die Antwort nennt den Stand; Überholtes wird nie als gültig wiedergegeben.
- Prüfskript `tests/pruefe-stand.py`.

## 0.12.0 (30.10.2026)

- Neu: `cbtool.py einsendung-status IN-2026-0046 --schritt abgeholt|eingebucht --datum YYYY-MM-DD --beleg "<satz>" --grund "<satz>" [--schluessel <id>] [--ausfuehren]`. Meldet eine Einsendung als abgeholt oder eingebucht, gebucht wie im Tool (Abgang ins Transit, Einbuchen bei Amazon). Nummer oder Amazon-Shipment-ID. Ohne `--ausfuehren` nur Vorschau, nichts geschrieben. `--help` zeigt alle Felder.
- `--beleg` (10 bis 500 Zeichen) und `--grund` (ein Satz, 10 bis 300 Zeichen) sind Pflicht; beides steht im Protokoll des Tools und an den Bewegungen. Der Idempotenz-Schlüssel kommt aus dem Inhalt mit der IN-Nummer: derselbe Befehl zweimal bucht nie doppelt. Lokal abgelehnt, ohne zu senden: Datum in der Zukunft, `--menge` (gibt es hier nicht), Beleg oder Grund zu kurz oder zu lang. Das Tool lehnt ab: rückwärts, schon abgeholt oder eingebucht, eingebucht vor der Abholung, Konten ohne Recht.
- Neu: `cbtool.py sendung-abholen PO-032 [PO-033 …] --datum YYYY-MM-DD [--amazon FBA…] [--spediteur <name>] --beleg "<satz>" --grund "<satz>" [--schluessel <id>] [--ausfuehren]`. Erfasst die Abholung einer Direktlieferung wie „Abholung erfassen“ im Tool: Bestellungen in eine Sendung, Amazon-ID, Abholtag, offene auf „In Transit“, angelieferte nur Nachtrag. Vorschau zuerst (auch mit `--schluessel`), geschrieben wird mit dem Status je Bestellung aus der Vorschau (`erwartet`); hat sich seither etwas geändert, schreibt das Tool nichts. Schlüssel aus dem Inhalt mit den vollen Nummern. Nummern getrennt durch Leerzeichen oder Komma. Lokal abgelehnt: keine oder doppelte Bestellung, Datum in der Zukunft, Amazon-ID falsch, Beleg oder Grund fehlt, unbekannte Option. Braucht Tür T4 im Tool (company-interface, Branch `lauf/sendung-abholen`, Migration `2026-10-30-sendung-abholen.sql`).
- `/ware`: Abschnitte „Einsendung abgeholt oder eingebucht melden“ und „Abholung einer Direktlieferung erfassen“.
- Prüfskripte `tests/pruefe-einsendung.py` und `tests/pruefe-abholen.py`.
- `einsendung-status` braucht das Tool mit der Route `/api/brain-read/einsendungen/<nr>/status` und der Migration `2026-10-30-einsendung-tuer.sql` (company-interface, Branch `lauf/einsendung-tuer`). Davor sagt der Befehl „gibt es im Tool noch nicht“ bzw. „noch nicht freigeschaltet“ und schreibt nichts.

## 0.11.0 (29.10.2026)

- Neu: `/journal` und `cbtool.py journal [--seit 2d|12h|YYYY-MM-DD] [--von <name>] [--art <art>|fakten] [--ref PO-032] [--bereich <b>] [--limit <n>]`. Liest das Betriebs-Journal des Tools, reine Historie: Einträge von Personen, Claude Code und Silver, dazu Stationen, Termine, Bewegungen und Aufgaben-Wechsel aus dem Tool. Eine Zeile je Eintrag: `J-1234 · 29.10. 14:12 · Silver · uebergabe · Text · CB-460 · (Beleg)`. Was offen ist, steht in den Aufgaben.
- `journal-neu --art ereignis|entscheidung|zusage|uebergabe --text "…" --beleg "…" [--ref …] [--ref-art …] [--faellig YYYY-MM-DD] [--bereich …] [--passiert YYYY-MM-DDTHH:MM]` trägt eine Zeile ein, nur nach Ja. Eine Übergabe zeigt auf die Aufgabe, die die Arbeit trägt (`--ref CB-123`), Zusage braucht `--faellig`. Der Idempotenz-Schlüssel kommt aus dem Inhalt und dem Berliner Tag: derselbe Befehl am selben Tag schreibt nie doppelt. Lokal abgelehnt, ohne zu senden: Aufgaben-Ereignisse von Hand („Aufgabe CB-… erledigt“), `freigabe` (schreibt nur eine Tür), Text oder Beleg zu kurz oder zu lang, falsche Daten.
- Skill `skills/journal/SKILL.md`: wann eine Zeile fällig ist, was nie von Hand kommt, Übergabe am Ende einer Sitzung als Aufgabe plus Zeile.
- Prüfskript `tests/pruefe-journal.py` (ohne Framework, ohne Netz, Uhr fest).
- Braucht das Tool mit den Routen `/api/brain-read/journal` und der Migration `2026-10-30-betriebs-journal.sql` (company-interface, Branch `lauf/betriebs-journal`). Davor sagen die Befehle „gibt es im Tool noch nicht“ bzw. „noch nicht freigeschaltet“ und schreiben nichts.

## 0.10.0 (29.10.2026)

- Neu: `cbtool.py bestellung-meilenstein PO-032 --schritt fertig|konfektionierer-eingang|konfektionierer-versand|eingang --datum YYYY-MM-DD --beleg "<satz>" (--menge <n> | --position SKU=<n> …) [--standort <code>] [--ausfuehren]`. Meldet einen Meilenstein oder Wareneingang so, wie das Fenster „Was ist passiert?“ im Tool bucht. Ohne `--ausfuehren` nur Vorschau: das Tool rechnet die Buchung durch (Status, abgeleitete Stationen, bestandswirksam ja/nein) und schreibt nichts. `--help` zeigt alle Felder.
- `--beleg` ist Pflicht (10 bis 500 Zeichen). Der Idempotenz-Schlüssel kommt aus dem Inhalt: derselbe Befehl zweimal bucht nie doppelt („Schon eingetragen“). Lokal abgelehnt, ohne zu senden: Datum in der Zukunft, fehlende Menge, `--position` falsch oder doppelt, Beleg zu kurz oder zu lang. Das Tool lehnt ab: Menge größer als offen oder bestellt, angelieferte POs, gleiche Meldung schon erfasst, Konten ohne Recht.
- Neu bei Aufgaben: `aufgabe-aendern CB-123 --wartet-auf <wer>` und `--wartet-weg`, `aufgaben --status wartet`. `aufgaben` (Standard `offen`) zeigt seitdem nur, was bei uns liegt; Zeilen nennen „wartet auf X seit …, nachfassen …“.
- `bestellung-eta` zeigt jetzt zuerst die Vorschau des Tools (`vorschau: true`, nichts geschrieben); eingetragen wird mit `--ausfuehren`, nur nach Ja. Ein Tool ohne Vorschau sagt das klar.
- `bestellung-meilenstein --ausfuehren` holt erst die Vorschau und bildet den Idempotenz-Schlüssel aus der vollen Nummer der Antwort: „PO-032“ und die volle Nummer sind dieselbe Meldung.
- `/erledigt` und `/offen` prüfen Dubletten mit `--status alle`, damit wartende und erledigte Aufgaben nicht übersehen werden.
- `/ware`: Abschnitt „Meilenstein und Wareneingang melden“. `/aufgaben`: „Liegt bei jemand anderem“.
- Prüfskripte `tests/pruefe-meilenstein.py` und `tests/pruefe-wartet.py`.
- Braucht das Tool mit den Migrationen `2026-10-29-agenten-tueren.sql` und `2026-10-29-aufgaben-wartet.sql` (company-interface, Branch `lauf/agenten-tueren`). Davor sagt der Befehl „noch nicht freigeschaltet“ bzw. „gibt es im Tool noch nicht“ und schreibt nichts.

## 0.9.0 (29.10.2026)

- Neu: `cbtool.py bestellung-eta PO-020 --eta YYYY-MM-DD --grund "<satz>" [--quelle <link>]`. Verschiebt den bestätigten Termin einer offenen Bestellung, als die Person des Schlüssels, so wie „Termin verschoben“ im Tool. PO-Nummer wörtlich oder als eindeutiger Anfang wie bei `bestellung`. Ausgabe: alter und neuer Termin, Grund, Quelle, Link; reisen andere POs in derselben Sendung, nennt sie die Ausgabe.
- Nur der Termin ändert sich, nie Status, Mengen, AB-Nummer oder Beträge. `--grund` ist Pflicht (1 bis 300 Zeichen, gezählt wie im Tool), `--quelle` optional (eine Zeile, bis 500 Zeichen). Beides steht im Verlauf der PO, markiert „über cbtool“. Lokal abgelehnt, ohne zu senden: fehlender Grund, falsches Datum, Termin vor dem heutigen Berliner Tag.
- Das Tool lehnt ab: angelieferte POs, POs ohne bestätigten Termin (der erste Termin kommt im Tool mit der AB) und Konten ohne Recht im Tool. Die Meldung kommt unverändert mit „Nicht geändert:“ davor.
- `/ware`: neuer Abschnitt „ETA ändern, nur auf Wort der Person“. Erst Vorschlag mit Quelle zeigen, erst nach ausdrücklichem Ja schreiben, Grund wörtlich von der Person oder aus der Quelle mit ihrem Ja, nie erfunden. Der Satz „Nur lesen“ ist entsprechend angepasst, ebenso README und CLAUDE-Abschnitt.
- Kein `sendung-eta`: Sendungen zu Amazon haben im Tool keine Tür mit Protokoll für den Termin.
- Prüfskript `tests/pruefe-eta.py` (ohne Framework, ohne Netz, Uhr fest): Body, lokale Fehler, Antworten 200/400/403/404/409/503 des Tools.
- Braucht das Tool mit der Route `POST /api/brain-read/bestellungen/<nr>/eta` und der Migration `2026-10-29-eta-per-schluessel.sql` (company-interface, Branch `lauf/eta-per-schluessel`). Davor sagt der Befehl „ETA ändern gibt es im Tool noch nicht“ bzw. „noch nicht freigeschaltet“ und schreibt nichts.

## 0.8.0 (22.10.2026)

- Neu: `--ergebnis "<satz>"` bei `aufgabe-aendern CB-123 --erledigt` und bei `erledigt --titel … --groesse …`. Ein Satz, was herauskam und wo es liegt, mit Link zum Beleg, wo es einen gibt; 10 bis 2000 Zeichen (Umbrüche werden Leerzeichen, gezählt wie im Tool). Grund: Ab Mo 26.10.2026 00:00 Berlin wird im Tool keine Aufgabe ohne Ergebnis erledigt, auf keinem Weg (Tool-Issue #437).
- Ab dem Stichtag lehnt das Skript Erledigen ohne `--ergebnis` selbst ab, mit dem Text des Tools („Ergebnis fehlt: ein Satz, was herauskam und wo es liegt (mind. 10 Zeichen).“), und sendet nichts. Maßgeblich bleibt das Tool; antwortet es so, sagt das Skript, was zu tun ist. `--ergebnis` allein ändert das Ergebnis einer erledigten Aufgabe; mit `--offen` geht es nicht (wieder öffnen lässt das Ergebnis stehen).
- `aufgabe CB-123` zeigt „Ergebnis: …“, `aufgaben --status erledigt` zeigt es unter jeder erledigten Aufgabe.
- `/erledigt`, `/aufgaben`: Beim Abschließen schlägt Claude einen Satz Ergebnis vor und sucht den Beleg-Link selbst (PR über `gh`, Mail über die Composio-CLI mit dem Konto der Sitzung, Drive-Link). Geschrieben wird erst nach Ja; ohne gefundenen Link reicht der Satz, ein Link wird nie erfunden. `/offen` setzt nichts erledigt und verweist auf `/erledigt`.
- Kontext-Hook und CLAUDE-Abschnitt nennen die Regel in einem Satz.
- Prüfskript `tests/pruefe-ergebnis.py` (ohne Framework, ohne Netz, Uhr fest): fehlt vor und ab Stichtag, zu kurz, nur Leerraum, zu lang, 10 Zeichen, Emoji, Bodies, 400 des Tools, Anzeige. `tests/pruefe-erledigt.py` läuft mit Uhr vor dem Stichtag, damit es nach dem 26.10. grün bleibt.
- Braucht das Tool mit der Spalte `ergebnis` (company-interface PR #442); davor lehnt das Tool das Feld `ergebnis` ab. Ohne `--ergebnis` schicken die Befehle denselben Body wie bisher.

## 0.7.0 (20.10.2026)

- Neu: `/erledigt` und `cbtool.py erledigt --titel "…" --groesse klein|mittel|gross [--notiz "…"]`. Trägt abgeschlossene Arbeit für die Person selbst ins Tool ein (POST mit `erledigt: true`, ohne Person und ohne Frist). Grund: Die Bruno-Punkte zählen ab 20.10.2026 jede erledigte Aufgabe nach Größe (klein 1, mittel 3, groß 5; ohne Größe = mittel), auch Arbeit, die vorher keine Aufgabe war (Ads, Bugfixes, Creative Direction).
- Verhalten: Ist ein Arbeitsschritt abgeschlossen (gemergt, verschickt, fertig, entschieden), schlägt Claude am Ende der Antwort einen Eintrag vor: „**Erledigt:** <Titel> (<Größe>). Eintragen?“ Größe schätzt Claude nach der Arbeitszeit. Eingetragen nur nach Ja; gibt es eine offene Aufgabe dazu, wird diese erledigt gesetzt statt neu angelegt. Nicht für Kleinkram unter etwa 15 Minuten, nicht zweimal für denselben Schritt. Zeile in `CLAUDE-abschnitt.md`. Damit die Regel auch bei einem älteren Abschnitt ankommt, gibt der Kontext-Hook sie einmal je Sitzung als Hinweis mit (kein Netz, Fehler enden still; Stempel `~/.cb-brain/erledigt-regel`, Sitzungs-IDs mit Zeitpunkt, älter als sieben Tage fallen weg; ohne Sitzungs-ID oder Schlüssel kein Hinweis).
- `aufgabe-neu` und `aufgabe-aendern` kennen `--groesse` (auch „groß“). Eine falsche Größe ist ein Bedienfehler, nichts wird gesendet. `aufgabe CB-123` zeigt die Größe.
- Prüfskript `tests/pruefe-erledigt.py` (ohne Framework, ohne Netz): Body nach Vertrag, falsche Größe abgelehnt, 403 des Tools unverändert, Hook-Hinweis einmal je Sitzung.
- Braucht das Tool mit der Spalte `groesse`; davor lehnt das Tool die Felder `groesse` und `erledigt` beim Anlegen ab.

## 0.6.1 (20.10.2026)

- Kaffeekasse: Gezahlt wird per PayPal an info@cleverbrands.de (Firmenkonto), nicht an Mats; das gilt für alle, auch für Mats (Max 20.10.). `/kasse` übernimmt den Empfänger vom Screenshot und nennt eine Abweichung, wenn er weder info@cleverbrands.de noch CleverBrands ist. Kassenwart bleibt Mats, für seine Beträge Max.

## 0.6.0 (16.10.2026)

- Neu: `/kasse` für die Bruno-Kaffeekasse und vier Befehle in `cbtool.py`: `kasse` (Stand: fällig mit Zinsen, noch nicht fällig, heute, nächste 12:00, eigene Meldungen, für den Kassenwart „Zu prüfen“), `kasse-melden --betrag 6,60 --datum YYYY-MM-DD --empfaenger <name> [--fuer <name>]`, `kasse-widersprechen --meldung <nr> --grund <text>`, `kasse-erlassen --fuer <name> --tag YYYY-MM-DD [--bis YYYY-MM-DD] --grund <text>`. Grund: Ab 20.10.2026 ist werktags um 12:00 fällig, was am Vortag aufgelaufen ist; gemeldet wird in Claude Code.
- Das Tool rechnet und entscheidet alles (Beträge in Cent, Fälligkeit, Zinsen, wer widersprechen oder erlassen darf). Das Plugin zeigt die Antwort und die Meldung des Tools unverändert. Der Body enthält nur gesetzte Felder; Betrag, Datum, Empfänger und Grund werden vor dem Senden geprüft.
- Screenshot: Claude liest Betrag, Datum und Empfänger selbst ab und übergibt nur diese Angaben. Das Skript liest keine Bilder, nimmt keine Dateien, und das Bild wird nie hochgeladen oder gespeichert. Eine Abweichung zum Fälligen nennt Claude vor der Frage; gemeldet wird nur nach ausdrücklichem Ja.
- Kontext-Hook: Mo bis Fr 08:00 bis 18:59 (Berlin) fragt er höchstens alle 15 Minuten beim Tool nach (`GET /api/brain-read/kasse`, Zeitlimit 1,5 s) und zeigt dessen fertigen Satz höchstens einmal je Stunde: dem Zahler ab 12:00, wenn etwas fällig ist, dem Kassenwart ab 08:00, wenn eine Meldung wartet. Nach einer Meldung liefert das Tool keinen Satz mehr, der Hinweis endet. Außerhalb des Fensters kein Netz. Fehler, Zeitlimit und ein Tool ohne Kasse (404) enden still. Stempel `~/.cb-brain/kasse-hinweis` („gefragt<TAB>gezeigt“, atomar), parallele Sitzungen teilen ihn.
- Zeitbudget des Hooks: Die Wiki-Suche bekommt, was nach der Kasse übrig ist (zusammen höchstens 5,4 s, Grenze 6 s). Gemessen mit `/usr/bin/python3` gegen einen lokalen Stub: 0,26 s ohne Verzögerung, 2,2 s mit kalter Suche, 5,5 s im schlimmsten Fall (Kasse und Suche hängen).
- Prüfskript `tests/pruefe-kasse.py` (ohne Framework, ohne Netz): Betrag, Bodies, lokale Fehler, Antworten 200/201/400/401/403/404/409, Hook-Fenster, Stempel, Zeitbudget.
- Braucht das Tool mit der Kasse (company-interface PR #377); davor sagen die Befehle „Die Kasse ist im Tool noch nicht da.“ und der Hook schweigt.

## 0.5.0 (15.10.2026)

- `aufgabe-aendern` kennt `--grund "<text>"`: ein Satz, warum sich eine bestehende Frist ändert oder wegfällt. Nur zusammen mit `--faellig` oder `--faellig-weg`, 1 bis 300 Zeichen (Zeilenumbrüche werden Leerzeichen, wie im Tool). Ohne `--grund` schickt der Befehl genau denselben Body wie bisher. Grund: Das Tool nimmt ab 19.10.2026 eine Friständerung nur mit Grund an; er steht danach im Verlauf der Aufgabe.
- Antwortet das Tool „Bitte kurz begründen, warum die Frist sich ändert.“, sagt der Befehl das klar und nennt `--grund` als nächsten Schritt.
- `/aufgaben`: Vor dem Verschieben oder Entfernen einer bestehenden Frist fragt Claude die Person nach einem Satz Grund und übergibt ihn wörtlich. Claude formuliert keinen Grund selbst. Erstes Setzen einer Frist braucht keinen. `/offen` verschiebt keine Fristen und verweist dafür auf `/aufgaben`.
- Prüfskript `tests/pruefe-grund.py` (ohne Framework, ohne Netz): Body mit und ohne `--grund`, lokale Längenprüfung, Meldung bei fehlendem Grund.
- Braucht das Tool mit der Erweiterung vom 15.10.2026; das Tool davor lehnt das Feld `grund` ab.

## 0.4.0 (15.10.2026)

- Neu: `/offen`. Am Ende einer Sitzung schlägt Claude vor, was dort offen geblieben ist (eigene Zusagen, nächste Schritte, Warten auf andere), als Aufgaben ins Tool zu legen: kurze Liste mit Titel („Produkt: Tätigkeit“), Person und Frist, Dublettenprüfung mit `aufgaben --suche`, bei vorhandener Aufgabe eine Notiz statt Neuanlage. Angelegt wird nur nach ausdrücklichem Ja, ohne Frist nichts. Grund: Zusagen aus Claude-Sitzungen sollen im Tool landen, auch wenn niemand sie von Hand anlegt.
- Kontext-Hook: Besteht ein Prompt (höchstens 80 Zeichen) nur aus einem Abschied („danke, das wars“, „ok, fertig für heute“, „Feierabend!“, „tschüss“), erinnert er Claude einmal je Sitzung an `/offen`. Abschiedswörter in Arbeitsanweisungen („Schick das bis morgen an Mats“) lösen nichts aus. Claude bietet nur an, wenn wirklich etwas offen ist, und nach einem Nein nicht wieder. Stempel `~/.cb-brain/offen-angeboten`: Sitzungs-IDs mit Zeitpunkt, sieben Tage, parallele Sitzungen stören sich nicht. Ohne Schlüssel oder Sitzungs-ID kein Hinweis.
- `/offen` schlägt Aufgaben nur für die Person selbst vor; Warten auf andere wird eine eigene Nachfass-Aufgabe. Fristen nur, wenn die Person sie genannt hat, sonst fragt Claude.
- Prüfskript `tests/pruefe-offen.py` (ohne Framework, ohne Netz): Abschiede, Fehlauslöser, Stempel.
- `/aufgaben` nennt `/offen` als einzige Ausnahme von „nie von sich aus vorschlagen“; CLAUDE-Abschnitt, Begrüßung und README nennen `/offen`. Bestehende CLAUDE.md-Abschnitte ergänzt `/wiki-setup` nicht; der Hook-Hinweis wirkt auch ohne.

## 0.3.2 (15.10.2026)

- Begrüßung: Beim ersten Prompt nach dem Verbinden sagt Claude einmal, was jetzt geht (Wiki, /aufgaben, /ware, /drop) und empfiehlt /wiki-setup. Einmal je Schlüssel, Stempel `~/.cb-brain/begruesst` mit einem Hash, nie dem Schlüssel.

## 0.3.1 (15.10.2026)

- Das Plugin aktualisiert sich selbst: Der Kontext-Hook startet höchstens einmal je 24 Stunden losgelöst `scripts/selbst-update.py`, das `claude plugin marketplace update cleverbrands` und `claude plugin update cb-brain-client@cleverbrands` aufruft. Grund: Claude Code holte den Marketplace trotz Auto-Update nicht neu.
- Nach einem Update sagt Claude es beim nächsten Prompt einmal an; aktiv wird die neue Version ab dem nächsten Start von Claude Code oder mit `/reload-plugins`.
- Abschalten mit `CB_NO_AUTOUPDATE=1`. Log: `~/.cb-brain/logs/update.log`.
- Der Hook lädt `cbtool.py` erst, wenn er wirklich sucht; ein kaputtes `cbtool.py` hält das Selbst-Update nicht mehr auf.

## 0.3.0 (14.10.2026)

- Neu: `/ware` und sieben Lesebefehle in `cbtool.py`: `bestellungen`, `bestellung`, `sendungen`, `sendung`, `bestand`, `bestellplanung`, `absatz`. Nur lesen, Bereich Supply Chain und Sales Performance; braucht das Tool mit den Routen unter `/api/brain-read/` (Lesezugang 14.10.2026).
- Ausgabe kompakt: eine Zeile je Objekt, Einzelbefehle mit allen Feldern und Link, Zahlen deutsch, Nummern wörtlich, am Ende immer der Stand der Daten.
- `bestand` fragt 200 Produkte ab (das Tool kürzt sonst bei 50).
- `absatz` markiert Conversion-Werte, die Tage ohne Sitzungen mitzählen (Historie vor 11.07.2026).
- Mehrdeutige Bestellnummer: die möglichen Nummern stehen in der Meldung (höchstens zehn).
- CLAUDE-Abschnitt und README nennen `/ware` und `/aufgaben`. Bestehende CLAUDE.md-Abschnitte ergänzt `/wiki-setup` nicht von selbst.

## 0.2.0 (14.10.2026)

- `/aufgaben` und vier Befehle (`aufgaben`, `aufgabe`, `aufgabe-neu`, `aufgabe-aendern`).

## 0.1.x (08.09. bis 18.09.2026)

- Kontext-Hook, `/drop`, `/wiki`, `/wiki-setup`, `/wiki-extract`; Python 3.9 (0.1.7), Stapel und Zeitlimit für `drop-file` (0.1.8, 0.1.9). Einzelheiten im Git-Log.

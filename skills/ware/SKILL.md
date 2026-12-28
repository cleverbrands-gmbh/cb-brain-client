---
name: ware
description: Liest Bestellungen (POs), Sendungen zu Amazon, Bestand, Bestellplanung, Absatz und Amazon-Aktionen (Deals, Coupons) aus dem CleverBrands-Tool; verschiebt den bestätigten Termin (ETA) einer offenen PO, meldet Meilensteine und Wareneingänge, Einsendungen als abgeholt oder eingebucht und Abholungen von Direktlieferungen (mit Amazon-ID), alles nur nach Ja der Person. Für Fragen wie „Wo steht PO-049?“, „Was ist unterwegs zu Amazon?“, „Wie viel Lavendelsäckchen liegt wo?“, „Wann muss die nächste Bestellung raus?“, „Wie lief Produkt X letzte Woche auf Amazon und im Shop?“, „Welche Deals laufen?“, auch für Lieferant, ETA, Wareneingang, FBA-Bestand, Lager, Verkäufe, Sitzungen, Conversion.
---

# /ware

Aufruf immer `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cbtool.py" <befehl>`. Lesen, mit fünf Ausnahmen, alle nur auf Wort der Person: `bestellung-eta` verschiebt den bestätigten Termin einer PO, `bestellung-meilenstein` meldet einen Meilenstein oder Wareneingang, `einsendung-status` meldet eine Einsendung als abgeholt oder eingebucht, `sendung-abholen` erfasst die Abholung einer Direktlieferung, `einsendung-starten` startet einen Einsendungs-Auftrag (Abschnitte unten). Sonst ändert kein Befehl etwas. Derselbe Schlüssel wie fürs Wiki.

## Welcher Befehl

| Frage | Befehl |
|---|---|
| Was ist bestellt, was hängt, was kommt wann? | `bestellungen` (offene), `--status alle` mit Angelieferten, `--suche <PO, Lieferant, Produkt, SKU>` |
| Eine bestimmte PO | `bestellung PO-049` (Anfang reicht, wenn eindeutig) |
| Was ist unterwegs zu Amazon? | `sendungen`, `--status alle`, `--suche <Nummer, Amazon-ID, Lager, SKU>` |
| Eine Sendung, mit versandt, eingebucht, offen je Position | `sendung IN-2026-0039` oder `sendung FBA15MM4GTB5` |
| Wo liegen Tool und Amazon auseinander? | `sendungen --abweichung`, `--status offen`, `--suche <Teil>` |
| Wie viel liegt wo? | `bestand --suche <SKU oder Name>` (ohne Suche alle Produkte) |
| Woher kommt der Bestand? Stimmt die Zahl? | `bestand-herkunft <SKU>` (SKU wörtlich): alle Bewegungen je Lager mit Saldo und Beleg, ohne Zeitgrenze, und ob die Endsumme gleich dem Lagerbestand ist |
| Was sollten wir bei Amazon reklamieren? | `faelle`: Fälle ab Stufe `pruefen` mit Rest, Saldo, Vorschlag und bestehender Arbeit. Stufen sind Rat, nur ein Mensch reicht ein: `pruefen`, `gedeckt` (Saldo gleicht aus), `einreichen`. Unter „Ungeprüft“ sind die Mengen unbekannt, das heißt nicht Rest 0. Bestehende Arbeit nennen, keine neue Aufgabe vorschlagen |
| Ein Fall im Einzelnen | `fall <FBA-ID> <SKU>` (beide wörtlich): Nachbarn im Saldo, Tage, Frist (Annahme, warnt nur) oder der Grund, warum es kein Fall ist |
| Wann muss die nächste Bestellung raus? | `bestellplanung`, `--status faellig` (nächste 4 Wochen) oder `ueberfaellig`, `--marktplatz DE\|US`, `--suche` |
| Wie lief Produkt X? | `absatz --suche <SKU oder Name>`, Zeitraum `--von/--bis YYYY-MM-DD` (Standard 30 Tage bis gestern, höchstens 400), `--kanal amazon\|shop`, `--je tag\|woche` für den Verlauf |
| Welche Aktionen laufen oder kommen? War X im Deal? Was war im Angebot? | `aktionen` (laufende und geplante), Zeitraum `--tag` oder `--von/--bis YYYY-MM-DD`, `--artikel <SKU wörtlich oder ASIN>` (SKU vorher mit `bestand --suche`), `--art deal\|coupon\|preisaktion\|warenkorb`, `--status`, `--konto cb\|hlc` |

| Termin einer PO verschieben (nur nach Ja) | `bestellung-eta PO-020 --eta YYYY-MM-DD --grund "<satz>" [--quelle <link>]`, erst ohne, dann mit `--ausfuehren` |
| Meilenstein oder Wareneingang melden (nur nach Ja) | `bestellung-meilenstein PO-032 --schritt fertig\|konfektionierer-eingang\|konfektionierer-versand\|eingang --datum YYYY-MM-DD --menge <n> --beleg "<satz>"`, erst ohne, dann mit `--ausfuehren` |
| Einsendung starten (nur nach Ja) | `einsendung-starten --lager <code> --bereit-ab YYYY-MM-DD --position SKU=<n> --beleg "<satz>"`, erst ohne, dann mit `--ausfuehren` |
| Stand eines Einsendungs-Auftrags, Prüfliste, Klärung | `einsendung-stand <id>` |
| Einsendung abgeholt oder eingebucht melden (nur nach Ja) | `einsendung-status IN-2026-0046 --schritt abgeholt\|eingebucht --datum YYYY-MM-DD --beleg "<satz>" --grund "<satz>"`, erst ohne, dann mit `--ausfuehren` |
| Abholung einer Direktlieferung erfassen (nur nach Ja) | `sendung-abholen PO-032 PO-033 --datum YYYY-MM-DD --amazon FBA… --beleg "<satz>" --grund "<satz>" [--spediteur <name>]`, erst ohne, dann mit `--ausfuehren` |

Relative Zeiträume („letzte Woche“, „seit August“) vom heutigen Datum aus in `--von/--bis` umrechnen und den Zeitraum in der Antwort nennen.

## Antworten

- PO-Nummern, SKUs und Amazon-Shipment-IDs wortwörtlich aus der Ausgabe übernehmen, nie kürzen oder umschreiben. Der Nutzer darf „PO-049“ sagen, die Antwort nennt die volle Nummer.
- „Wo ist die Ware?“ beantwortet die Lage (`Lage Wird eingebucht seit …`), nicht der Status: Der Status ist die Buchung im Tool. Lage-Aufteilung in `bestand` nicht mit „unterwegs“ addieren, sie ist ein Teil davon. „Ohne Einsendung“ steht nicht in der Aufteilung; Art `bestellung` und Direktlieferungen können in „unterwegs“ stecken, nicht addieren. „Lage unbekannt“ heißt: Amazon-Daten nicht geladen, nichts daraus schließen.
- Status-Texte („+2 T überfällig“, „Fertig, liegt 6 T“) unverändert wiedergeben. Zahlen nicht selbst summieren oder umrechnen, wenn die Ausgabe sie schon zeigt.
- Immer den Stand nennen (letzte Zeile der Ausgabe, z. B. „Amazon-Bestand vom 13.10.“), bei Amazon-Zahlen besonders, weil sie einen Tag oder mehr hinterherlaufen. Beim Bestand kommt der Stand als fertiger Satz aus dem Tool (`Bestand: Amazon-Bestand heute 06:10 (Amazon direkt)`, je SKU `(heute 06:10)`): genau diesen Satz einmal wörtlich nennen, nicht umformulieren und kein zweites Datum daneben stellen.
- Aktionen: „War X im Deal?“ beantwortet nur die Zeile mit ja, nein, nichts geplant oder unbekannt oben in der Ausgabe von `--artikel`. „Unbekannt“ nie als nein weitergeben, den Grund nennen. Steht „nicht aktuell“ da, das zuerst sagen. „Noch nicht freigegeben“ und „Preise nicht freigegeben“ unverändert weitergeben und keinen anderen Weg suchen.
- Bei einer einzelnen PO, Sendung oder einem Produkt den Link aus der Ausgabe mitgeben.
- Endet die Ausgabe mit „Gekürzt“: das sagen und mit `--suche` eingrenzen statt raten.

## ETA ändern, nur auf Wort der Person

Eine neue Ankunft steht in einer Mail, einer Nachricht oder die Person sagt sie. Dann so:

1. Erst lesen: `bestellung <nr>` für jede betroffene PO. Alten Termin, „ETA bestätigt“ und die Sendung nennen.
2. Vorschlag zeigen, nichts schreiben: je PO alter Termin › neuer Termin, Grund und Quelle. Beispiel: „PO-020-1-1-B-22-LS-SET: 04.12.2026 › 20.11.2026. Grund: CIS (Pia) meldet am 29.10. Ankunft Regensburg etwa 20.11. Quelle: Mail von Pia, 29.10. Eintragen?“
3. Vorschau: `bestellung-eta …` ohne `--ausfuehren` (das Tool prüft und schreibt nichts). Erst nach einem ausdrücklichen Ja denselben Befehl mit `--ausfuehren`. „Klingt gut“ zu etwas anderem ist kein Ja. Ein Ja gilt für die gezeigten POs und Termine, nicht für weitere.
4. Grund: wörtlich von der Person, oder ein Satz aus der Quelle, den die Person mit ihrem Ja bestätigt hat. Nie selbst einen Grund erfinden oder ausschmücken. Ohne Grund nicht aufrufen, sondern fragen.
5. Quelle: Link zur Mail oder Nachricht, wenn es einen gibt (Mail über die Composio-CLI mit dem Konto der Sitzung suchen). Keinen Link erfinden; ohne Link geht es ohne `--quelle`.
6. Nach dem Aufruf die Ausgabe weitergeben: alter und neuer Termin, Link. Nennt sie „Termin gilt auch für …“, das der Person sagen: die POs reisen in derselben Sendung, ihre Ankunft hat sich mitverschoben, der Verlaufseintrag steht nur an der genannten PO.

Was nicht geht, und was dann zu tun ist:
- **Noch kein bestätigter Termin** (nur „ETA zugesagt“, also der Wunschtermin): `bestellung-eta` lehnt ab. Der erste Termin kommt im Tool mit der AB (Bestellung › Was ist passiert? › AB erhalten). Der Person das sagen und den Link geben, nicht über einen anderen Weg eintragen.
- Angelieferte POs, Termine in der Vergangenheit: lehnt das Tool ab, Meldung unverändert weitergeben.
- Nur der Termin ändert sich. Status, Mengen, AB-Nummer und Beträge ändert der Befehl nie; dafür ins Tool verweisen.
- Sendungen zu Amazon (IN-2026-…): kein Befehl. Der Termin wird im Tool gepflegt.

## Meilenstein und Wareneingang melden, nur auf Wort der Person

1. `bestellung <nr>` lesen. Dann `bestellung-meilenstein … --beleg "<satz>"` **ohne** `--ausfuehren`: das ist die Vorschau, das Tool rechnet die Buchung durch und schreibt nichts. Die Vorschau der Person zeigen (Station, Status alt › neu, beim Eingang Lager und „bestandswirksam“).
2. Erst nach ausdrücklichem Ja denselben Befehl mit `--ausfuehren`. Ein Ja gilt nur für die gezeigte Meldung.
3. `--beleg` ist Pflicht: woher die Information kommt, mit Link (Mail über die Composio-CLI, Lieferschein, Tracking). Nie erfinden.
4. Menge wie gemeldet, nie schätzen. Mehr als offen, Nachträge an angelieferten POs und Stornos: lehnt das Tool ab, ins Tool verweisen.
   Überlieferung (Menge über offen, auch an einer angelieferten PO): nur beim Wareneingang mit `--ueberlieferung --notiz "<warum mehr als bestellt>"`, nur auf ausdrückliches Ja zur Mehrmenge. Bots lehnt das Tool ab (403): als Aufgabe an die Person melden. „Noch nicht freigeschaltet“ (503) heißt: Die Migration im Tool fehlt, im Tool buchen.
5. „Schon eingetragen“ heißt: dieselbe Meldung lief schon, nichts doppelt. „Schon erfasst“ heißt: gleiche Station, Datum und Menge stehen schon im Tool.

## Einsendung starten, nur auf Wort der Person

Heute ist die Tür im Tool für alle geschlossen: `einsendung-starten` antwortet 403, Einsendungen laufen über den Dialog im Tool. Der Ablauf gilt, sobald das Tool ein Konto freischaltet.

1. `einsendung-starten --lager <code> --bereit-ab YYYY-MM-DD --position SKU=<n> --beleg "<satz>"` **ohne** `--ausfuehren`: Vorschau, das Tool prüft den Antrag, ruft Amazon nicht und schreibt nichts. SKU wörtlich aus dem Tool. Der Person zeigen: Lager, Positionen, Kartons, Befunde. MHD, wo das Tool es verlangt: `--position SKU=<n>@JJJJ-MM-TT`, nie raten.
2. Erst nach ausdrücklichem Ja denselben Befehl mit `--ausfuehren`. Der Start ruft Amazon. Ein Ja gilt nur für den gezeigten Antrag.
3. Dann `einsendung-stand <id>`. Steht dort „Eine Person ist dran“: der Person sagen, was der Stand nennt. Transport und kostenpflichtige Lager bestätigt nur eine Person im Tool, die Mail bleibt ein Entwurf, den die Person sendet. Ein Lager, dessen Optionen alle 0 € kosten (eine oder mehrere gleichwertige), bestätigt das Tool selbst. Kosten und EK zeigt nur die Karte im Tool.
4. 403 „darf keine Einsendungen starten“ heißt: Diese Tür ist für das Konto nicht freigeschaltet. Nicht umgehen, an die Person übergeben.
5. „Schon gestartet“ heißt: derselbe Befehl lief heute schon, nichts doppelt. „Ausgang unklar, nicht neu starten“: nie mit neuem Schlüssel wiederholen. Derselbe Befehl am selben Tag fragt nur nach und startet nicht neu, sonst im Tool prüfen.
6. „Teilweise gestartet“: Die genannten Aufträge laufen, für den Rest die Person fragen. Nie „nicht gestartet“ sagen. Mehrere IDs: je `einsendung-stand <id>`.

## Einsendung abgeholt oder eingebucht melden, nur auf Wort der Person

1. `sendung <IN-Nummer oder Amazon-ID>` lesen. Dann `einsendung-status … --beleg "<satz>" --grund "<satz>"` **ohne** `--ausfuehren`: Vorschau, nichts geschrieben. Der Person zeigen: Status alt › neu und die Bewegungen (Abgang ins Transit, Einbuchen bei Amazon).
2. Erst nach ausdrücklichem Ja denselben Befehl mit `--ausfuehren`.
3. `--beleg` ist Pflicht: woher die Information kommt, z. B. „Seller Central 30.10., FBA15MQCMGNC Receiving 3.521/3.920“ oder ein Mail-Link. `--grund`: ein Satz, warum die Einsendung jetzt so steht. Beides nie erfinden.
4. Erst abgeholt, dann eingebucht, jeweils mit dem eigenen Datum. Gebucht wird immer die volle Menge; was Amazon schon gezählt hat, gehört in den Beleg. Rückwärts, Abschließen und Mengen: ins Tool verweisen.

## Abholung einer Direktlieferung erfassen, nur auf Wort der Person

1. Für Bestellungen ohne Konfektionierer, die der Lieferant direkt verschickt (z. B. an Amazon FBA). `bestellung <nr>` lesen. Alle Bestellungen nennen, die mit derselben Abholung reisen (gleiches Ziel). Dann `sendung-abholen … --beleg "<satz>" --grund "<satz>"` **ohne** `--ausfuehren`: Vorschau, nichts geschrieben. Der Person zeigen: Status je Bestellung (In Transit oder nur Nachtrag), welche Bestellungen danach in der Sendung reisen.
2. Erst nach ausdrücklichem Ja denselben Befehl mit `--ausfuehren`.
3. `--amazon` bei Lieferung direkt an FBA (aus Seller Central), `--datum` = Abholtag. Beleg und Grund nie erfinden.
4. „Stand anders als in der Vorschau“ oder „Schon erfasst“: nichts geschrieben; neue Vorschau zeigen bzw. so weitergeben, nicht anders versuchen.
5. Schon angeliefert: das Tool trägt nur Amazon-ID und Tag nach. Bestand bucht diese Abholung nie; der Wareneingang bleibt `bestellung-meilenstein --schritt eingang`. Bestellungen mit Konfektionierer: dort ist es die Station `konfektionierer-versand`.

## Grenzen

- **Keine eigene Reichweite oder Prognose.** Nicht aus Bestand und Absatz ausrechnen, wie lange die Ware reicht oder wann sie ausgeht. Verweisen: „Reichweite steht im Tool unter Bestandsprognose“ plus Produkt-Link.
- **Keine Finanzen.** EK, Preise, Zahlungen, Cashflow, Kosten und Marge gibt es über Claude nicht; ins Tool verweisen. Amazon-Umsatz und Shop-Netto aus `absatz` sind Verkaufszahlen und dürfen genannt werden.
- **Conversion über 100 % oder mit „zu hoch“:** Für Tage vor dem 11.07.2026 (alte Flieber-Historie) fehlen die Sitzungen. Den Hinweis aus der Ausgabe weitergeben, die Zahl nicht deuten; für eine belastbare Conversion den Zeitraum ab 11.07.2026 abfragen.
- Shops zeigen Umsatz nur je Shop, je Produkt nur Stück und Bestellungen (so wie das Tool). Keine Aufteilung selbst rechnen.
- Keine Mails senden. Eine Rückfrage an einen Lieferanten höchstens als Entwurf im Chat.
- Schreiben nur über `bestellung-eta`, `bestellung-meilenstein`, `einsendung-status`, `sendung-abholen` und `einsendung-starten`, nur nach Ja (Abschnitte oben). Nichts sonst ändern, auch nicht auf Bitte; ins Tool verweisen. Transport bestätigen und Abbrechen gehen nur im Tool.

## Fehler

- „… ist nicht eindeutig. Möglich: …“: die passende Nummer aus der Liste wählen, wenn die Frage es eindeutig macht, sonst nachfragen.
- „Nicht geändert: …“ (bei `bestellung-eta`): die Meldung des Tools wörtlich weitergeben, nicht anders versuchen. „Bitte kurz begründen …“: die Person nach einem Satz Grund fragen. „noch nicht freigeschaltet“ oder „gibt es im Tool noch nicht“: im Tool eintragen lassen.
- Amazon-Mengen: „unbekannt“ heißt nicht gespeichert, nie 0 lesen. Der Abgleich führt sie seit 03.11. für Sendungen, die Amazon seitdem geändert hat. Eine Direktlieferung hat keine Einsendung: `sendung <FBA-ID>` nennt die Bestellung. `offen` ist in `sendung` Amazons Rest (versandt minus eingebucht). „noch unterwegs“, „zugestellt“ und „wird gerade eingebucht“ sind kein Grund zur Reklamation; eine Abweichung steht ausdrücklich dabei.
- „… gibt es nicht“: mit `bestellungen --status alle --suche <Teil>` oder `sendungen --status alle --suche <Teil>` suchen.
- „Kein Schlüssel“ oder 401: `/wiki-setup` nennen. „Für diesen Bereich hast du keinen Zugang“: so weitergeben.

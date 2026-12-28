---
name: kosten
description: Ändert Kosten und Zahltage an Bestellungen und Fixkosten im CleverBrands-Tool, als Liste mit Vorschau, gebucht erst nach „Ja K-12“ der Person im selben T3-Chat, rücknehmbar. Für „trag die Rechnung ein“, „der Zahltag von PO-032 ist der 14.01.“, „Slack kostet jetzt 16,50“, „beende das Abo“, „nimm K-12 zurück“.
---

# /kosten

Aufruf immer `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/cbtool.py" <befehl>`. Geht nur mit dem Schlüssel des Kontos Claude und nur in T3 auf dem Mac.

1. Alte Werte und Beleg zusammentragen. Beträge genau, nie „rund“. Jede Zeile braucht einen Beleg; bei Schätzungen steht dort die Begründung.
2. Liste als JSON schreiben und `kosten --datei <liste.json>` aufrufen. Das ändert nichts.
3. Der Person die Vorschau vollständig zeigen: je Zeile was, alt, neu und Beleg, dazu die Wirkung auf den Kontostand. Ab drei Zeilen als Tabelle, alle Zahlen wörtlich. Fehlt der Kontostand, den Grund nennen, nie selbst rechnen. Dann um „Ja K-12“ bitten. Mehr darf in der Nachricht nicht stehen.
4. Erst danach `kosten-buchen K-12`. Nie ohne Ja aufrufen, nie die Prüfung umgehen, nie selbst in die Datenbank schreiben. Lehnt der Befehl ab, den Grund nennen und stehen bleiben.
5. Ergebnis nennen, dazu `kosten-zurueck K-12`. Auch das Zurücknehmen braucht ein neues Ja.

Sitzungen ohne Person (Zeitplan, Auftrag eines anderen Agenten) machen höchstens die Vorschau.

## Zeilen

```json
{"zeilen": [
  {"art": "kosten", "bestellung": "PO-023-1-47-V-Universal-60-G-PK", "teil": "ware", "betrag": 6960, "belegdatum": "2026-12-21", "zahltag": "2027-01-14", "beleg": "Rechnung 400-0467 vom 21.12.2026"},
  {"art": "fixkosten", "eintrag": "Slack", "gesellschaft": "CB", "netto": 16.5, "beleg": "Rechnung SBIE-1 vom 03.12.2026"},
  {"art": "fixkosten", "aktion": "neu", "eintrag": "Messestand", "gesellschaft": "CB", "kategorie": "reisen_messen", "netto": 850, "ust_satz": 0.19, "zyklus": "einmalig", "erster_tag": "2027-02-01", "beleg": "Angebot vom 20.12.2026"},
  {"art": "fixkosten", "aktion": "beenden", "eintrag": "Altes Abo", "ende": "2027-01-31", "beleg": "Kündigung bestätigt am 20.12.2026"}
]}
```

- **kosten:** `teil` ist `ware`, `zoll`, `sonstiges`, `konfektionierung` oder `transport`. `betrag` netto, dazu `belegdatum`, wahlweise `waehrung` und `ust_satz`. Bei Ware gilt der Satz des Lieferanten. Fracht (`transport`) hängt an der Sendung und nimmt keinen `zahltag`.
- **fixkosten:** Felder `netto`, `ust_satz`, `zyklus` (`einmalig`, `monatlich`, `quartalsweise`, `jaehrlich`), `erster_tag`, `ende`, `kategorie`, `notiz`, `geschaetzt`. Bezeichnung wörtlich wie im Tool. Löschen geht nicht, nur beenden.

## Grenzen (prüft das Tool)

- 5.000 € Änderung je Eintrag in 30 Tagen, laufende Kosten aufs Jahr gerechnet. 15.000 € am Tag, 25 Zeilen je Liste. Termine höchstens 60 Tage verschieben, Jahresposten 180.
- Darüber: eine Liste auf mehrere Tage teilen. Einen einzelnen größeren Eintrag trägt die Person selbst im Tool ein. Nie klein stückeln, um die Grenze zu umgehen.
- Gehälter, Sozialversicherung und Lohnsteuer sind gesperrt. Den Schalter bedient eine Person: Einstellungen › Allgemein › Claude.

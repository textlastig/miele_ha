# Miele Data Act für Home Assistant

[English](README.md) | **Deutsch**

Nur lesende Integration für [Home Assistant](https://www.home-assistant.io/), die die offizielle **[Miele Data Act API](https://developer.miele.com)** nutzt. Nach dem EU Data Act gibt Miele Besitzern Zugriff auf die Daten, die ihre Geräte an die Miele-Cloud senden, auch auf Werte, die die normale Miele 3rd Party API (und die Kern-Integration `miele`) nicht liefert.

Hauptgrund für diese Integration: der **Hygienezähler von Miele-Waschmaschinen**, also die Zahl der Wäschen unter 60 °C seit der letzten Heißwäsche oder Maschinenreinigung. Die Maschine meldet den Hygiene-Assistenten, sobald der Zähler die Schwelle erreicht; bisher konnte Home Assistant den Wert nur schätzen.

## Funktionen

- **Hygienezähler** und **Hygieneschwelle** von Waschmaschinen
- **Betriebsstunden**, **Energie gesamt** (kWh) und **Wasser gesamt** (l) als Zähler für das Energie-Dashboard und die Langzeitstatistik
- Entitäten nur für Werte, die das Gerät tatsächlich liefert
- Ein Gerät je Maschine, Entitätsnamen auf Deutsch und Englisch
- Abfrage alle 15 Minuten, **nur lesend**: keine Steuerung, kein Schreiben

| Sensor | Data-Act-Wert |
|---|---|
| Hygienezähler | `19903` LC_HYGIENECOUNTER (kumuliert) |
| Hygieneschwelle | `19904` (aktuell, Diagnose) |
| Betriebsstunden | `19` (kumuliert) |
| Energie gesamt | `1` (Wh, Anzeige in kWh) |
| Wasser gesamt | `2` (ml, Anzeige in l) |
| Energie letzter Lauf | `3` (Wh, Anzeige in kWh): Verbrauch des zuletzt beendeten Laufs; Miele aktualisiert ihn mit Verzögerung (bis zu einigen Stunden) |
| Wasser letzter Lauf | `4` (ml, Anzeige in l) |
| Wert 6, Wert 28 | `6` (aktuell), `28` (kumuliert): Bedeutung unbekannt, Diagnose, standardmäßig ausgeblendet (wird aufgezeichnet) |

## Voraussetzungen

- Ein Miele-Gerät, das mit der Miele-App verbunden ist (WLAN)
- Ein eigener Client für die Miele Data Act API: auf [developer.miele.com](https://developer.miele.com) unter *Get involved* registrieren. Client-ID und Secret kommen per Mail. Die Freischaltung kann bis zu einer Stunde dauern; vorher meldet die Anmeldung „Client nicht gefunden“.
- Weiterleitungsadresse des Clients: `https://my.home-assistant.io/redirect/oauth`

## Installation

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=textlastig&repository=miele_ha&category=Integration)

1. HACS → *Benutzerdefinierte Repositories* → `textlastig/miele_ha`, Typ *Integration*, dann *Miele Data Act* herunterladen.
2. Home Assistant neu starten.

Manuell: `custom_components/miele_dataact` nach `config/custom_components/` kopieren und neu starten.

## Einrichtung

1. *Einstellungen → Geräte & Dienste → Integration hinzufügen → Miele Data Act*.
2. Client-ID und Secret eintragen (werden als Anwendungsanmeldedaten gespeichert).
3. Mit dem Miele-Konto anmelden, zu dem das Gerät gehört, Geräte auswählen und die Einwilligung bestätigen.

Läuft die Anmeldung ab, fragt Home Assistant nach einer neuen Anmeldung.

## Grenzen

- Nur über die Cloud: keine Werte, solange Gerät oder Miele-Cloud offline sind.
- Die API liefert Statistikwerte, keine Live-Zustände; für Status und Programme die Kern-Integration `miele` oder Miele@LAN nutzen.
- `LatestOperationRuns` und `ConsumptionStatistics` lieferten bei einer WK720i bisher keine Daten und werden nicht genutzt.
- Getestet mit einer Miele WK720i (Generation W2_T2).

## Lizenz

MIT. Keine Verbindung zu Miele & Cie. KG, nicht von Miele unterstützt.

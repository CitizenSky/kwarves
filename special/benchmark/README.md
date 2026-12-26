# Benchmark- und Validierungsframework (experimentell)

Misst, wie gut die unveränderte Survey-Suche (`survey/search.py`, Version 1.2.0) Planeten von Doppelsternen,
aktiven Sternen und Kontrollsternen trennt. Ändert keine Kandidatenbewertung; Schwellen werden erst nach
erfolgreicher Validierung und mit Freigabe geändert.

## Bausteine

| Datei | Zweck |
|---|---|
| `catalogs/` | externe Katalogauszüge mit Quelle und Abfragedatum (`SOURCES.md`) |
| `build_reference.py` | Referenzdatensatz `reference_set.json`: Klassen PLANET (NASA ps), EB (Prša 2022), ACTIVE (Fetherolf 2023, Amp ≥ 1 ppt, 0,5–30 d), CONTROL (in keinem Katalog, keine TOI); uneindeutige Sterne ausgeschlossen; Entwicklung/Test fest je Stern (SHA-256) |
| `run_benchmark.py` | Survey-Suche je Stern auf den lokalen Lichtkurven; `--relaxed` speichert auch Signale unter der SDE-Schwelle; `--inject N` synthetische Transits in Kontrollsterne (Funktionen aus `survey/injection_recovery.py`) |
| `metrics.py` | Precision, Recall, F1, Falschalarmrate je Klasse, Einzeltransit-Rate, Ablation, Schwellenoptimierung nur auf dem Entwicklungsdatensatz, Injektions-Vollständigkeit |
| `peak_check.py` | stärkste BLS-Spitze je Stern (Periode, SNR, SDE) |
| `results/` | Läufe mit allen Rohergebnissen je Stern, `run.json` (Version, Commit) und `metrics.json` |

Positiv heißt: periodischer CANDIDATE (wie der Import der Pipeline). Ein Planet zählt als gefunden, wenn eine
CANDIDATE-Periode innerhalb von 1 % passt. Einzeltransit-Meldungen werden getrennt gezählt, weil die Pipeline sie
nicht als Kandidaten übernimmt.

## Pilot 2026-12-25 (40 Sterne, je Klasse 5 Entwicklung + 5 Test)

- **SDE-Schwelle:** Bei 4 von 10 Planeten liegt die stärkste BLS-Spitze genau bei der bekannten Periode
  (WASP-107 b SNR 218, TOI-5789 c, TOI-260 b, K2-3 b), wird aber wegen robuster SDE < 7 (2,5–6,6) verworfen. Ursache:
  wenige, Jahre auseinanderliegende Sektoren füllen das Periodogramm mit Aliasen. Doppelsterne erreichen SDE 10–78.
  Entwicklung: SDE ≥ 7 → 0/5 Planeten, 4 Fehlalarme; SDE ≥ 3 → 2/5 Planeten, weiterhin 4 Fehlalarme.
- **Ablation (Entwicklung):** Sekundäreinbruch-Veto ist die wirksamste Prüfung (ohne sie EB-Falschalarmrate
  0,2 → 0,6); Lichtschwerpunkt verhindert einen Fehlalarm; gerade/ungerade, Radiusgrenze 22 R⊕, Sättigung ohne
  Wirkung im Pilot. Einzeltransits als Kandidaten zu werten hieße 60 % Falschalarme.
- **Schwellenoptimierung:** beste Regel auf Entwicklung (SNR ≥ 8, SDE ≥ 4, Radius ≤ 10 R⊕: P 1,0, R 0,4) fällt
  auf Test ab (P 0,25, R 0,2; heute P 0, R 0) – Überanpassung bei 5 Planeten je Satz. **Keine Änderung.**
- **Weitere Befunde:** 3 von 8 QLP-Sektoren von TIC 181058659 im alten Format werden von der Suche nicht gelesen;
  die Suche stuft TIC 181058659 als CANDIDATE ein, obwohl die HZ-Vorprüfung Lichtschwerpunkt (20σ), Dauer und
  Lücken beanstandet.
- **Laufzeit:** Standard median 26 s, Diagnosemodus median 101 s (max. 12 min) je Stern, 0,3 GB je Prozess.

## Grenzen

Kleine Stichprobe; Klassenmischung gleich groß, daher hängt die Precision von der Mischung ab (Falschalarmrate je
Klasse ist die robustere Größe); nur Sterne mit lokalen Lichtkurven (21 Planetensterne); Planetenperioden aus dem
Archiv ohne Epoche; Injektionen als Kasten-Transit wie in `survey/injection_recovery.py`.

## Nächste Schritte

Lichtkurven der übrigen Planetensterne laden, Lauf mit 400 Sternen und 200 Injektionen, Benchmark-Übersicht im
Dashboard, erst danach (mit Freigabe) Schwellen der Produktion anpassen.

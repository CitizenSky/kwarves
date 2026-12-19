# Vertiefte Prüfung TIC 188835467

Stand 20.12.2026. Gerechnet aus 18 TESS-SPOC-Sektoren (S17–S85) mit `special/deep_validation/deep_check.py`, dazu
eine direkte Ansicht von PDCSAP und SAP an allen erwarteten Haupt- und Sekundärzeiten. Nur lesend; Pipeline,
Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 57,4, konservative HZ, P = 306,3 d, Tiefe ≈ 0,7 %, Rp ≈ 7,5 R⊕; Teff 4.030 K,
R★ 0,847 R☉ (Gaia FLAME 0,90 R☉), RUWE 1,14; kein Katalogeintrag, kein TOI. CROWDSAP ≈ 0,51: Nur etwa die Hälfte
des Lichts im Messfeld stammt vom Stern (TIC-Kontamination 0,83).

## Ergebnis: **FALSCH POSITIV** (Helligkeitsschwankung statt Transit)

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | Lichtkurve | In allen Sektoren eine starke, fast regelmäßige Schwankung von ±10–20 ppt; die Rotationssuche findet 2,345 d. Die drei „Transits“ (S17, S40, S74) sind Tiefpunkte dieser Schwankung, in SAP und PDCSAP gleich | **kein Transit** |
| 1 | Tiefe | Einfache Fenstermessung: PDCSAP 4.987 / 20.430 / 4.937 ppm; die Box-Tiefen aus `deep_check` (15.395 / 12.324 / 9.586 ppm) hängen stark von der Basislinie ab | uneinheitlich |
| 2 | Dauer | T14 ≈ 22 h (Faltung 0,93 d) gegen maximal ≈ 12 h bei zentralem Transit | zu lang |
| 3 | Gerade/ungerade | 3,6σ | auffällig |
| 4 | Centroid | 3–5σ in x bei allen drei Ereignissen | auffällig |
| 5 | Sekundärscan | Der Wert bei Phase 0,555 (2 Epochen) ist ebenfalls eine Schwankung; die Fenstermessung an S24, S57 und S80 zeigt keinen Einbruch | kein Doppelstern-Nachweis |
| 6 | Gleicher CCD | S17: 27 % der anderen Sterne mit SNR ≥ 3 | schwach auffällig |
| 7 | Fremdlicht | CROWDSAP 0,51; ob die Schwankung vom Stern oder von einem Nachbarn kommt, ist offen | offen |

## Fazit

Die angeblichen Transits sind Tiefpunkte einer starken Helligkeitsschwankung mit etwa 2,3 d Periode. Diese kommt
entweder von Sternflecken (Rotation) oder von einem veränderlichen Nachbarstern im Messfeld. Dass gerade drei
Tiefpunkte zu einer Periode von 306 d passen, ist Zufall bei so vielen Tiefpunkten.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.
- `prim_sek.png`: PDCSAP und SAP an allen erwarteten Haupt- und Sekundärzeiten (±60 h).

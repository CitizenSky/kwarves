# Hypothesenvergleich (experimentell)

Vergleicht für ein Signal mehrere Erklärungen an denselben Daten und mit denselben Fehlerbalken. Nur lesen und
rechnen: keine Änderung an Datenbank, Score, Tier-Liste oder Kandidatenbewertung, keine Planetbestätigung.
Plan: `PLAN.md`. Umgebung: conda `vetting` (die Pipeline-Umgebung `tess` bleibt unberührt).

```
cd /Users/koni/astro_projects/scripts/special/hypothesis_vetting
/Users/koni/miniforge3/envs/vetting/bin/python compare.py TIC PERIODE T0 T14_TAGE --out results/TIC_<tic>
/Users/koni/miniforge3/envs/vetting/bin/python validate.py BENCHMARK_LAUF AUSGABE --per-class 5 --workers 3
```

| Hypothese | Modell |
|---|---|
| H0 | nur Grundlinie (Polynom 2. Grades je Fenster) |
| H1 | Planetentransit (batman), a/R★ aus der Sterndichte |
| H1f | Transit mit freier Dauer; meldet das daraus folgende Dichteverhältnis |
| H2 | Doppelstern: getrennte Tiefen gerade/ungerade, Sekundäreinbruch bei Phase 0,5 |
| H3 | Aktivität/Systematik: Polynom 5. Grades je Fenster |
| H4 | Instrument: Sprung und Rampe an Datenlücken (`near_gap`) |

Bewertung mit BIC (und AICc). „stark“ ab ΔBIC ≥ 10, „positiv“ ab 6, sonst „unentschieden“. Jeder Vorbehalt setzt
das Urteil auf „unentschieden“:

- `FIT_AT_PARAMETER_BOUND` – bester Fit am Rand des erlaubten Bereichs
- `CARRIED_BY_ONE_WINDOW` – ein Fenster trägt mehr als die Hälfte der Verbesserung
- `FEWER_THAN_TWO_SUPPORTING_EVENTS` – weniger als zwei Transitfenster tragen mindestens die Hälfte eines gleichen Anteils
- `STELLAR_DENSITY_MISMATCH` – Transit passt nur mit einer Sterndichte außerhalb 0,2–5 × Katalogwert (nur wenn H1/H1f gewinnt)
- `TOO_LARGE_FOR_PLANET` – Radius über 22 R⊕ wie das Survey-Veto (nur wenn H1/H1f gewinnt)

## Validierung 2026-12-26 (Entwicklungsdatensatz, je Klasse 5 Sterne)

Benchmark-Lauf `sample_2026-12-26`, nur Sterne der Entwicklungshälfte; der Testdatensatz ist unberührt.
Zusammenfassung: `results/validation_dev_2026-12-26/summary.json`.

| Klasse | Urteil Version 1 | Endstand |
|---|---|---|
| PLANET | 1 × H1 positiv, 4 unentschieden | 2 × H1 (positiv, stark), 3 unentschieden |
| EB | **2 × H1f stark (falsch)**, 3 unentschieden | 1 × H2 stark, 4 unentschieden |
| ACTIVE | 1 × H2 stark, 4 unentschieden | 1 × H2 stark, 4 unentschieden |
| CONTROL | **1 × H1f stark (falsch)**, 4 unentschieden | 5 unentschieden |

- Version 1 hatte 3 falsche Transit-Urteile. Die Fits waren physikalisch unmöglich (Dichteverhältnis 0,004 und 0,026,
  Radius 0,46 R★). Daraus kommen die beiden Physik-Vorbehalte.
- Die Regel „zwei tragende Ereignisse“ hatte eine feste Schwelle von 10 %. Bei 30 Fenstern (kurze Perioden) war sie
  unerreichbar. Sie ist jetzt relativ zur Fensterzahl.
- Endstand: **kein falsches Planet-Urteil**, aber geringe Trefferquote (2 / 5 Planeten, 1 / 5 Doppelsterne).
  Aktivität (H3) gewinnt nie eindeutig; aktive Sterne enden „unentschieden“.
- TIC 136999714 (ACTIVE laut Fetherolf 2023) → H2 stark mit 33.000 ppm Sekundärtiefe und 29 h Dauer. Das ist entweder
  ein Doppelstern im Variablenkatalog oder ein Fehlurteil; offen.
- TIC 181058659: weiterhin „unentschieden“ (H2 am Rand, ein Fenster trägt 57 %). Der Transit passt nur mit 0,001-facher
  Sterndichte und 35 h Dauer, ist also nicht planetenkonform.

## Test 2026-12-28 (Testdatensatz, je Klasse 10 Sterne, Verfahren eingefroren)

Einmaliger Lauf mit `validate.py --split test` nach Abschluss der Entwicklung, ohne weitere Änderung.
Zusammenfassung: `results/validation_test_2026-12-28/summary.json`.

| Klasse | Urteil (stark/positiv) | unentschieden |
|---|---|---|
| PLANET (10) | 4 × H1 Transit (richtig), **3 × H3 Aktivität (falsch)** | 3 |
| EB (10) | 7 × H2 Doppelstern (richtig), 1 × H3 | 2 (Physik-Vorbehalte) |
| ACTIVE (10) | 1 × H3 Aktivität (richtig) | 9 |
| CONTROL (10) | – | 10 |

- **Kein falsches Planet-Urteil:** Keiner der 30 Nicht-Planeten wurde als Transit eingestuft. Alle 4 Transit-Urteile
  waren echte Planeten.
- **Erkennung:** Planeten 4 / 10, Doppelsterne 7 / 10 (besser als in der Entwicklung, 1 / 5), Aktivität 1 / 10.
- **Schwäche:** Bei 3 echten Planeten gewinnt H3 (Polynom 5. Grades je Fenster) deutlich. Das flexible Polynom kann
  einen Transit nachbilden. Ein H3-Urteil ist daher kein Beleg gegen einen Planeten.
- **Einsatz:** Nur als zusätzlicher Hinweis neben den bestehenden Prüfungen, nicht als Punktequelle und nicht als
  Ausschlussgrund. Vor einer Anzeige im Dashboard: H3 auf glattere Modelle beschränken (z. B. Mindestbreite) und an
  neuen Sternen erneut prüfen; der Testdatensatz ist jetzt verbraucht.

## Grenzen und offene Punkte

- 20 Sterne sind zu wenig. Die Änderungen wurden an diesen 20 Sternen gefunden, deshalb vor jeder Nutzung einmal am
  Testdatensatz prüfen.
- Gewinnt H1 knapp vor H1f, ist das „unentschieden“, obwohl beides Transit-Erklärungen sind. Sinnvoller wäre der
  Abstand zur besten Nicht-Transit-Erklärung; noch nicht umgesetzt, um nicht weiter an 20 Sternen zu justieren.
- In Sekundärfenstern von Doppelsternen kann das Rauschmaß stark erhöht sein (rote-Rauschen-Faktor bis 23 bei TIC
  12723924), wenn Bedeckung oder Variabilität außerhalb der Maske liegt. Das schwächt H2.
- Noch nicht umgesetzt: Wavelet, Leave-one-sector-out, GP, ASAS-SN/ZTF, Pixelprüfungen, Dashboard-Anzeige.

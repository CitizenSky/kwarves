# Prüfung masterscript_v2.py (Erstaufbau der Kandidatenmatrix)

Stand: 2026-12-03. Diese Fehler erklären, warum die bisherige Matrix mit 2049 Kandidaten
unvollständig ist. Behoben sind sie in der neuen Survey-Pipeline (`survey/`). Das Masterscript
selbst bleibt als historischer Stand unverändert.

## Fehler, durch die Sterne nie durchsucht wurden

| # | Stelle | Fehler | Folge |
|---|---|---|---|
| 1 | `get_scan_targets`, `update_tess_availability` | Ziele werden nach TIC-Nummer abgearbeitet (`ORDER BY TIC`) | Der Lauf kam nur bis etwa TIC 100 Mio. Damit wurde rund ¼ der Sterne durchsucht. TIC-Nummern hängen von der Himmelsposition ab, deshalb fehlen ganze Regionen (Dec 0° bis +10°: 3 % durchsucht; Pole: 0–1 %) |
| 2 | `batch_tess_check` | Ein 200er-Batch, der dreimal scheitert, wird komplett als `has_tess_data=0` gespeichert | Bei MAST-Störungen fielen je 200 Sterne dauerhaft heraus |
| 3 | `_download_one` | Jede Ausnahme wird verschluckt (`except Exception: pass`) | Ein Netzwerkfehler sieht aus wie „keine Lichtkurve“ |
| 4 | `run_scan_loop` | „keine Lichtkurve“ wird als `NO_TESS_DATA` gespeichert, ein Timeout als `SCAN_ERROR`. Beide Status werden nie wieder aufgegriffen | Sterne mit vorübergehenden Downloadfehlern sind endgültig verloren |

## Fehler, durch die Signale übersehen wurden

| # | Stelle | Fehler | Folge |
|---|---|---|---|
| 5 | `build_coarse_period_grid` | Nur 1400 log-verteilte Perioden zwischen 0,5 und 80 d. Pro Rasterschritt verschiebt sich die Transitphase um 2,4 h bei einem Sektor, 4,7 h bei zwei Sektoren und 64 h bei zwei Jahren Daten | Schwache Signale fallen zwischen die Rasterpunkte. Die Feinsuche verfeinert nur das stärkste Grobmaximum, und das ist bei schwachen Planeten meist Rauschen |
| 6 | `_download_one` | `search_lightcurve(...)[:4]`: nur die ersten 4 Treffer der Suchliste, über alle Pipelines gemischt (SPOC, QLP, TESS-SPOC, TASOC usw.) | Oft wurden nur 1–2 Sektoren genutzt. Derselbe Sektor aus verschiedenen Pipelines wurde übereinandergelegt, mit unterschiedlicher Systematik |
| 7 | `run_bls_search`, `_bls_worker` | Nur ein Signal pro Stern (das globale Maximum) | Ein tiefes Einzelereignis oder Systematik verdeckt einen echten Planeten. Beispiel TOI-2134: Das Einzelereignis von Planet c überdeckt Planet b. Zweite Planeten werden nie gesucht |
| 8 | `_bls_worker` | Radius > 4 R⊕ oder Tiefe > 8 % ⇒ `return None` | Der Stern gilt als „kein Signal“. Ein kleinerer zweiter Planet desselben Sterns wird nicht mehr gesucht |
| 9 | `run_bls_search` | Kurz- und Langperioden-Raster vergleichen die BLS-Power bei unterschiedlichen Transitdauern direkt | Lange Dauern sind systematisch bevorzugt, die Signalwahl ist verzerrt |

## Einordnung

- Die 2049 Kandidaten der Matrix stammen aus diesem Erstlauf.
- Über die anderen rund 75 % der K-Zwerge bis 500 Lj ist nichts bekannt.
- Auch bei den durchsuchten Sternen können schwache oder zweite Planeten fehlen (Punkte 5–8).
- Der Survey durchsucht deshalb alle 108 689 Sterne erneut, auch die vom Erstlauf schon bearbeiteten.
  Ausgenommen sind die 2049 Sterne mit einem Kandidaten in der Matrix (Status `KNOWN`); ihre
  Kandidaten bleiben mit ihren Prüfungen erhalten. `init --include-known` nimmt sie mit auf.

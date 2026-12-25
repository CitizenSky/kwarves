# Erweiterte Kandidatenvalidierung – Bestandsaufnahme und Plan

Stand 2026-12-25. Experimentell und getrennt von der Produktion: Code in `special/hypothesis_vetting/`, Ergebnisse
zunächst nur in eigenen Dateien. Evidenzscore, Matrix, Datenbank und EXOFOP_READY-Logik bleiben unverändert, bis
die Methoden an bekannten Planeten, Fehlalarmen und synthetischen Signalen validiert sind. Keine
Planetenbestätigung aus statistischen Scores.

## 1. Testkandidat TIC 181058659 (P = 53,658862 d)

| Größe | Wert (veröffentlichter Stand) |
|---|---|
| HZ-Klasse | OPT_HZ_INNEN |
| Evidenz | 55,6 (Signal 45,6 + Validierung 10; lokale Signalpunkte 76) |
| Matrix | SPC_ART · gelb · NATIVE_SIGNAL_REVIEW, VVT BLOCKED |
| Daten | nur QLP-FFI (Sektoren 10, 36, 37, 63, 90, 99, 100, 101); keine SPOC-Lichtkurve, keine SPOC-TPF |
| Stern | Tmag 13,0, 490 ly, TIC-Kontamination 0,21 |
| Validierungen | sector_repeatability PASS; morphology, source_localization, activity_systematics NOT_VALIDATED |
| HZ-Vorprüfung (batch_vet) | AUFFAELLIG, HZ-Stufe D |

Befunde der vorhandenen Tiefenprüfung (`deep_check.py` über `batch_vet.py`):
CENTROID 20,1σ (hart), T14 21,8 h gegen höchstens 4,9 h bei zentralem Transit, Tiefen uneinheitlich
(χ²/FG 48,5), SAP-Tiefe 21.399 ppm gegen 10.239 ppm erwartet, gerade/ungerade verschieden, alle 3 Ereignisse an
Lücken, 0 von 3 Ereignissen zuverlässig, Rp ≈ 7,5 R⊕ (unverdünnt 8,2). Die vorhandenen Werkzeuge sprechen bereits
deutlich gegen einen Planeten am Zielstern; offen ist, welche der Hypothesen H2–H4 die Daten am besten erklärt.

## 2. Vorhandene Methoden (nicht doppelt bauen)

| Methode | Vorhanden in | Stand |
|---|---|---|
| BLS | `photometry_v3.py` (Produktion), `spc_art_vetter.py`, `evidence_vetting.py` | produktiv (BLS über astropy) |
| TLS | `spc_art_vetter.py` | Paket `transitleastsquares` fehlt in der Umgebung → fällt auf BLS zurück |
| Lomb-Scargle | `deep_check.py`, `spc_art_vetter.py`, `validation_checks.py` | vorhanden |
| Autokorrelation (ACF) | `spc_art_vetter.py` | vorhanden, nicht in der Produktion |
| Wavelet | – | **fehlt** |
| Odd-Even | `deep_check.py`, `spc_art_vetter.py`, Matrix-Felder | vorhanden |
| Sekundäreinbruch | `deep_check.py` (Phasenscan), Produktion (`secondaryEclipse`) | vorhanden |
| Centroid-Shift | `deep_check.py`, `validation_checks.py` (source_localization) | vorhanden |
| Difference Imaging | `pixel_check.py`, `prf_fit.py` (PRF-Szene), `spc_art_vetter.py` | vorhanden, braucht TPF bzw. TESScut |
| Aperturvergleich | `spc_art_vetter.py` (Apertur-Sweep) | vorhanden, braucht TPF |
| GP | `advanced_bayesian_vetting.py` (optional MCMC) | Pakete (celerite/emcee) fehlen; Quelle `gp_bic` in der Integration veraltet |
| Injection-Recovery | `spc_art_vetter.py`, `quality_control.py` (Kontrollen), Survey | vorhanden |
| Bootstrap/FAP | `hz_deep_followup.py` | teilweise; nicht für korreliertes Rauschen |
| Perioden-Aliasse | `deep_check.py` (P/3…3P, Epochen ohne Einbruch), `single_transit_search.py` | vorhanden |
| Sektorweise Reproduzierbarkeit | `candidate_assessment.py` (sector_repeatability) | produktiv |
| Leave-one-out | `deep_check.py` (Jackknife je Ereignis) | je Ereignis, **nicht je Sektor** |
| Transitmodell | `deep_check.py` (Trapez), `advanced_bayesian_vetting.py` | Trapez; physikalisches Modell (batman) fehlt |
| BIC / AICc / Evidenz | – | **fehlt** (kein Hypothesenvergleich) |
| ASAS-SN, ZTF | – | **fehlen** |
| Gaia DR3, ExoFOP, DACE-RV | Produktion | vorhanden |

Integration: `analysisIntegration.sources` (16 Quellen). Nach der nativen Neubewertung sind die alten Quellen
`level2/4/5`, `evidence`, `gp_bic`, `full_fits`, `tls_artifact`, `ttv`, `spc_assessment` bei diesem Kandidaten
`NOT_COMPUTED` (bewusst stillgelegt, `quality_control.py` prüft das). Aktuell sind `native_v3` und `gaia_dr3`.
Evidenz: 60 Punkte Signal + 4 Validierungen à 10 (`candidate_assessment.py`); fehlende Validierung gibt 0 Punkte.

## 3. Lücken

1. **Hypothesenvergleich H1–H4** mit BIC/AICc auf derselben Datengrundlage – fehlt ganz.
2. **Wavelet-Analyse** (zeitabhängige Aktivität) – fehlt.
3. **Leave-one-sector-out** – nur je Ereignis vorhanden.
4. **GP für korreliertes Rauschen** – nur optional, Pakete fehlen.
5. **Bootstrap-FAP mit korreliertem Rauschen** (Block-Bootstrap / Phasen-Verschiebung) – fehlt.
6. **ASAS-SN, ZTF** – fehlen.
7. **Pixelprüfung für Sterne nur mit FFI-Daten** – Werkzeuge erwarten SPOC-TPF; TESScut-Weg vereinheitlichen.
8. **Dashboard:** keine Ansicht „Hypothesenvergleich“ mit Methode, Messwert ± Fehler, Quelle, Evidenz, Begründung,
   Einschränkung, Diagramm.

## 4. Plan (schrittweise, jeweils mit Test und Protokolleintrag)

| Schritt | Inhalt | Rechenaufwand |
|---|---|---|
| 1 | Gemeinsame Datengrundlage je Kandidat: alle lokalen Lichtkurven (SPOC/TESS-SPOC/QLP, SAP und PDCSAP), Transitfenster, Lücken, Momentum-Dumps (`near_gap`) → eine Datei, die alle Methoden nutzen | gering |
| 2 | Hypothesenvergleich `compare.py`: H1 Transit (physikalisches Modell, Dauer an Stern gebunden), H2 Doppelstern (getrennte gerade/ungerade Tiefen, V-Form, Sekundäreinbruch), H3 Aktivität (Rotations-/Fleckenmodell bzw. GP ohne Transit), H4 Artefakt (Stufen/Rampen an Lücken und Momentum-Dumps, gleichzeitige Einbrüche anderer Sterne) – gleiche Punkte, gleiche Fehler, Gauß-Likelihood mit Rauschterm; ΔBIC, ΔAICc; „unentschieden“, wenn ΔBIC < 6 oder Daten nicht reichen | mittel |
| 3 | Korreliertes Rauschen: GP (SHO/Matérn) je Transitfenster mit scipy; Block-Bootstrap-FAP; Leave-one-sector-out | mittel bis hoch, nur priorisierte Kandidaten |
| 4 | Wavelet (Morlet, eigene Umsetzung mit numpy) und ACF aus `spc_art_vetter.py` wiederverwenden | gering |
| 5 | Pixel: TESScut für FFI-Sterne, `pixel_check.py`/`prf_fit.py` darauf anwenden; Aperturvergleich | hoch, Netz |
| 6 | Externe Daten: ASAS-SN (Sky Patrol), ZTF (IRSA) – Variabilität und Periode; fehlende Daten = „nicht geprüft“ | Netz |
| 7 | Dashboard: Abschnitt „Wissenschaftlicher Hypothesenvergleich“ in der Kandidatenkarte, getrennt „Signalqualität“ und „physikalische Validierung“ | gering |
| 8 | Validierung: TIC 181058659, dann bestätigte Planeten, bekannte Fehlalarme (validation_cases.json), synthetische Signale (Injektion); Fehlklassifikationen, Sensitivität, Laufzeit dokumentieren | mittel |
| 9 | Erst danach (mit Freigabe): Zuordnung zu den vorhandenen Validierungen (morphology ← H1 gegen H2, activity_systematics ← H1 gegen H3/H4, source_localization ← Pixel) **statt** zusätzlicher Punkte, damit korrelierte Methoden nicht doppelt zählen | gering |

Ressourcen (MacBook M4, 16 GB): Schritte 3 und 5 nur für priorisierte Kandidaten (HZ, Evidenz ≥ 50, Handauswahl),
höchstens 2–3 Prozesse parallel, nie während der Neubewertung einer Etappe.

## 5. Offene Entscheidung

Fehlende Pakete: `transitleastsquares`, `batman-package`, `celerite2`, `PyWavelets`, `emcee`/`dynesty`.
Ohne sie lässt sich alles mit numpy/scipy/astropy umsetzen (langsamer, eigene Transit- und GP-Modelle).
Mit ihnen: genauere und geprüfte Modelle. Installation entweder in die Umgebung `tess` oder in eine eigene
Umgebung nur für diese Prüfungen (empfohlen, damit die Pipeline unberührt bleibt).

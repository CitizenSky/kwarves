# Quellen der Referenzklassen (abgefragt 2026-12-25)

Nur Sterne aus `survey/data/targets.csv.gz` (108.689 K-Zwerge). Die Klassen stammen ausschließlich aus externen
Katalogen, nicht aus unserer Pipeline (keine Data Leakage über eigene Einstufungen).

| Datei | Quelle | Abfrage |
|---|---|---|
| `nasa_ps_transiting_targets.csv` | NASA Exoplanet Archive, Tabelle `ps` | `select tic_id,pl_name,pl_orbper,pl_rade,tran_flag from ps where default_flag=1 and tran_flag=1` (TAP) – 326 Planeten bei 230 Sternen |
| `prsa2022_eb_targets.csv` | Prša et al. 2022, ApJS 258, 16 – TESS Eclipsing Binaries (VizieR J/ApJS/258/16, Spiegel vizier.cfa.harvard.edu) | Spalten TIC, Per, Morph, Dp-2g, Ds-2g, Tmag – 178 Sterne |
| `fetherolf2023_var_targets.csv` | Fetherolf et al. 2023, ApJS 268, 4 – Variability catalog of TESS prime-mission stars, Tabelle 1 (VizieR J/ApJS/268/4) | TIC, Sec, Pvar, Amp, Power – 5.553 Sterne |
| `exofop_toi_targets.csv` | ExoFOP-TESS TOI-Liste (`download_toi.php?output=csv`) | nur zum Ausschluss aus den Kontrollsternen – 589 TOIs |

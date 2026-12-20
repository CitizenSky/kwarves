# Radialgeschwindigkeiten aus öffentlichen Archiven (HZ)

`rv_archive_search.py` sucht für die helleren Survey-K-Zwerge (Tmag < 10) öffentliche Radialgeschwindigkeiten im
DACE-Archiv (Genf) und wertet sie auf Signale, Begleiter und HZ-Nachweisgrenzen aus. Nur lesend; Datenbank, Matrix
und Score bleiben unverändert. Das Ergebnis liegt in `dashboard/data/hz-deep-search/rv-archive.json` und ist im
Admin-Bereich unter „Radialgeschwindigkeiten aus öffentlichen Archiven“ zu sehen.

```
pip install --target <ordner> dace-query
PYTHONPATH=<ordner> python special/rv_archive/rv_archive_search.py /Volumes/Astro/reports/rv_archive/<datum> --publish
```

- **Zuordnung:** Kegelsuche wie in `special/harpsn/dace_rv_crossmatch.py`; der nächste DACE-Stern innerhalb 10″.
- **Daten:**
  - Nur Präzisions-Spektrographen (HARPS, HARPS-N, ESPRESSO, CORALIE, HIRES, APF, PFS, SOPHIE, CARMENES, EXPRES,
    NEID) und Fehler unter 30 m/s. Alte km/s-Messungen (CORAVEL) würden einen gewichteten Fit verfälschen.
  - Doppelt veröffentlichte Messungen (z. B. Keck/HIRES in Butler et al. 2017 und Rosenthal et al. 2021) zählen nur
    einmal.
  - Je Messreihe ein eigener Nullpunkt; Ausreißer über 5σ fallen weg; ein Jitter-Term nimmt die Reststreuung auf.
- **Auswertung:**
  - linearer und quadratischer Trend (Begleiter mit langer Periode);
  - Periodogramm (GLS) der Reste mit Fehlalarmwahrscheinlichkeit (FAP, Baluev); der stärkste Peak gesamt und in der
    optimistischen HZ des Sterns;
  - Prüfung auf Jahres-Aliasse;
  - Abgleich mit bekannten Planeten (NASA Exoplanet Archive);
  - Aktivitätsindikatoren (FWHM, Bisektor, log R′HK) bei denselben Perioden.
- **Nachweisgrenze:** Ein Sinussignal wird bei zehn Perioden in der HZ mit acht Phasen injiziert. Die Grenze ist die
  kleinste Halbamplitude K, die bei der Hälfte der Phasen die 1-%-FAP-Schwelle erreicht, umgerechnet in M sin i.
  Perioden, die ohne Injektion schon auffallen, bekommen keine Grenze.
- **Status je Stern:** `SIGNAL_IN_HZ`, `SIGNAL`, `BEKANNTER_PLANET`, `TREND`, `BEGLEITER_HINWEIS` (Spannweite
  > 1 km/s), `RUHIG`, `ZU_WENIGE_RV` (< 10 Messungen), `KEINE_RV`.
- **Einordnung:** Ein RV-Signal ist ein Hinweis, kein Planet; Aktivität und Rotation erzeugen ebenfalls Signale.
  Fehlende RVs sind kein Beleg gegen einen Planeten.

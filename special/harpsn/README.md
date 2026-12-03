# Öffentliche Archiv-RVs aus DACE (HARPS-N, HARPS, ESPRESSO)

`dace_rv_crossmatch.py` sucht für jeden Kandidaten öffentliche Spektren im DACE-Archiv (Genf) und
fasst die Radialgeschwindigkeiten zusammen. `main/publish_dace_rv.py` schreibt das Ergebnis als
`daceRv` ins Dashboard. Der Workflow `.github/workflows/harpsn-dace.yml` macht beides einmal im Monat
und lässt sich unter Actions auch von Hand starten.

- **Warum GitHub:** DACE ist aus der Cloud-Entwicklungsumgebung nicht erreichbar, von GitHub-Runnern
  schon. Das TNG-Archiv (IA2) ist von beiden aus nicht erreichbar.
- **Zuordnung:** Kegelsuche mit 60″. Der nächste DACE-Stern innerhalb 10″ gilt als Treffer. Liegt ein
  zweiter Stern innerhalb 10″ oder der nächste weiter als 10″ entfernt, wird die Identität als
  prüfbedürftig markiert (`IDENTITY_REVIEW`).
- **Statistik pro Instrument:** Anzahl, Zeitspanne, Streuung und Spannweite. Streuung und Spannweite
  stammen aus der längsten Messreihe mit gemeinsamem Nullpunkt. HARPS vor und nach dem Faser-Umbau
  2015 (`HARPS03`/`HARPS15`) und veröffentlichte relative RVs werden nicht vermischt.
- **Hinweise:** `LARGE_RV_VARIATION` bei mehr als 1 km/s Spannweite (stellarer Begleiter?),
  `ELEVATED_RV_SCATTER` bei mehr als 20 m/s Streuung (Aktivität oder Begleiter).
- **Keine Evidenz:** Archiv-RVs zählen erst mit einem Bahnfit, der zur Transitperiode und -phase passt.

Stand des ersten Laufs (2026-12-03): 155 der 2049 Kandidaten haben öffentliche Spektren, fast alle
von HARPS. Öffentliche HARPS-N-RVs gibt es noch für keinen; der monatliche Lauf nimmt neue
Freigaben auf.

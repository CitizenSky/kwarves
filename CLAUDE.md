# CLAUDE.md – Hinweise für Claude-Sitzungen (CitizenSky/Kwarves)

Antworten und Dokumentation auf Deutsch. Code, Commit-Nachrichten und Docstrings auf Englisch (wie im Repo üblich).

## Wo was liegt

| Was | Ort |
|---|---|
| Repo (lokal) | `/Users/koni/astro_projects/scripts` (Remote: `CitizenSky/kwarves`) |
| Projektordner | `/Users/koni/astro_projects` |
| Datenbank | `/Users/koni/astro_projects/database/planet_hunter.db` (eine Ebene über dem Repo; Skripte finden sie relativ) |
| Datenbank-Sicherungen | `/Users/koni/astro_projects/database/backups/` |
| Lichtkurven, Original-FITS | externe Platte `/Volumes/Astro` (muss eingehängt sein) |
| Python-Umgebung | `/Users/koni/miniforge3/envs/tess/bin/python` (conda-Umgebung `tess`; nicht `python3` aus `base`) |

## Cloud-Sitzung oder Mac

- **Auf dem Mac** (Claude-Desktop-App oder `claude` im Repo-Ordner): voller Zugriff auf Datenbank, Lichtkurven und
  Platte „Astro“. Alles, was die lokale Datenbank braucht, hier ausführen: Hauptpipeline,
  `special/hz_deep_search/single_transit_review.py`, Kalibrierung, KPCD.
- **In der Cloud** (claude.ai/code): nur das Repo und öffentliche Archive (MAST, TESScut, Gaia,
  `archive.stsci.edu`). Keine Datenbank, keine lokalen Lichtkurven. Geeignet für Auswertung von Ergebnisdateien
  im Repo, Pixel- und Archivprüfungen, Code, Tests und Dokumentation. Den Mac kann eine Cloud-Sitzung nur
  erreichen, wenn der Ordner in der Claude-Desktop-App unter Einstellungen → Claude Code → Remote Control
  freigegeben ist und die Sitzung ihn anfragt.
- Was lokal laufen muss, nicht in der Cloud nachbauen oder mit Ersatzdaten simulieren. Stattdessen den
  Befehl für den Mac nennen (mit vollem Pfad und `cd` in den Repo-Ordner).

## Arbeitsweise

- Jeder Arbeitsschritt wird dokumentiert: `special/hz_deep_search/ARBEITSPROTOKOLL.md` (Ziel, Vorgehen, Ergebnis,
  Dateien, Commit). Forschungskonzept: `HZ_DEEP_SEARCH_CONCEPT.md`.
- HZ Deep Search ist experimentell und von der Produktion getrennt: Code in `special/hz_deep_search/`, Daten nur in
  `dashboard/data/hz-deep-search/`. Datenbank, Matrix, Score und `dashboard/candidates-summary.json` nicht
  verändern; `main/tests/test_hz_deep_search.py` prüft das.
- Fehlende oder nicht messbare Daten sind kein Beleg gegen einen Planeten; Kandidaten sind keine Bestätigungen.
- Lückenprüfung von Einzelereignissen immer mit der produktiven Funktion `main/single_transit_search.near_gap`.
- K-Zwerg-Survey läuft auf GitHub Actions (`.github/workflows/survey.yml`), Zustand auf Branch `survey-state`.

## Tests

`python -m pytest -q main/tests/test_hz_deep_search.py` (der Trennungstest braucht die lokale Datenbank und
schlägt in der Cloud erwartungsgemäß fehl).

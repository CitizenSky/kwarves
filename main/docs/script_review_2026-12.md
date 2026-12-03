# Prüfung aller Skripte im Projektordner

Stand: 2026-12-03. Geprüft wurden `main/` (52 Skripte), `special/` (19), `survey/` (5),
`dashboard/build_dashboard_data.py` und `dashboard/src` (45 JS-Module).

## Vorgehen

- Statische Analyse mit `ruff` (Fehlerklassen F, B, E9) über alle Python-Skripte.
- Alle Testsuiten: Python `main/tests` (151 Tests) und Dashboard `vitest` (213 Tests).
- Manuelle Durchsicht der Produktionsstufen aus `run_project_reassessment.py`, der
  Katalogzuordnung, der HZ-Klassen und der Bewertungslogik im Dashboard.
- Die Fehler des Erstaufbau-Skripts stehen in `masterscript_v2_review.md`.

## Behobene Fehler

| Stelle | Fehler | Folge | Korrektur |
|---|---|---|---|
| `build_dashboard_data.py`, `build_multi_method_evidence` | „Bekanntes Objekt“ wurde nur aus Freitext ermittelt. Der Katalogabgleich (TIC + Periode) wurde ignoriert | Alle 53 bekannten Systeme (8 bestätigte Planeten, 45 bekannte Wirtssterne) standen auf `NO_KNOWN_MATCH`. Bekannte Wirtssterne konnten so als „sauber für ExoFOP“ gelten | Der Katalogstatus hat Vorrang: `CONFIRMED_PLANET` → `KNOWN_PLANET`, `HOST_ONLY` → `KNOWN_MATCH_REVIEW`, `CATALOGUE_FALSE_POSITIVE` → `KNOWN_FP_OR_EB` |
| Dashboard `vvtScoring.js`, `candidateScoring.js`, Entscheidungspanel | Gleiche Ursache in den veröffentlichten Daten | Wie oben | Neues Modul `logic/knownObject.js` wendet die Regel sofort an. `EXOFOP_READY` setzt jetzt „kein bekanntes Objekt“ voraus |
| `catalogue_identity.py` | Ein Signal mit halber, doppelter oder dreifacher Periode eines bekannten Planeten (BLS-Alias) wurde nur als „Bekanntes System, Signal nicht zugeordnet“ geführt | Ein Alias sah aus wie ein möglicher neuer Planet | Hinweis `periodAliasOf` und Zusatz im Label. Der Status bleibt `HOST_ONLY`, weil ein Planet in 2:1-Resonanz möglich ist |
| `build_dashboard_data.py` | Tippfehler `PLAUIBLE` in den gültigen Transitformen, tote Variablen | Keine | Bereinigt |
| `survey/inventory.py` | `Path` in Typangabe nicht importiert | Keine (nur Annotation) | Import ergänzt |

In den aktuellen Daten ändert sich durch die Korrektur kein VVT-Status. Die 53 bekannten
Systeme waren aus anderen Gründen schon `BLOCKED` oder `WAIT_FOR_DATA`. Sichtbar ist die
Korrektur im Feld „Bekanntes Objekt“. Ohne sie hätte ein künftiger Fund an einem bekannten
Wirtsstern als ExoFOP-bereit gelten können.

## Entscheidungen aus der Prüfung (umgesetzt)

1. **Optimistische HZ außen (erledigt).** Die HZ ist jetzt überall gleich definiert: konservative HZ
   plus beide optimistischen Ränder (`KONSERVATIVE_HZ`, `OPT_HZ_INNEN`, `OPT_HZ_AUSSEN`, Kopparapu
   2014 von Recent Venus bis Early Mars). Geändert wurden `masterscript_v2.compute_hz_class` und
   `normalize_hz_class` (vorher `OPT_HZ_AUSSEN` → `ZU_KALT`), die HZ-Revisit-Liste, die
   Sortierungen, die HZ-Follow-ups in `special/`, die violette Markierung in
   `build_dashboard_data.py` und `dashboard/src/logic/habitableZone.js`.
2. **Sternmasse für die HZ-Perioden (erledigt).** Alle HZ-Perioden nutzen jetzt die TIC-Masse
   (`main/stellar_mass.py`, `main/habitable_zone.py`). Die Schätzung 0,95·R^0,8 greift nur noch,
   wenn der TIC keine Masse hat. Die Leuchtkraft rechnet überall mit Teff☉ = 5772 K.
   `main/refresh_hz_classes.py` setzt die gespeicherten HZ-Klassen in der Datenbank neu; der
   Schritt läuft in `run_project_reassessment.py` vor dem Matrix-Neuaufbau. Für die aktuellen
   Daten ändern sich 7 Klassen; danach stimmen Matrix-HZ und Erdähnlichkeit bei allen 2049
   Kandidaten überein.
3. **Periodentoleranz (erledigt).** Signal und Katalog werden jetzt bis 1 % Periodenabweichung
   zugeordnet, vorher 0,1 %. Zwei Planeten eines Sterns liegen nie innerhalb von 1 % (instabil),
   eine Verwechslung ist also ausgeschlossen. Alias-Hinweise gelten bis 0,5 %. Die Verknüpfung
   einer veröffentlichten Validierung mit ihrem TOI-Eintrag bleibt bei 0,1 %.

## Testumgebung

Drei Testmodule brauchen `lightkurve`. Dessen Abhängigkeiten `memoization`, `oktopus` und
`fbpca` ließen sich in der Cloud-Umgebung nicht bauen. Für den Lauf wurden sie durch leere
Platzhalter ersetzt. Auf dem Mac mit vollständiger Installation ist das nicht nötig.

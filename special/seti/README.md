# SETI-Modul (experimentell)

Frage: Gibt es in öffentlichen Radiodaten unserer Sterne Hinweise auf künstliche Signale? Unser Beitrag sind die
Transitdaten: Aus Periode und Transitzeit folgt, wann ein Planet hinter seinem Stern steht. Ein Sender auf dem
Planeten müsste dann verstummen, eine irdische Störung nicht. Das wahrscheinlichste Ergebnis ist kein Signal. Auch
das ist ein Ergebnis, nämlich eine Obergrenze für die Sendeleistung.

Auftrag: `Auftrag_SETI_Ergaenzung.md` vom 2027-01-01. Er ergänzt die Evidenz-Matrix; auf Wunsch von Koni läuft S0
parallel dazu. Dieser Teil umfasst nur **S0**, danach wird berichtet und auf Freigabe gewartet.

**Feste Regeln**

- Eigener Branch `claude/seti`, eigene Python-Umgebung `seti` (conda), nicht `tess`.
- Keine Änderung an Datenbank, Score, Matrix, Dashboard oder Pipeline. Nichts wird ohne Freigabe gemergt.
- Strikte Trennung: Der SETI-Status verändert nie den Planetenwert und umgekehrt.
- In S0 werden nur Listen und Metadaten geladen, keine Beobachtungsdaten. Später gilt: kein Download über 20 GB je
  Datei oder 300 GB insgesamt ohne Freigabe, große Daten nur auf `/Volumes/Astro`.
- Kein Rechnen, während eine Etappe der Pipeline läuft (`logs/pipeline.lock`). Die Abfragen in S0 sind leicht;
  der Abgleich wird trotzdem nur zwischen Etappen gerechnet.
- Ein auffälliges Signal heißt „ungeklärtes Signal“, nie „Technosignatur gefunden“. Es wird nichts veröffentlicht,
  sondern Koni berichtet.
- Ist ein Archiv nicht erreichbar, wird das gemeldet und nicht simuliert.

## S0: Abgleich ohne große Downloads (vorab festgelegt am 2027-01-01)

### Quellen

| Quelle | Zugang | Stand 2027-01-01 |
|---|---|---|
| Breakthrough Listen Open Data Archive (GBT, Parkes, APF) | API `http://seti.berkeley.edu/opendata/api/query-files` (Kegelsuche `pos-ra`, `pos-dec`, `pos-rad` in Grad; je Datei Ziel, Position, MJD, Mittenfrequenz, Dateityp, Größe, URL) | erreichbar |
| Zielkatalog Isaacson et al. 2017 (VizieR `J/PASP/129/E4501`) | VizieR | **nicht erreichbar** (CDS „Page unavailable“, auch der Harvard-Spiegel); später erneut versuchen |
| 1.327 Sterne, Datenfreigabe 2019 | `https://seti.berkeley.edu/listen2019/` | nur als PDF (`listen2019_tables.pdf`); die Beobachtungen selbst sind im Archiv |
| MeerKAT (BLUSE), VLA (COSMIC) | — | keine öffentliche Beobachtungsliste gefunden (Tremblay et al. 2025 beschreibt COSMIC, ohne Dateiliste); wird gemeldet, nicht nachgebaut |
| Parkes | im Breakthrough-Listen-Archiv enthalten | erreichbar |

**Nutzungsbedingungen:** Die Archivseite nennt Copyright Breakthrough Listen / BSRC. Vor einem Download in S1 werden
die Bedingungen festgehalten. Zitierpflicht: Lebofsky et al. 2019 (Archiv), Isaacson et al. 2017 (Zielliste), bei
Nutzung der 1.327-Sterne-Daten Price et al. 2020.

### Vorgehen

1. **Archivkatalog:** Der ganze Himmel wird mit Kegeln von 15° Radius auf einem Raster von etwa 20° abgefragt,
   nacheinander, mit einer Pause zwischen den Anfragen. Doppelte Dateien werden über die Datei-ID entfernt.
   Optische Daten (APF) werden gezählt, aber getrennt geführt, weil sie kein Radio sind.
2. **Unsere Sterne:** alle aktiven Kandidaten und die bestätigten Planeten aus `dashboard/candidates-summary.json`
   (10.356 Sterne). Fehlalarme (`COMPLETED_FALSE_POSITIVE`) werden nicht abgeglichen. Positionen und Eigenbewegung
   kommen aus dem TIC (MAST-Katalog, Epoche J2000). Sie werden auf den Beobachtungstag jeder Datei umgerechnet. Fehlt
   die Eigenbewegung, wird das vermerkt und mit der TIC-Position gerechnet.
3. **Treffer:**
   - **Ziel:** Abstand zwischen Stern und Zeigerichtung der Datei höchstens 1′.
   - **im Sichtfeld:** Abstand größer als 1′, aber höchstens die halbe Halbwertsbreite des Hauptstrahls bei der
     Mittenfrequenz der Datei. Für das GBT gilt FWHM ≈ 12,6′ / f[GHz], für Parkes FWHM ≈ 14,1′ × 1,4 / f[GHz].
   - Mehrere Dateien desselben Sterns am selben Tag und im selben Frequenzband bilden eine Beobachtung.
4. **Je Treffer:** TIC, Entfernung, HZ-Klasse, Teleskop, Frequenzband, Datum (MJD), Dauer, vollständige ON/OFF-Folge,
   Dateityp, Dateigröße, Link. Die Dauer ist die Summe der Dateien und ist eine Schätzung, weil das Archiv keine
   Belichtungszeit liefert. Die kleinste Datei je Beobachtung wird für die Größenabschätzung notiert.
5. **ON/OFF-Folge:** vollständig, wenn im selben Band innerhalb von 2 h mindestens 3 Dateien auf den Stern
   (ON) und mindestens 3 Dateien auf andere Ziele (OFF) abwechselnd vorliegen. Die OFF-Dateien werden über die
   Archivdateien des gleichen Teleskops und Tages bestimmt.
6. **Bedeckung** (Planet hinter dem Stern), nur für Treffer mit bekannter Periode:
   - Mitte der Bedeckung bei T₀ + (n + ½)·P, nächstes n zur Beobachtung. Dabei wird eine Kreisbahn angenommen.
     Das Fenster ist ± T₁₄/2.
   - Unsicherheit bei n Umläufen: σ = √(σ_T0² + (n·σ_P)²).
   - Bestätigte Planeten: σ_P und σ_T0 aus dem NASA Exoplanet Archive (`ps`, Standardlösung).
   - Eigene Kandidaten: Die Produktion speichert keine Unsicherheit. Vorab festgelegte Schätzung:
     σ_T0 = T₁₄ / 4 und σ_P = T₁₄ / (2 · N), mit N = Zahl der Umläufe zwischen erstem und letztem Sektor. Die
     Fenster sind damit nur grob; das wird im Bericht ausgewiesen.
   - Brauchbar nur, wenn σ < T₁₄ und eine Datei in das Fenster fällt. Sonst gilt das Fenster als unbrauchbar.
7. **Ergebnis:** `special/seti/results/overlap.csv` und ein kurzer Bericht mit folgenden Angaben:
   - wie viele Sterne (Ziel oder im Sichtfeld)
   - wie viele in der HZ
   - wie viele mit vollständiger ON/OFF-Folge
   - wie viele brauchbare Bedeckungen
   - wie viele GB
8. **Stopp:** Liegen für weniger als 10 Sterne brauchbare Daten vor, wird das Modul nicht weitergebaut. Brauchbar
   heißt: Ziel oder im Sichtfeld, Radio, vollständige ON/OFF-Folge.

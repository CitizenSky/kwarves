# Prüfung der sieben bestätigten Kontrollplaneten

Stand: 30. November 2026. Untersucht wurden alle sieben Einträge mit
`catalogueStatus=CONFIRMED_PLANET`, ihre sieben Score-Komponenten, Datenbankflags,
Level-5-Messungen, lokale Lichtkurven und je ein originales SPOC-Produkt. Die
Archividentität wurde anhand des TICID im FITS-Header überprüft. Für die
Ephemeridenprüfung wurden vollständige veröffentlichte Lösungen aus NASA `ps`
abgerufen. Die Kontrollplaneten waren vorher bekannt; das ist kein blinder Test.

**Ergebnis: Die Fehlklassifikationen sind real. Es ist aber nicht belegt, dass
die vorhandenen lokalen Messungen bei allen sieben einen Wert über 90 tragen.**
Der Wert ist eine heuristische Punktesumme, keine kalibrierte Planetenwahrscheinlichkeit.
Ein vorhandener bestätigter Planet und die Zuverlässigkeit seiner lokalen
Wiedererkennung müssen getrennt ausgewiesen bleiben.

| Planet | Lokaler Score | Wesentliche Befunde |
|---|---:|---|
| TOI-2134 b | 96 | Bereits über 90. Zusätzliche Prüfhinweise sperren dennoch die automatische grüne Freigabe. |
| TOI-2427 b | 82 | Altes Scatter-Flag überstimmt neuere Tiefenmessungen. Der Secondary-Scan wird strenger interpretiert als vom erzeugenden Level-5-Code. Die veröffentlichte Referenzephemeride passt im geprüften Sektor schlechter als die lokale; Zuordnung/Ephemeride offen. |
| TOI-5543 b | 77 | Alte Scatter-Markierung, fehlender lokaler SAP/PDCSAP-Vergleich, Ratio-Minimum statt Unsicherheit der Tiefenstreuung. Deutlicher Transit im Originalprodukt. |
| TOI-6434 b | 73 | Einzelnes Tiefenminimum und heterogene Zeitabschnitte; fehlender SAP/PDCSAP-Vergleich. Deutlicher Transit im Originalprodukt. |
| TOI-2443 b | 52 | Nur zwei sichtbare lokale Ereignisse. Ein Secondary-Suchmaximum mit SNR 2,23 wird wegen seines Tiefenverhältnisses als `YES` gewertet. Im Originalprodukt deutlicher Transit; daraus entstehen keine zusätzlichen unabhängigen Ereignisse. |
| TOI-880 c | 57 | Lokale Periode 6,3924605 d statt 6,3872703 d. Nach vielen Umläufen passen die Transitfenster nicht mehr zusammen. Im geprüften Originalprodukt ca. 0,253 ppt mit lokaler, ca. 3,232 ppt mit veröffentlichter Ephemeride. |
| HAT-P-11 b | 56 / FP | Level-5-Ereignisratio 0,082 gegenüber punktebasierten ca. 1,04; ungleich verteilte schwache/nahezu flache Abschnitte beeinflussen die Ereignismediane. Die ursprüngliche Vorbereitung entfernt im geprüften Produkt viele Transitpunkte. |

## Nachgewiesene Probleme

1. **Falsche Odd/Even-Zuordnung von Punkten.** `floor((t-t0)/P)` ordnet die
   erste Hälfte eines Transits dem vorigen Umlauf zu. Beide Hälften gehören
   zur nächsten Transitmitte: `floor((t-t0)/P+0.5)`. Der Code und die Darstellung
   wurden korrigiert. Ein synthetischer Regressionstest mit echten
   alternierenden Tiefen zeigt, dass deren Verhältnis erhalten bleiben muss.
   Bereits gespeicherte Level-5-Dateien werden dadurch nicht nachträglich neu gemessen.

2. **Entfernung echter Transitpunkte.** Die frische Vorbereitung wendet
   symmetrisches 5σ-Clipping vor der Suche an; anschließend wird erneut symmetrisch
   geclippt. Bei HAT-P-11 b verbleiben im geprüften Sektor nach der ersten alten
   Vorbereitung nur 55 statt 354 Punkte im Referenz-Transitfenster. Die
   diagnostische Tiefe beträgt danach ca. 1,460 statt 3,666 ppt. Dieser Vergleich
   betrifft dieselbe Originaldatei, nicht zwei unterschiedliche Beobachtungen.
   Es wurde noch kein neuer globaler Clipping- oder Detrendingparameter aus sieben
   bekannten Planeten abgeleitet.

3. **Kadenzabhängiges Detrending.** 401 Punkte sind bei 20 s Kadenz nur ca.
   2,23 Stunden, bei 120 s ca. 13,37 Stunden. Derselbe Parameter behandelt
   unterschiedliche Produkte daher sehr unterschiedlich. Ein zu kurzes oder
   ungeschütztes Trendfenster kann Transits abschwächen. Der Audit verwendet
   zum Vergleich ein zeitbasiertes, an der bekannten Ephemeride maskiertes
   Fenster. Das ist ein Kontrollversuch und noch keine validierte blinde Suche.

4. **Ephemeriden werden nicht über die gesamte Zeitbasis geprüft.** Der bisherige
   Katalogabgleich toleriert 0,1 % Periodenabweichung und prüft keinen gemeinsamen
   Transitzeitpunkt. Das genügt zur möglichen Katalogzuordnung, nicht zur
   eindeutigen Identifikation jedes lokalen Signals. TOI-880 c zeigt den
   praktischen Effekt. Bei TOI-2427 b bleibt der Referenzvergleich widersprüchlich;
   eine einzelne Literatur-Ephemeride wird deshalb nicht ungeprüft übernommen.

5. **Veraltete Flags und zirkuläre Aktivitätsabwertung.** `fp_scatter_flag` wird
   vor aktuelleren Level-5-Zahlen ausgewertet. Außerdem wird ein altes `SPC_ART`
   bereits als `rotation_risk=POSSIBLE` interpretiert, ohne gemessene Rotation.
   Das ist keine unabhängige physikalische Evidenz für Sternaktivität.

6. **Secondary-Verhältnis ohne Signifikanz.** Die Matrix verwendet das Maximum
   aus halber Phase und freier Phasensuche. Die Messunsicherheit, Zahl getesteter
   Phasen und die niedrigere Vertrauensstufe des Level-5-Ergebnisses werden dabei
   nicht konsistent berücksichtigt. TOI-2443 b ist das konkrete Gegenbeispiel:
   der erzeugende Code meldet `secondary_borderline`, die Matrix macht daraus `YES`.

7. **Fehlende Daten verhindern mathematisch hohe Scores.** Fünf Kontrollfälle
   haben keinen lokalen SAP/PDCSAP-Vergleich. Das kostet zehn Punkte. Zusätzlich
   kostet unbekannte Aktivität vier Punkte. Selbst bei sonst voller Punktzahl
   ist der Score dann höchstens 86. Alle sieben lokalen CSVs enthalten nur
   `time,flux`, keine getrennten SAP/PDCSAP-Spalten. Die Forderung „alle über 90“
   erfordert deshalb zusätzliche Messungen oder eine anders definierte,
   unabhängig validierte Bewertung, nicht nur eine Fehlerkorrektur.

## Umfang und Grenzen

Die Produktionsevidenzwerte und Kandidatenstatus wurden durch diesen Audit nicht
verändert. Es gibt keinen Katalogbonus und keine Anhebung auf 90 oder 100.
Die sechs Werte unter 90 sind damit erklärt, aber noch nicht durch eine neu
kalibrierte Gesamtpipeline ersetzt. Die bekannte Testmenge ist zu klein und
selektiert, um neue Schwellen oder Erfolgsquoten für alle 2049 Kandidaten abzuleiten.

Zur belastbaren Neubewertung gehören das erneute Extrahieren ursprünglicher
SAP/PDCSAP-Produkte, transitbewahrende Vorverarbeitung, konsistente Ephemeriden,
unsicherheitsbasierte Tiefen-/Odd-Even-/Secondary-Tests sowie eine getrennte
Kontrollmenge aus bestätigten Planeten, Doppelsternen und Fehlalarmen. Ein
bekannter Status darf das Ergebnis der blinden Wiedererkennung nicht vorwegnehmen.

Die sieben Originalproduktvergleiche messen signierte gefaltete Kastentiefen.
Die ausgegebenen Weißrausch-SNRs sind diagnostisch, ohne Rotrausch- oder
Suchraumkalibrierung. Weder diese Werte noch die Literatur-Ephemeriden liefern
eine neue Planetenbestätigung. Die Auswahl der Referenzlösung erfolgte nach
veröffentlichten Perioden-/Epochfehlern über die lokale Beobachtungszeitbasis,
bevor die Vergleichsflüsse geprüft wurden. Korrelationen der Literaturparameter
sind nicht verfügbar; der lineare Fehlerumschlag ist keine formale Prognoseunsicherheit.

## Dateien und Reproduktion

- `dashboard/matrix-calibration-audit.json`: alle Komponenten, Eingaben,
  Referenzen, Originalprodukt-URIs und SHA-256-Prüfsummen.
- `dashboard/matrix-calibration-audit.csv`: kompakter Vergleich.
- `dashboard/lightcurves/matrix_confirmed_controls.png`: Score- und Tiefenvergleich.
- `special/audit_confirmed_matrix.py`: wiederholbarer Audit mit den eingefrorenen
  Referenz-JSONs und Produktmanifesten; liest die Datenbank ausschließlich lesend.

Aufruf in der wissenschaftlichen Python-Umgebung:

```sh
MPLCONFIGDIR=/private/tmp/astro-matplotlib /opt/anaconda3/bin/python3 \
  special/audit_confirmed_matrix.py \
  --native-dir /private/tmp/astro-confirmed-native \
  --references /private/tmp/astro-confirmed-ephemerides.json
```

Die eingefrorenen sieben MAST-Produkte und 32 Literatur-Ephemeriden sind außerdem
unter `special/audits/confirmed_controls/` versioniert. Mit `--download-native`
lassen sich genau diese Produkte erneut abrufen. Ohne diese Option bricht der
Audit bei fehlenden Originaldateien ab, statt einen unvollständigen Vergleich zu
veröffentlichen. Das Standardargument `--references` verwendet die versionierte
Ephemeridendatei; die oben angegebene temporäre Datei ist für diesen Lauf identisch.

Die Referenzabfrage verwendet die NASA-TAP-Tabelle `ps` mit den sieben
Planetennamen, vollständiger Periode und Transitmitte sowie den zugehörigen
veröffentlichten Unsicherheiten. Originale SPOC-Lichtkurven stammen aus MAST.
Quellen: [NASA Planetary Systems](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html),
[TESS-Produkte bei MAST](https://archive.stsci.edu/missions-and-data/tess),
[Lightkurve flatten](https://lightkurve.github.io/lightkurve/reference/api/lightkurve.LightCurve.flatten.html).

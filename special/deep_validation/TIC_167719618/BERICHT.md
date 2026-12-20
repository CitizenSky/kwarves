# Prüfung TIC 167719618 (TOI-4503)

Stand 20.12.2026. Nur lesend; Pipeline, Datenbank und Matrix unverändert.

## Ausgangslage

- HZ-Kandidat: E 30,0, P = 229,56 d, HZ-Stufe C.
- Stern: Teff 5.280 K, R★ 0,796 R☉, M★ 0,91 M☉, Tmag 9,1.
- HZ des Sterns: konservativ 201–483 d, optimistisch 141–523 d.
- Der Stern ist **TOI-4503**. TOI-4503.01 ist ein Planetenkandidat (PC) mit P = 710,698 d aus zwei Transits,
  691 ppm, 7,1 h, ≈ 2,1 R⊕.
- ExoFOP vermerkt: „two transits; actual period likely shorter than 710.697 days; first event is after momentum dump“.

## Unser Signal

- Einziges Ereignis mit Einbruch: S34, BTJD 2234,612; 626 ± 39 ppm, im SAP 532 ± 41 ppm. Das ist **der erste
  Transit von TOI-4503.01** (Abstand 0,1 h).
- An der zweiten Epoche unserer Periode (S93) liegt kein Einbruch (−246 ± 84 ppm, an einer Lücke).
- Die Periode von 229,56 d ist damit nicht belegt.

## Welche Periode hat TOI-4503.01?

Geprüft wurden alle Teilungen P = 710,698 d / n für n = 1 bis 16 mit `deep_check.py`: Gibt es Epochen mit Daten,
die nicht an einer Lücke liegen und ≥ 4σ flacher sind als 626 ppm? Die Einzelergebnisse stehen in `aliases/`.

| n | Periode | Epochen mit Daten ohne Einbruch | Ergebnis |
|---|---|---|---|
| 1 | 710,7 d | – | **möglich** |
| 2 | 355,3 d | S98: −2 ± 42 ppm | ausgeschlossen |
| 3 | 236,9 d | S95: 22 ± 44 ppm | ausgeschlossen |
| 4–8 | 178–89 d | 3–8 Epochen | ausgeschlossen |
| 9–16 | 79–44 d | 10–16 Epochen | ausgeschlossen |

Dazu passt die Dauer: 12,4 h sind für 229 d zu lang (maximal 9,1 h bei zentralem Transit), für 710,7 d möglich
(maximal ≈ 13,3 h).

## Fazit

- **Unser HZ-Signal (229,56 d) ist widerlegt.** Das Ereignis gehört zu TOI-4503.01.
- **TOI-4503.01** hat nach unseren Daten P = 710,7 d; alle kürzeren Teilungen bis 44 d sind ausgeschlossen, anders
  als der ExoFOP-Kommentar vermutet.
- Mit 710,7 d liegt der Kandidat **außerhalb der HZ** dieses Sterns (zu kalt). Er wird als Referenz-Kandidat geführt,
  nicht als HZ-Kandidat.
- Eine Meldung der Alias-Prüfung an ExoFOP wäre möglich, aber nur mit Freigabe von Koni.

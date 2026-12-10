# Loan mark cross-check, 2026-09-30

Sources: latest 10-Q or 10-K inline XBRL for 21 BDCs (list at the bottom). 13,413 investment lines at 2026-09-30.

## Borrower matching
| BDC | structured | free_text | unmatched |
|---|---|---|---|
| ARCC | 1462 | 0 | 0 |
| BBDC | 738 | 0 | 0 |
| BCSF | 0 | 679 | 18 |
| BXSL | 701 | 0 | 0 |
| CCAP | 0 | 128 | 444 |
| CGBD | 364 | 2 | 0 |
| FSK | 753 | 0 | 0 |
| GBDC | 1810 | 0 | 0 |
| GSBD | 0 | 241 | 317 |
| KBDC | 327 | 0 | 0 |
| MAIN | 773 | 0 | 0 |
| MFIC | 0 | 98 | 465 |
| MSDL | 0 | 807 | 14 |
| NMFC | 488 | 0 | 0 |
| OBDC | 612 | 0 | 0 |
| OCSL | 588 | 0 | 0 |
| PFLT | 0 | 75 | 641 |
| PSEC | 223 | 0 | 0 |
| SLRC | 61 | 22 | 29 |
| TCPC | 0 | 69 | 254 |
| TSLX | 0 | 39 | 171 |

## Shared borrowers
- Borrowers held first-lien by 2+ BDCs: 258 (amortized cost $17.9bn across holders)
- Naive fair value / par: 258 comparable, 95 differ by 2+ pts, 52 by 5+, 21 by 10+ (median gap 1.1)
- Standardized mark (clean lines only): 247 comparable, 67 differ by 2+ pts, 21 by 5+, 7 by 10+ (median gap 1.0)
- Of the 52 naive 5+ point gaps, 25 fall under 5 after standardizing (17 under 2), and 6 drop out for lack of a clean line.

## Same spread, 5+ point disagreement at 2026-09-30 (10)

| Borrower key | Marks 2026-09-30 | Marks 2025-12-31 | Spread bps | Gap pts | Cost $mm |
|---|---|---|---|---|---|
| ra outdoors | {"BBDC": 54.2, "MAIN": 77.0} | {"BBDC": 64.3, "MAIN": 82.4} | {"BBDC": 675, "MAIN": 675} | 22.8 | 35.1 |
| bpg holdings iv | {"MSDL": 39.9, "BBDC": 62.4} | {"BBDC": 78.0, "MSDL": 78.7} | {"MSDL": 785, "BBDC": 785} | 22.5 | 26.7 |
| ys garments | {"MAIN": 81.1, "KBDC": 91.0} | {"KBDC": 93.0, "MAIN": 84.0} | {"MAIN": 750, "KBDC": 760} | 9.9 | 17.5 |
| gs acquisitionco | {"GSBD": 87.0, "NMFC": 87.4, "MSDL": 88.4, "CGBD": 96.2} | {"CGBD": 100.0, "GSBD": 97.0, "MSDL": 100.0, "NMFC": 100.0, "OBDC": 99.0} | {"GSBD": 525, "NMFC": 525, "MSDL": 525, "CGBD": 525} | 9.2 | 123.3 |
| new era technology | {"CCAP": 73.9, "MFIC": 83.0} | {"CCAP": 100.0, "MFIC": 98.4} | {"CCAP": 625, "MFIC": 640} | 9.1 | 19.6 |
| iqn holding | {"MFIC": 91.1, "CGBD": 99.4, "ARCC": 100.0} | {"ARCC": 100.0, "CGBD": 99.6, "MFIC": 98.5} | {"MFIC": 525, "CGBD": 525, "ARCC": 525} | 8.9 | 19.3 |
| gulf pacific acquisition | {"MAIN": 90.4, "KBDC": 99.0} | {"KBDC": 100.0, "MAIN": 92.3} | {"MAIN": 700, "KBDC": 710} | 8.6 | 27.3 |
| lucky us buyerco | {"TCPC": 92.2, "PSEC": 100.0} | {"TCPC": 98.4} | {"TCPC": 750, "PSEC": 750} | 7.8 | 25.6 |
| gi ranger intermediate | {"OBDC": 76.1, "ARCC": 81.5} | {"ARCC": 94.8, "OBDC": 96.8} | {"OBDC": 600, "ARCC": 600} | 5.4 | 42.0 |
| crewline buyer | {"MFIC": 93.0, "TCPC": 94.0, "GSBD": 95.0, "OCSL": 95.0, "TSLX": 95.3, "OBDC": 98.0} | {"GSBD": 99.0, "MFIC": 100.0, "OBDC": 99.3, "TCPC": 99.6, "TSLX": 100.5} | {"MFIC": 675, "TCPC": 675, "GSBD": 675, "OCSL": 675, "TSLX": 675, "OBDC": 675} | 5.0 | 234.8 |

## Filings
- ARCC: 10-Q filed 2026-10-27 (0001628280-26-067383), period 2026-09-30
- OBDC: 10-Q filed 2026-11-04 (0001655888-26-000069), period 2026-09-30
- GBDC: 10-K filed 2026-11-17 (0001476765-26-000085), period 2026-09-30
- FSK: 10-Q filed 2026-11-05 (0001628280-26-070499), period 2026-09-30
- MAIN: 10-Q filed 2026-11-06 (0001396440-26-000159), period 2026-09-30
- BBDC: 10-Q filed 2026-11-05 (0001379785-26-000040), period 2026-09-30
- BXSL: 10-Q filed 2026-11-04 (0001736035-26-000020), period 2026-09-30
- PSEC: 10-Q filed 2026-11-04 (0001287032-26-000309), period 2026-09-30
- OCSL: 10-K filed 2026-11-17 (0001414932-26-000023), period 2026-09-30
- NMFC: 10-Q filed 2026-11-02 (0001496099-26-000034), period 2026-09-30
- CGBD: 10-Q filed 2026-11-05 (0001544206-26-000068), period 2026-09-30
- SLRC: 10-Q filed 2026-11-03 (0001193125-26-445328), period 2026-09-30
- KBDC: 10-Q filed 2026-11-05 (0001193125-26-449830), period 2026-09-30
- TSLX: 10-Q filed 2026-11-03 (0001193125-26-445299), period 2026-09-30
- GSBD: 10-Q filed 2026-11-05 (0001193125-26-450076), period 2026-09-30
- BCSF: 10-Q filed 2026-11-09 (0001193125-26-453699), period 2026-09-30
- MFIC: 10-Q filed 2026-11-05 (0001193125-26-447829), period 2026-09-30
- CCAP: 10-Q filed 2026-11-09 (0001193125-26-453562), period 2026-09-30
- PFLT: 10-K filed 2026-11-23 (0001193125-26-472327), period 2026-09-30
- MSDL: 10-Q filed 2026-11-05 (0001193125-26-449886), period 2026-09-30
- TCPC: 10-Q filed 2026-11-05 (0001193125-26-448640), period 2026-09-30

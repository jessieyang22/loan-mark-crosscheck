# loan-mark-crosscheck

Pulls the Schedule of Investments from 21 public BDCs' latest SEC filings, standardizes borrower names and loan data across them, and compares how each holder marks the same first-lien loan.

It is an independent side project built with public SEC data only. It is not affiliated with Elimentary or any BDC.

## Why

[Elimentary](https://www.elimentary.com) (YC Fall 2026, New York) builds AI agents that run the monthly middle and back office of private credit funds. Per its [YC page](https://www.ycombinator.com/companies/elimentary), the agents standardize loan data, monitor covenants, reconcile records, and prepare reporting for LPs, fund administrators, and custodians. Its launch post cites the First Brands write-off as the kind of risk that manual, spreadsheet-based operations miss.

Two parts of that are testable with public data:

1. **Standardizing loan data.** Every BDC tags its schedule of investments in XBRL, but each one writes the investment identifier, and even "principal", differently.
2. **Valuation reporting.** The same loan is often held by several funds. When their marks disagree, that is either a data problem or a real difference in view. Either way, someone should look.

## What I built

A Python pipeline (`lmc/`).

1. **Fetch and parse** (`sec.py`, `ixbrl.py`, `bdc.py`). Latest 10-Q or 10-K inline XBRL for ARCC, OBDC, GBDC, FSK, MAIN, BBDC, BXSL, PSEC, OCSL, NMFC, CGBD, SLRC, KBDC, TSLX, GSBD, BCSF, MFIC, CCAP, PFLT, MSDL, and TCPC. Investment-level facts on `InvestmentIdentifierAxis`: fair value, amortized cost, principal, spread. Polite SEC User-Agent, 5 requests per second, local cache. The parser is reused from my earlier [credit-box-mapper](https://github.com/jessieyang22/credit-box-mapper).
2. **Borrower standardization** (`names.py`). 12 BDCs use a structured identifier ("Company | First lien loan"). The borrower comes from a known field, then dba/fka text, punctuation, and legal suffixes (Inc, LLC, Ltd, L.P.) are removed. Role words like Buyer, Bidco, and Holdings are kept, because "Summit Buyer" and "Summit Bidco" are different borrowers. The other 9 write one long free-text string, so the pipeline searches those strings for any borrower already known from the structured BDCs (longest match first, two-word minimum).
3. **Standardized mark** (`build.py`). For each BDC and borrower, first-lien fair value over par, using only "clean" lines where amortized cost / par is between 0.9 and 1.1 and fair value / par is at most 103. That drops lines where "par" is really the full commitment on a delayed-draw or revolver, and lines with foreign-currency par. A naive fair value / par and a fair value / cost mark are kept next to it for comparison.
4. **Cross-holder comparison.** Every borrower held by 2+ BDCs, with the gap between the highest and lowest mark, the spreads (to check it is the same facility), and the prior year-end marks from the same filing.

## Results (September 30, 2026 schedules)

Full output in `samples/report.md` and `samples/shared_borrowers_2026-09-30_top60.csv`.

- 13,413 investment lines across 21 BDCs. 258 borrowers are held first-lien by 2+ BDCs, about $17.9bn of amortized cost across holders.
- **Naive join:** 52 of those 258 borrowers show holders 5+ points apart, and 21 show 10+.
- **After standardizing:** 21 show 5+ points and 7 show 10+. Of the 52 naive gaps, 25 drop under 5 points (17 under 2) and 6 lose their only clean line. About half the "disagreements" were data.
- The biggest single source is how "principal" is tagged. GSBD was the low mark in 13 of the 25 false alarms, because its principal on delayed-draw lines is the whole commitment while fair value covers only the funded part. Fullsteam Operations looks like 77.8 at GSBD vs 96.9 to 99.5 elsewhere on the naive join. On clean lines GSBD is 98.3. Rocket Bidco goes from 84.1 to 99.0 the same way, and its CAD tranche is in local currency.
- **10 borrowers have the same spread at every holder and still differ by 5+ points.** For example, GS Acquisitionco (insightsoftware), 525 bps at all four holders: GSBD 87.0, NMFC 87.4, MSDL 88.4, and CGBD 96.2. At December 31, 2025, all five holders then were at 97 to 100. Crewline Buyer is held by six BDCs at 675 bps and marked 93.0 to 98.0.

## How to run

```bash
python3 -m venv .venv && .venv/bin/pip install requests pandas lxml pytest
.venv/bin/python -m lmc.build     # downloads about 300 MB of filings into data/raw/ the first time
.venv/bin/python -m lmc.report    # writes samples/report.md
.venv/bin/python -m pytest -q
```

## Limits

- Free-text BDCs only match borrowers that a structured BDC also holds, so their unmatched counts are high (for example, PFLT 641 of 716 lines). Shared borrowers between two free-text BDCs are missed.
- Name matching is exact after normalization. "Zeppelin Bidco Limited" and "Zeppelin US Buyer" stay separate on purpose, so some real overlaps are missed.
- Same spread is my proxy for same facility. Maturity is untagged for most structured BDCs, and first-out/last-out splits can share a spread.
- A 5-point gap is not an error. Holders can differ in tranche, purchase date, and valuation provider. This flags loans to look at, not wrong marks.
- Marks are aggregated per BDC and borrower across funded first-lien lines.

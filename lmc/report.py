"""Write samples/report.md from data/processed outputs. `python -m lmc.report`"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "processed"


def main(period="2026-09-30", prior="2025-12-31"):
    pos = pd.read_csv(P / "positions.csv.gz")
    m = pd.read_csv(P / "marks.csv")
    c = pd.read_csv(P / f"shared_borrowers_{period}.csv")
    src = json.loads((P / "sources.json").read_text())
    cur = pos[pos.period == period]
    L = [f"# Loan mark cross-check, {period}", ""]
    L.append(f"Sources: latest 10-Q or 10-K inline XBRL for {len(src)} BDCs (list at the bottom). "
             f"{len(cur):,} investment lines at {period}.")
    L.append("")
    L.append("## Borrower matching")
    tab = pd.crosstab(cur.ticker, cur.matched_by)
    L.append("| BDC | structured | free_text | unmatched |")
    L.append("|---|---|---|---|")
    for t, r in tab.iterrows():
        L.append(f"| {t} | {r.get('structured', 0)} | {r.get('free_text', 0)} | {r.get('unmatched', 0)} |")
    L.append("")
    L.append("## Shared borrowers")
    L.append(f"- Borrowers held first-lien by 2+ BDCs: {len(c)} (amortized cost ${c.total_cost_mm.sum()/1e3:.1f}bn across holders)")
    for col, lab in [("gap_par_pts", "Naive fair value / par"), ("gap_pts", "Standardized mark (clean lines only)")]:
        x = c[c[col].notna()]
        L.append(f"- {lab}: {len(x)} comparable, {(x[col]>=2).sum()} differ by 2+ pts, {(x[col]>=5).sum()} by 5+, {(x[col]>=10).sum()} by 10+ (median gap {x[col].median():.1f})")
    x = c[c.gap_par_pts >= 5]
    L.append(f"- Of the {len(x)} naive 5+ point gaps, {(x.gap_pts < 5).sum()} fall under 5 after standardizing "
             f"({(x.gap_pts < 2).sum()} under 2), and {x.gap_pts.isna().sum()} drop out for lack of a clean line.")
    L.append("")
    s = c[c.same_terms & c.gap_pts.notna() & (c.gap_pts >= 5)]
    prev = m[m.period == prior]
    L.append(f"## Same spread, 5+ point disagreement at {period} ({len(s)})")
    L.append("")
    L.append(f"| Borrower key | Marks {period} | Marks {prior} | Spread bps | Gap pts | Cost $mm |")
    L.append("|---|---|---|---|---|---|")
    for r in s.itertuples():
        q = prev[prev.key == r.key]
        pm = {t: round(v, 1) for t, v in zip(q.ticker, q.mark) if pd.notna(v)}
        L.append(f"| {r.key} | {r.marks} | {json.dumps(pm)} | {r.spreads} | {r.gap_pts} | {r.total_cost_mm} |")
    L.append("")
    L.append("## Filings")
    for t, v in src.items():
        L.append(f"- {t}: {v}")
    (ROOT / "samples" / "report.md").write_text("\n".join(L) + "\n")
    c.head(60).to_csv(ROOT / "samples" / f"shared_borrowers_{period}_top60.csv", index=False)


if __name__ == "__main__":
    main()

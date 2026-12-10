"""Pull the latest schedule of investments for each BDC, standardize borrowers, and compare marks."""
import json, sys
from pathlib import Path
import pandas as pd
from . import sec, bdc, names

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed"
BDCS = ["ARCC", "OBDC", "GBDC", "FSK", "MAIN", "BBDC", "BXSL", "PSEC", "OCSL", "NMFC", "CGBD", "SLRC",
        "KBDC", "TSLX", "GSBD", "BCSF", "MFIC", "CCAP", "PFLT", "MSDL", "TCPC"]


def positions():
    rows, src = [], {}
    for t in BDCS:
        f = sec.filings(t)[0]
        r, _ = bdc.parse_filing(f, max_periods=2)
        for x in r:
            x["filing"] = f"{f['form']} filed {f['date']} ({f['accession']})"
        rows += r
        src[t] = f"{f['form']} filed {f['date']} ({f['accession']}), period {f['report_date']}"
        print(t, len(r), file=sys.stderr, flush=True)
    return pd.DataFrame(rows), src


def standardize(df):
    df = df.copy()
    df["raw_name"] = [names.raw_name(t, i) for t, i in zip(df.ticker, df.ident)]
    df["key"] = [names.norm(n) if isinstance(n, str) else "" for n in df.raw_name]
    index = names.build_index(df.loc[df.key != "", "key"].unique())
    miss = df.key == ""
    df.loc[miss, "key"] = [names.find_in_text(i, index) or "" for i in df.loc[miss, "ident"]]
    df["matched_by"] = ["structured" if isinstance(r, str) and r else ("free_text" if k else "unmatched") for r, k in zip(df.raw_name, df.key)]
    return df


def marks(df):
    """One first-lien mark per (BDC, borrower, period), computed two ways.

    mark_par  = fair value / "principal" tag. This is what a naive pipeline does.
    mark_cost = fair value / amortized cost (USD, funded part only). Off when a loan was bought at a discount.
    mark      = fair value / par on "clean" lines only, where cost/par is 0.9 to 1.1. That keeps funded,
                USD-par loans bought near par, and drops lines where "par" is really a total commitment
                or a foreign-currency amount. This is the standardized mark used for the comparison.
    """
    d = df[(df.seniority == "first_lien") & (df.key != "") & (df.fv > 0) & df.cost.notna() & (df.cost > 0)].copy()
    d["par"] = d.principal.where(d.principal > 0)
    d["sp_x_cost"] = d.spread_bps * d.cost
    d["cost_w_sp"] = d.cost.where(d.spread_bps.notna(), 0)
    d["fv_with_par"] = d.fv.where(d.par.notna(), 0)
    d["clean"] = d.par.notna() & (d.cost / d.par).between(0.9, 1.1) & (d.fv / d.par <= 1.03)  # >103 is almost always FX par
    d["fv_clean"] = d.fv.where(d.clean, 0)
    d["par_clean"] = d.par.where(d.clean, 0)
    g = d.groupby(["key", "ticker", "period"]).agg(fv=("fv", "sum"), cost=("cost", "sum"), par=("par", "sum"),
                                                  fv_with_par=("fv_with_par", "sum"), n_lines=("fv", "size"),
                                                  fv_clean=("fv_clean", "sum"), par_clean=("par_clean", "sum"),
                                                  n_clean=("clean", "sum"),
                                                  sp=("sp_x_cost", "sum"), csp=("cost_w_sp", "sum")).reset_index()
    g["mark"] = (100 * g.fv_clean / g.par_clean).where(g.par_clean > 0)
    g["mark_cost"] = 100 * g.fv / g.cost
    g["mark_par"] = (100 * g.fv_with_par / g.par).where(g.par > 0)
    g["spread_bps"] = (g.sp / g.csp).where(g.csp > 0)
    return g.drop(columns=["sp", "csp", "fv_with_par", "fv_clean", "par_clean"])


def _gap(x, col):
    v = x[col].dropna()
    return round(v.max() - v.min(), 1) if len(v) >= 2 else None


def compare(m, period):
    cur = m[m.period == period]
    multi = cur.groupby("key").filter(lambda x: x.ticker.nunique() >= 2)
    out = []
    for k, x in multi.groupby("key"):
        x = x.sort_values(["mark", "mark_cost"])
        sp = x.spread_bps.dropna()
        same = bool(len(sp) == len(x) and sp.max() - sp.min() <= 25)  # maturity is untagged for most structured BDCs
        out.append(dict(key=k, n_holders=x.ticker.nunique(), same_terms=same,
                        gap_pts=_gap(x, "mark"), gap_cost_pts=_gap(x, "mark_cost"), gap_par_pts=_gap(x, "mark_par"),
                        marks=json.dumps({r.ticker: (None if pd.isna(r.mark) else round(r.mark, 1)) for r in x.itertuples()}),
                        low_holder=x.iloc[0].ticker, high_holder=x.iloc[-1].ticker,
                        marks_cost=json.dumps({r.ticker: round(r.mark_cost, 1) for r in x.itertuples()}),
                        marks_par=json.dumps({r.ticker: (None if pd.isna(r.mark_par) else round(r.mark_par, 1)) for r in x.itertuples()}),
                        spreads=json.dumps({r.ticker: (None if pd.isna(r.spread_bps) else int(round(r.spread_bps))) for r in x.itertuples()}),
                        total_cost_mm=round(x.cost.sum() / 1e6, 1)))
    return pd.DataFrame(out).sort_values(["gap_pts", "gap_par_pts"], ascending=False)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df, src = positions()
    df = standardize(df)
    df.to_csv(OUT / "positions.csv.gz", index=False)
    m = marks(df)
    m.to_csv(OUT / "marks.csv", index=False)
    period = m.period.max()
    cmp_ = compare(m, period)
    cmp_.to_csv(OUT / f"shared_borrowers_{period}.csv", index=False)
    (OUT / "sources.json").write_text(json.dumps(src, indent=1))
    return df, m, cmp_


if __name__ == "__main__":
    main()

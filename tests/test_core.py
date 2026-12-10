import pandas as pd
from lmc import names, build


def test_norm_strips_legal_suffix_and_dba():
    assert names.norm("GS Acquisitionco, Inc. (dba insightsoftware)") == "gs acquisitionco"
    assert names.norm("Fullsteam Operations, LLC") == "fullsteam operations"
    assert names.norm("1596213 B.C. Ltd.") == "1596213 b c"


def test_norm_keeps_role_words_so_different_borrowers_stay_apart():
    assert names.norm("Summit Buyer, LLC") != names.norm("Summit Bidco, Inc. (Canada)")


def test_raw_name_formats():
    assert names.raw_name("ARCC", "ACP Avenu Midco LLC | First lien senior secured loan 1") == "ACP Avenu Midco LLC"
    assert names.raw_name("BXSL", "Corfin Holdings, Inc. 2 | Non-Affiliated Issuer") == "Corfin Holdings, Inc."
    assert names.raw_name("CGBD", "Software | Credit Fund | First Lien Debt | Cority Software Inc. (Canada) | Software") == "Cority Software Inc. (Canada)"
    assert names.raw_name("KBDC", "Debt Investments - Aerospace & defense - Aviation Concepts, LLC - First lien") == "Aviation Concepts, LLC"
    assert names.raw_name("TSLX", "Debt Investments Business Services Artisan Bidco") is None


def test_find_in_text_longest_match():
    idx = names.build_index(["fullsteam operations", "media holdings", "streamland media holdings"])
    t = "Debt Investments Media Streamland Media Holdings LLC Sr Secured"
    assert names.find_in_text(t, idx) == "streamland media holdings"


def _row(t, key, fv, cost, par, sp=500):
    return dict(ticker=t, key=key, period="2026-09-30", seniority="first_lien", fv=fv, cost=cost, principal=par, spread_bps=sp)


def test_commitment_par_is_dropped_from_standardized_mark():
    df = pd.DataFrame([
        _row("A", "x co", 99.0, 100.0, 100.0),
        _row("B", "x co", 98.0, 99.0, 100.0),
        _row("B", "x co", 10.0, 10.0, 60.0),   # delayed draw: par is the whole commitment
    ])
    m = build.marks(df)
    b = m[m.ticker == "B"].iloc[0]
    assert round(b.mark_par, 1) == 67.5      # naive
    assert round(b.mark, 1) == 98.0          # clean line only
    c = build.compare(m, "2026-09-30").iloc[0]
    assert c.gap_par_pts > 30 and c.gap_pts == 1.0 and c.same_terms


def test_fx_par_line_dropped():
    df = pd.DataFrame([_row("A", "y co", 113.0, 108.0, 100.0), _row("B", "y co", 100.0, 100.0, 100.0)])
    m = build.marks(df)
    assert pd.isna(m[m.ticker == "A"].iloc[0].mark)

"""Borrower name standardization across BDC schedule-of-investment identifiers.

Each BDC writes its XBRL investment identifier differently. Some are pipe-delimited
("Company | First lien loan"), others are one long string ("Debt Investments Aerospace
& Defense Company Investment First Lien ..."). Step 1 pulls the borrower from the
structured formats. Step 2 finds those known borrowers inside the free-text formats.
"""
import re

# ticker -> how to pull the borrower from a structured identifier
PIPE_FIELD = {"ARCC": 0, "OBDC": 0, "GBDC": 0, "FSK": 0, "MAIN": 0, "BBDC": 0, "BXSL": 0,
              "PSEC": 0, "OCSL": 0, "NMFC": 0, "CGBD": -2, "SLRC": 2}
DASH_FIELD = {"KBDC": 2}
FREE_TEXT = {"TSLX", "GSBD", "BCSF", "MFIC", "CCAP", "PFLT", "MSDL", "TCPC"}



def raw_name(ticker: str, ident: str):
    if ticker in PIPE_FIELD:
        parts = [p.strip() for p in ident.split("|")]
        i = PIPE_FIELD[ticker]
        if len(parts) < 3 and ticker in ("CGBD", "SLRC"):
            return None
        if ticker == "SLRC" and not re.search(r"loan|debt", parts[0], re.I):
            return None  # equity rows use a different column order
        if len(parts) <= abs(i):
            return None
        name = parts[i]
        if ticker in ("BXSL",):
            name = re.sub(r"\s+\d+$", "", name)
        return name
    if ticker in DASH_FIELD:
        parts = [p.strip() for p in ident.split(" - ")]
        i = DASH_FIELD[ticker]
        return parts[i] if len(parts) > i else None
    return None


def norm(name: str) -> str:
    """Lowercase key with dba/fka parentheticals, punctuation and legal suffixes removed."""
    if not name:
        return ""
    s = name.lower()
    s = re.sub(r"\((?:f/k/a|fka|dba|d/b/a|aka|formerly)[^)]*\)", " ", s)
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"\s(f/k/a|fka|dba|d/b/a)\s.*$", " ", s)
    s = s.replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\s(inc|llc|lp|ltd|limited|corp|corporation|co|company|lux|sarl|gmbh|bv|plc|l l c|l p|s a r l|canada|uk|us)$", "", s).strip()
    return s


def build_index(keys):
    """Keys usable for substring search in free text: at least 2 words and 8 chars, to avoid generic hits."""
    good = [k for k in keys if k and len(k.split()) >= 2 and len(k) >= 8]
    return sorted(set(good), key=len, reverse=True)


def find_in_text(ident: str, index):
    t = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", ident.lower().replace("&", " and "))) + " "
    for k in index:
        if f" {k} " in t:
            return k
    return None

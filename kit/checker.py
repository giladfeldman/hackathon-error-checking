"""Works out p values from test results, and compares them with the reported ones. No packages needed.

    python kit/checker.py kit/paper-A.txt          every result in a text file
    python kit/checker.py "t(28) = 2.10, p = .045"  one result; also F(2, 57) = 3.02, r(38) = .27, chi2(1, N = 90) = 3.20

The same idea as statcheck (https://statcheck.io) and ESCImate (https://escimate.app), much simpler: it reads fewer ways of writing a result,
and it knows nothing about the rest of the paper. For your own papers use those two.
"""
import math
import re
import sys
from pathlib import Path

ONE = re.compile(r"(?P<kind>t|F|r|chi2|χ2)(?:\((?P<a>\d+)(?:, ?(?:(?P<b>\d+)|N ?= ?\d+))?\)|(?P<c>\d+)(?:,(?P<d>\d+))?) ?= ?(?P<x>[-−]?\d*\.?\d+)(?:, ?p ?(?P<how>[<=>]) ?0?(?P<p>\.\d+))?")


def _fraction(a, b, x):
    """The continued fraction of the incomplete beta function (Lentz's method)."""
    tiny, c = 1e-300, 1.0
    d = 1 / ((1 - (a + b) * x / (a + 1)) or tiny)
    h = d
    for m in range(1, 1000):
        for n in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)), -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 / ((1 + n * d) or tiny)
            c = (1 + n / c) or tiny
            h *= c * d
        if abs(c * d - 1) < 1e-13:
            break
    return h


def beta(a, b, x):
    """The regularised incomplete beta function."""
    if x <= 0 or x >= 1:
        return float(x >= 1)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x))
    return front * _fraction(a, b, x) / a if x < (a + 1) / (a + b + 2) else 1 - front * _fraction(b, a, 1 - x) / b


def chi_upper(k, x):
    """P(chi-square with k degrees of freedom > x), by the series of the incomplete gamma function."""
    if x <= 0:
        return 1.0
    a, z = k / 2, x / 2
    term = total = 1 / a
    n = a
    while term > total * 1e-16:
        n += 1
        term *= z / n
        total += term
    return max(0.0, 1 - total * math.exp(-z + a * math.log(z) - math.lgamma(a)))


def p_value(kind, df1, df2, x):
    """Two-sided for t and r; F and chi-square as they are."""
    x = abs(x)
    if kind == "t":
        return beta(df1 / 2, .5, df1 / (df1 + x * x))
    if kind == "F":
        return beta(df2 / 2, df1 / 2, df2 / (df2 + df1 * x))
    if kind == "r":
        return beta(df1 / 2, .5, 1 - x * x) if x < 1 else 0.0
    return chi_upper(df1, x)


def read(text):
    """Every test result in the text: dicts with the words of the result, the reported p, the one worked out, and what to say about it."""
    out = []
    for m in ONE.finditer(text):
        kind, df1, df2, x = m["kind"].replace("χ2", "chi2"), int(m["a"] or m["c"]), int(m["b"] or m["d"] or 0), m["x"].replace("−", "-")
        if (kind == "F") != bool(df2):
            continue
        half, v = .5 * 10 ** -len(x.partition(".")[2]), abs(float(x))
        low, mid, high = (p_value(kind, df1, df2, w) for w in (v + half, v, max(0, v - half)))     # the printed statistic was rounded, so a range is fair
        r = {"text": m[0], "line": text[:m.start()].count("\n"), "p": mid, "says": ""}
        out.append(r)
        if not m["p"]:
            continue
        said, step = float(m["p"]), .5 * 10 ** -(len(m["p"]) - 1)

        def fits(share):
            return low * share < said if m["how"] == "<" else high * share > said if m["how"] == ">" else low * share - step <= said <= high * share + step
        if fits(1):
            r["says"] = "fits"
        elif kind in ("t", "r") and fits(.5) or kind == "F" and df1 == 1 and fits(.5):
            r["says"] = "ONE-SIDED?"
        else:
            r["says"] = "DOES NOT FIT, and crosses .05" if m["how"] == "=" and (said <= .05) != (mid <= .05) else "DOES NOT FIT"
    return out


def three(p):
    return "< .001" if p < .0005 else f"= {p:.3f}".replace("0.", ".")


def report(text):
    """What the program says about a text, as lines."""
    rows, lines = read(text), text.splitlines()
    out = []
    for r in rows:
        number = re.match(r"\s*(\d+)\.", lines[r["line"]])
        mark = f"   <-- {r['says']}" if r["says"] not in ("", "fits") else ""
        out.append(f"{number[1] + '.' if number else '':>4} {r['text']:<36} worked out: p {three(r['p']):<7}{mark}")
    flags = sum(r["says"] not in ("", "fits") for r in rows)
    return [*out, f"{len(rows)} results read, {flags} flagged."]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = " ".join(sys.argv[1:])
    if not a:
        sys.exit(__doc__)
    f = Path(a)
    print("\n".join(report(f.read_text(encoding="utf-8") if len(a) < 250 and f.is_file() else a)))

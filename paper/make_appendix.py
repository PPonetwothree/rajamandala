"""Write paper/appendix.md from the analysis result files, so appendix tables never drift from the results.

    python paper/make_appendix.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "analysis" / "results"


def section(md: str, heading: str) -> str:
    """The text under a '## heading' (up to the next '## '), from a results file."""
    m = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", md, flags=re.S | re.M)
    if not m:
        raise ValueError(f"missing section: {heading}")
    return m.group(1).strip()


def tables(text: str) -> list[str]:
    """Markdown pipe tables in a block of text."""
    out, cur = [], []
    for line in text.splitlines():
        if line.startswith("|"):
            cur.append(line)
        elif cur:
            out.append("\n".join(cur))
            cur = []
    if cur:
        out.append("\n".join(cur))
    return out


def main() -> None:
    sens = (RES / "05_sensitivity.md").read_text()
    val = (RES / "11_validation.md").read_text()
    sc = (RES / "08_synthetic_control.md").read_text()
    cases = (RES / "12_case_studies.md").read_text()
    fc = (RES / "09_forecast.md").read_text()
    lp = (RES / "10_link_prediction.md").read_text()
    iv = (RES / "07_iv_loans_votes.md").read_text()
    net = (RES / "06_network.md").read_text()

    parts = [
        "# Appendix",
        "",
        "Every table below is copied by script (`paper/make_appendix.py`) from the files in "
        "`analysis/results/`, which the analysis scripts write. Country codes are ISO 3166-1 alpha-3.",
        "",
        "## A. Sensitivity of the 2021 ranking",
        "",
        tables(section(sens, "Alternative choices"))[0],
        "",
        ": Table A1. Rank correlation with the published ranking under alternative choices.",
        "",
        tables(section(sens, "Leaving out one indicator at a time"))[0],
        "",
        ": Table A2. Leaving out one indicator at a time.",
        "",
        "## B. Instrumental-variable estimates",
        "",
        tables(section(iv, "Main specification"))[0],
        "",
        ": Table B1. Effect of +1 log-point Chinese lending (previous year), main specification.",
        "",
        tables(section(iv, "With a separate trend by borrowing frequency"))[0],
        "",
        ": Table B2. With a separate linear trend for frequent and rare borrowers.",
        "",
        "## C. Synthetic controls by switcher",
        "",
    ]
    for heading, label in (("Chinese-financed projects (3-year sum)", "Chinese-financed projects"),
                           ("Chinese official finance, loans and grants, % of GDP (3-year average)", "Chinese official finance"),
                           ("Share of imports from China", "imports from China"),
                           ("UN vote agreement with China", "UN agreement with China")):
        t = tables(section(sc, heading))
        parts += [t[1], "", f": Table C. Synthetic controls for {label}: fit before the switch, average gap after, placebo p-value and main donors.", ""]
    parts += [
        "## D. Agreement with FBIC by year",
        "",
        tables(section(val, "1. Agreement with an independent measure (Pardee FBIC)"))[0],
        "",
        ": Table D1. Rank correlation across countries between Rajamandala and FBIC.",
        "",
        "## E. Voting-bloc polarization",
        "",
        tables(section(net, "Polarization"))[0],
        "",
        ": Table E1. Average UN vote agreement within and between China's bloc and the US bloc.",
        "",
        "## F. Case studies",
        "",
    ]
    for iso in ("PAK", "KHM", "KEN", "LKA", "AUS"):
        sec = section(cases, iso)
        intro = sec.splitlines()[0]
        parts += [f"**{iso}.** {intro}", "", tables(sec)[0], ""]
    parts += [
        "## G. Forecasting and link prediction",
        "",
        tables(section(fc, "How good is it?"))[0],
        "",
        ": Table G1. Out-of-time forecast accuracy of the China-minus-US lean, three years ahead.",
        "",
        tables(lp)[0],
        "",
        ": Table G2. Out-of-time link prediction on the UN voting backbone (2019 to 2024).",
        "",
    ]
    (ROOT / "paper" / "appendix.md").write_text("\n".join(parts) + "\n")
    print("wrote paper/appendix.md")


if __name__ == "__main__":
    main()

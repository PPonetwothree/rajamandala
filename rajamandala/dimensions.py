"""The dimensions of influence and the indicators that feed each one.

Specs share the same structure:
    DIMENSIONS           China's influence (8 dimensions)
    US_DIMENSIONS        the US equivalent, for the dimensions where comparable data exists
    CHINA_LIKE_FOR_LIKE  China, restricted to the indicators that have a US counterpart
COMMON_DIMENSIONS are those present in both, so China and US scores can be compared like for like.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Indicator:
    name: str
    description: str
    log_transform: bool = False  # used by min-max normalization only
    higher_is_more_influence: bool = True
    scale: str = "rank"  # "rank": percentile within year; "raw": already 0-1 (e.g. a yes/no flag)


DIMENSIONS: dict[str, list[Indicator]] = {
    "economic": [
        Indicator("imports_from_china_share", "Imports from China as % of total imports"),
        Indicator("exports_to_china_gdp", "Exports to China as % of GDP"),
    ],
    "financial": [
        Indicator("chinese_loans_gdp", "Chinese loans as % of GDP (5-year sum; AidData)", log_transform=True),
        Indicator("chinese_debt_share", "China's share of public external debt (World Bank IDS)"),
        Indicator("chinese_fdi_gdp", "Chinese FDI stock as % of GDP (IMF DIP)", log_transform=True),
    ],
    "infrastructure": [
        Indicator("bri_projects", "Chinese-financed infrastructure projects (5-year count)", log_transform=True),
        Indicator("port_projects", "Chinese-financed port projects (5-year count; AidData titles)"),
    ],
    "technology": [
        Indicator("telecom_projects", "Chinese-financed telecom/ICT projects (5-year count; AidData)"),
    ],
    "security": [
        Indicator("arms_imports_china_share", "Share of arms imports from China (SIPRI TIV, 5-year sum)"),
        Indicator("joint_exercises", "Exercises with the PLA (5-year count; NDU, manual download)"),
    ],
    "diplomatic": [
        Indicator("unga_vote_similarity", "UNGA vote agreement with China"),
        Indicator("recognizes_prc", "Recognizes Beijing rather than Taipei", scale="raw"),
        Indicator("high_level_visits", "Political visits in both directions (3-year sum; AidData)"),
    ],
    "institutional": [
        Indicator("shared_memberships", "Memberships of SCO, BRICS, AIIB, FOCAC (RCEP is ASEAN-centred, not counted)"),
    ],
    "soft_power": [
        Indicator("confucius_per_million", "Active Confucius Institutes per million people (AidData list)"),
        Indicator("students_in_china", "Students studying in China per million people (AidData)"),
        Indicator("media_partnerships", "Chinese media content-sharing deals (5-year sum; AidData)"),
        Indicator("media_tone", "Tone of national media coverage of China (GDELT)"),
    ],
}

US_DIMENSIONS: dict[str, list[Indicator]] = {
    "economic": [
        Indicator("imports_from_us_share", "Imports from the US as % of total imports"),
        Indicator("exports_to_us_gdp", "Exports to the US as % of GDP"),
    ],
    "financial": [
        Indicator("us_fdi_gdp", "US FDI stock as % of GDP (IMF DIP)", log_transform=True),
    ],
    "security": [
        Indicator("arms_imports_us_share", "Share of arms imports from the US (SIPRI TIV, 5-year sum)"),
    ],
    "diplomatic": [
        Indicator("unga_vote_similarity_us", "UNGA vote agreement with the US"),
    ],
    "institutional": [
        Indicator("us_memberships", "NATO membership and major non-NATO ally status"),
    ],
}

# For each US indicator, the matching China indicator, so the two scores rest on the same evidence.
_LIKE_FOR_LIKE = {
    "imports_from_china_share", "exports_to_china_gdp", "chinese_fdi_gdp",
    "arms_imports_china_share", "unga_vote_similarity", "shared_memberships",
}
CHINA_LIKE_FOR_LIKE: dict[str, list[Indicator]] = {
    dim: [i for i in DIMENSIONS[dim] if i.name in _LIKE_FOR_LIKE] for dim in US_DIMENSIONS
}

COMMON_DIMENSIONS = [d for d in US_DIMENSIONS if d in DIMENSIONS]


def all_indicators(spec: dict[str, list[Indicator]] = DIMENSIONS) -> list[str]:
    return [ind.name for inds in spec.values() for ind in inds]


def restrict(spec: dict[str, list[Indicator]], dims: list[str]) -> dict[str, list[Indicator]]:
    return {d: spec[d] for d in dims if d in spec}

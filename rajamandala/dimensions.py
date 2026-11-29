"""The dimensions of influence and the indicators that feed each one.

Two specs share the same structure:
    DIMENSIONS     China's influence (8 dimensions; filled in as sources are added)
    US_DIMENSIONS  the US equivalent, for the dimensions where comparable data exists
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
        Indicator("chinese_loans_gdp", "Chinese loans as % of GDP (5-year sum)", log_transform=True),
        Indicator("chinese_debt_share", "Chinese share of external public debt"),
        Indicator("chinese_fdi_stock", "Chinese FDI stock, constant 2020 USD", log_transform=True),
    ],
    "infrastructure": [
        Indicator("bri_projects", "Chinese-financed infrastructure projects (5-year count)", log_transform=True),
        Indicator("chinese_run_ports", "Ports operated or built by Chinese firms"),
    ],
    "technology": [
        Indicator("huawei_5g_contracts", "Huawei/ZTE 5G and core network contracts"),
        Indicator("safe_city_deals", "Surveillance and safe-city projects"),
    ],
    "security": [
        Indicator("arms_imports_china_share", "Share of arms imports from China (SIPRI TIV, 5-year sum)"),
        Indicator("joint_exercises", "Joint military exercises with the PLA"),
    ],
    "diplomatic": [
        Indicator("unga_vote_similarity", "UNGA vote agreement with China"),
        Indicator("recognizes_prc", "Recognizes Beijing rather than Taipei", scale="raw"),
        Indicator("high_level_visits", "Head-of-state and minister visits"),
        Indicator("partnership_tier", "Tier of China's partnership label, 0-5"),
    ],
    "institutional": [
        Indicator("shared_memberships", "Memberships of SCO, BRICS, AIIB, RCEP, FOCAC"),
    ],
    "soft_power": [
        Indicator("confucius_institutes", "Confucius Institutes and classrooms"),
        Indicator("students_in_china", "Students studying in China", log_transform=True),
        Indicator("media_tone", "Average GDELT tone of China coverage"),
    ],
}

US_DIMENSIONS: dict[str, list[Indicator]] = {
    "economic": [
        Indicator("imports_from_us_share", "Imports from the US as % of total imports"),
        Indicator("exports_to_us_gdp", "Exports to the US as % of GDP"),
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

COMMON_DIMENSIONS = [d for d in US_DIMENSIONS if d in DIMENSIONS]


def all_indicators(spec: dict[str, list[Indicator]] = DIMENSIONS) -> list[str]:
    return [ind.name for inds in spec.values() for ind in inds]


def restrict(spec: dict[str, list[Indicator]], dims: list[str]) -> dict[str, list[Indicator]]:
    return {d: spec[d] for d in dims if d in spec}

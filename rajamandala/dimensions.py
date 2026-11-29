"""The 8 dimensions of influence and the indicators that feed each one."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Indicator:
    name: str
    description: str
    log_transform: bool = False  # skewed money values are logged before normalizing
    higher_is_more_influence: bool = True


DIMENSIONS: dict[str, list[Indicator]] = {
    "economic": [
        Indicator("imports_from_china_share", "Imports from China as % of total imports"),
        Indicator("exports_to_china_gdp", "Exports to China as % of GDP"),
    ],
    "financial": [
        Indicator("chinese_loans_gdp", "Chinese loans as % of GDP", log_transform=True),
        Indicator("chinese_debt_share", "Chinese share of external public debt"),
        Indicator("chinese_fdi_stock", "Chinese FDI stock, constant 2020 USD", log_transform=True),
    ],
    "infrastructure": [
        Indicator("bri_projects", "Count of BRI projects", log_transform=True),
        Indicator("chinese_run_ports", "Ports operated or built by Chinese firms"),
    ],
    "technology": [
        Indicator("huawei_5g_contracts", "Huawei/ZTE 5G and core network contracts"),
        Indicator("safe_city_deals", "Surveillance and safe-city projects"),
    ],
    "security": [
        Indicator("arms_imports_china_share", "Share of arms imports from China (SIPRI TIV)"),
        Indicator("joint_exercises", "Joint military exercises with the PLA"),
    ],
    "diplomatic": [
        Indicator("unga_vote_similarity", "UNGA vote agreement with China"),
        Indicator("high_level_visits", "Head-of-state and minister visits"),
        Indicator("partnership_tier", "Tier of China's partnership label, 0-5"),
    ],
    "institutional": [
        Indicator("shared_memberships", "Shared SCO, BRICS+, AIIB, RCEP, FOCAC memberships"),
    ],
    "soft_power": [
        Indicator("confucius_institutes", "Confucius Institutes and classrooms"),
        Indicator("students_in_china", "Students studying in China", log_transform=True),
        Indicator("media_tone", "Average GDELT tone of China coverage"),
    ],
}


def all_indicators() -> list[str]:
    return [ind.name for inds in DIMENSIONS.values() for ind in inds]

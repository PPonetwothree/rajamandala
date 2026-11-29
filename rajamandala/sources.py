"""Registry of data sources. Each loader in pipeline/loaders/ registers against an entry here.

Coverage years are approximate; confirm each during Phase 1.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    key: str
    name: str
    dimensions: tuple[str, ...]
    coverage: str
    access: str  # api | bulk | hand-built


SOURCES = [
    Source("comtrade", "UN Comtrade", ("economic",), "1990s-present", "api"),
    Source("imf_dots", "IMF Direction of Trade Statistics", ("economic",), "1980-present", "api"),
    Source("aiddata", "AidData Global Chinese Development Finance", ("financial", "infrastructure"), "2000-2021", "bulk"),
    Source("bu_gdp", "Boston University Global China databases", ("financial",), "2000-present", "bulk"),
    Source("aei_cgit", "AEI China Global Investment Tracker", ("financial", "infrastructure"), "2005-present", "bulk"),
    Source("wb_ids", "World Bank International Debt Statistics / WDI", ("financial",), "1970-present", "api"),
    Source("sipri", "SIPRI Arms Transfers Database", ("security",), "1950-present", "bulk"),
    Source("unga", "Voeten UNGA Voting Data", ("diplomatic",), "1946-present", "bulk"),
    Source("mfa", "China MFA press transcripts", ("diplomatic", "soft_power"), "2000s-present", "bulk"),
    Source("gdelt", "GDELT Events and GKG (BigQuery)", ("diplomatic", "soft_power"), "1979-present", "api"),
    Source("memberships", "SCO, BRICS+, AIIB, RCEP, FOCAC memberships", ("institutional",), "2000-2025", "hand-built"),
    Source("taiwan", "Taiwan recognition switches", ("diplomatic",), "2000-2025", "hand-built"),
    Source("aspi_tech", "ASPI Mapping China's Tech Giants", ("technology",), "2000s-present", "bulk"),
    Source("cables", "TeleGeography Submarine Cable Map", ("technology",), "current", "bulk"),
    Source("confucius", "Confucius Institutes; UNESCO student flows", ("soft_power",), "2004-present", "bulk"),
    Source("fbic", "Pardee FBIC index (validation only)", (), "1960s-present", "bulk"),
    Source("vdem", "V-Dem (controls)", (), "1900-present", "bulk"),
]

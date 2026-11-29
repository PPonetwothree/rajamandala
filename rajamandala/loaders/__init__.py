"""One module per data source. Each has download() (raw files, untouched) and load() (tidy DataFrame).

ALL lists the sources `python -m rajamandala.build` downloads (fbic is for validation only). Two are opt-in:
gdelt (rate-limited, run separately) and ndu (manual download; see loaders/ndu.py).
"""

from . import aiddata, aiddata_gpd, comtrade, fbic, gdelt, imf, ndu, sipri, unga, worldbank

ALL = {
    "unga": unga, "aiddata": aiddata, "aiddata_gpd": aiddata_gpd, "comtrade": comtrade,
    "worldbank": worldbank, "sipri": sipri, "imf": imf, "ndu": ndu,
    "fbic": fbic,  # validation only (analysis/11_validation.py); never feeds the index
}

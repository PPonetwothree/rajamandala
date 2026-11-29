"""One module per data source. Each has download() (raw files, untouched) and load() (tidy DataFrame)."""

from . import aiddata, comtrade, sipri, unga, worldbank

ALL = {"unga": unga, "aiddata": aiddata, "comtrade": comtrade, "worldbank": worldbank, "sipri": sipri}

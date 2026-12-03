"""Get public ERA5 pressure series via the Open-Meteo archive API."""
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

SITES={"denver":(39.86,-104.67),"boston":(42.36,-71.01),"phoenix":(33.43,-112.01)}
directory=Path("weather")
if __name__=="__main__":
    directory.mkdir(exist_ok=True)
    for site,(lat,lon) in SITES.items():
        args=urlencode(dict(latitude=lat,longitude=lon,start_date="2024-01-01",end_date="2024-12-31",
                            hourly="surface_pressure",models="era5",timezone="GMT"))
        with urlopen("https://archive-api.open-meteo.com/v1/archive?"+args,timeout=40) as fp:
            (directory/(site+".json")).write_bytes(fp.read())

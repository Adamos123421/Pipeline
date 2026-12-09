from datetime import datetime, timezone

import pandas as pd
from pyproj import Transformer

from qualite_air.config import FUSEAU_SOURCE

COLONNES = ["station", "nom_station", "commune", "polluant", "valeur",
            "debut", "valide", "lon", "lat", "source", "collecte_le"]

_L93_VERS_GPS = Transformer.from_crs("EPSG:2154", "EPSG:4326", always_xy=True)


def lambert93_vers_gps(x, y):
    return _L93_VERS_GPS.transform(x, y)


def vers_utc(dates: pd.Series, fuseau: str = FUSEAU_SOURCE) -> pd.Series:
    return (dates.dt.tz_localize(fuseau, ambiguous="NaT", nonexistent="shift_forward")
                 .dt.tz_convert("UTC"))


def _schema_commun(df, polluant, debut, lon, lat, source) -> pd.DataFrame:
    mesures = pd.DataFrame({
        "station": df["code_station"],
        "nom_station": df["nom_station"],
        "commune": df["nom_com"],
        "polluant": polluant,
        "valeur": pd.to_numeric(df["valeur"], errors="coerce"),
        "debut": debut,
        "valide": df["statut_valid"].astype(str).str.lower() == "t",
        "lon": lon,
        "lat": lat,
        "source": source,
        "collecte_le": datetime.now(timezone.utc),
    })
    return mesures.dropna(subset=["debut"])[COLONNES]


def mettre_en_forme_72h(df: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(df["date_debut"], format="mixed", dayfirst=False)
    lon, lat = lambert93_vers_gps(df["x_l93"].to_numpy(), df["y_l93"].to_numpy())
    return _schema_commun(df, df["nom_poll"], vers_utc(dates), lon, lat, "atmo_72h")


def mettre_en_forme_annuel(df: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(df["date_debut"], format="%d/%m/%Y %H:%M")
    return _schema_commun(df, df["nom_polluant"], vers_utc(dates),
                          df["x_wgs84"], df["y_wgs84"], "atmo_annuel")
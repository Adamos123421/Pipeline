from datetime import datetime, timezone

import pandas as pd
import requests
from psycopg2.extras import execute_values

from qualite_air.chargement import connexion
from qualite_air.config import (JOURS_PASSES_METEO, OPEN_METEO,
                                STATIONS_PAR_APPEL, VARIABLES_METEO)

COLONNES = ["station", "heure", *VARIABLES_METEO.values(), "source"]

_STATIONS = """
    SELECT DISTINCT ON (station) station, lat, lon
    FROM mesures
    WHERE source LIKE 'atmo%' AND lat IS NOT NULL AND lon IS NOT NULL
    ORDER BY station, debut DESC
"""

_REQUETE = f"""
    INSERT INTO meteo ({", ".join(COLONNES)})
    VALUES %s
    ON CONFLICT (station, heure) DO UPDATE
    SET {", ".join(f"{c} = EXCLUDED.{c}" for c in VARIABLES_METEO.values())},
        source = EXCLUDED.source,
        collecte_le = now()
    RETURNING (xmax = 0)
"""


def lire_stations() -> pd.DataFrame:
    with connexion() as conn, conn.cursor() as cur:
        cur.execute(_STATIONS)
        return pd.DataFrame(cur.fetchall(), columns=["station", "lat", "lon"])


def telecharger_meteo(stations: pd.DataFrame,
                      jours_passes: int = JOURS_PASSES_METEO) -> pd.DataFrame:
    """Météo horaire des derniers jours à la position de chaque station."""
    morceaux = []
    for i in range(0, len(stations), STATIONS_PAR_APPEL):
        lot = stations.iloc[i:i + STATIONS_PAR_APPEL]
        params = {
            "latitude": ",".join(f"{v:.5f}" for v in lot["lat"]),
            "longitude": ",".join(f"{v:.5f}" for v in lot["lon"]),
            "hourly": ",".join(VARIABLES_METEO),
            "past_days": jours_passes,
            "forecast_days": 1,
            "wind_speed_unit": "ms",
            "timezone": "GMT",
        }
        reponse = requests.get(OPEN_METEO, params=params, timeout=60)
        reponse.raise_for_status()
        resultats = reponse.json()
        # Une seule position renvoie un objet, plusieurs renvoient une liste.
        if isinstance(resultats, dict):
            resultats = [resultats]
        for station, resultat in zip(lot["station"], resultats):
            horaire = resultat["hourly"]
            df = pd.DataFrame({VARIABLES_METEO[v]: horaire.get(v)
                               for v in VARIABLES_METEO})
            df["heure"] = pd.to_datetime(horaire["time"]).tz_localize("UTC")
            df["station"] = station
            morceaux.append(df)
    if not morceaux:
        return pd.DataFrame(columns=COLONNES)
    meteo = pd.concat(morceaux, ignore_index=True)
    meteo["source"] = "open_meteo"
    # On ne garde que les heures passées : les prévisions viendront à part.
    return meteo[meteo["heure"] <= datetime.now(timezone.utc)][COLONNES]


def ecrire_meteo(meteo: pd.DataFrame, taille_lot: int = 5000) -> int:
    lignes = [
        tuple(None if pd.isna(v) else v for v in ligne)
        for ligne in meteo.assign(heure=meteo["heure"].dt.to_pydatetime())
                          .itertuples(index=False, name=None)
    ]
    nouvelles = 0
    with connexion() as conn, conn.cursor() as cur:
        for i in range(0, len(lignes), taille_lot):
            resultats = execute_values(cur, _REQUETE, lignes[i:i + taille_lot],
                                       page_size=1000, fetch=True)
            nouvelles += sum(1 for (insere,) in resultats if insere)
    return nouvelles


def collecter_meteo() -> int:
    return ecrire_meteo(telecharger_meteo(lire_stations()))

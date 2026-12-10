from datetime import datetime, timezone

import pandas as pd
import requests

from qualite_air.chargement import connexion, ecrire_en_base
from qualite_air.config import (MARGE_ZONE, POLLUANTS_CITOYENS,
                                SENSOR_COMMUNITY_1H, VALEUR_MAX_CITOYENNE)
from qualite_air.transformation import COLONNES

SOURCE = "sensor_community"

_ZONE = """
    SELECT min(lat), max(lat), min(lon), max(lon)
    FROM mesures
    WHERE source LIKE 'atmo%' AND lat IS NOT NULL AND lon IS NOT NULL
"""


def lire_zone(marge: float = MARGE_ZONE) -> tuple[float, float, float, float]:
    """Rectangle autour des stations Atmo, pour ne garder que les capteurs voisins."""
    with connexion() as conn, conn.cursor() as cur:
        cur.execute(_ZONE)
        lat_min, lat_max, lon_min, lon_max = cur.fetchone()
    if lat_min is None:
        raise RuntimeError("Aucune station Atmo en base : lance d'abord la collecte Atmo.")
    return lat_min - marge, lat_max + marge, lon_min - marge, lon_max + marge


def telecharger_citoyens() -> list[dict]:
    reponse = requests.get(SENSOR_COMMUNITY_1H, timeout=120)
    reponse.raise_for_status()
    return reponse.json()


def _nombre(texte):
    try:
        return float(texte)
    except (TypeError, ValueError):
        return None


def mettre_en_forme_citoyens(releves: list[dict], zone) -> pd.DataFrame:
    lat_min, lat_max, lon_min, lon_max = zone
    lignes = []
    for r in releves:
        lieu = r["location"]
        lat, lon = _nombre(lieu.get("latitude")), _nombre(lieu.get("longitude"))
        if lat is None or lon is None or lieu.get("indoor"):
            continue
        if not (lat_min <= lat <= lat_max and lon_min <= lon <= lon_max):
            continue
        # Moyenne de l'heure qui finit à `timestamp` (UTC) : on la range dans
        # l'heure qui contient le milieu de cette fenêtre, comme les débuts d'heure Atmo.
        fin = pd.Timestamp(r["timestamp"], tz="UTC")
        debut = (fin - pd.Timedelta(minutes=30)).floor("h")
        for v in r["sensordatavalues"]:
            polluant = POLLUANTS_CITOYENS.get(v["value_type"])
            if polluant is None:
                continue
            valeur = _nombre(v["value"])
            if valeur is not None and not 0 <= valeur <= VALEUR_MAX_CITOYENNE:
                valeur = None
            lignes.append({
                # Un emplacement peut porter plusieurs capteurs : on identifie
                # le point de mesure par son emplacement, comme une station.
                "station": f"SC{lieu['id']}",
                "nom_station": f"Capteur citoyen {lieu['id']} "
                               f"({r['sensor']['sensor_type']['name']})",
                "commune": None,
                "polluant": polluant,
                "valeur": valeur,
                "debut": debut,
                # Pas de validation officielle pour les capteurs citoyens.
                "valide": False,
                "lon": lon,
                "lat": lat,
                "source": SOURCE,
                "collecte_le": datetime.now(timezone.utc),
            })
    return pd.DataFrame(lignes, columns=COLONNES)


def collecter_citoyens() -> int:
    mesures = mettre_en_forme_citoyens(telecharger_citoyens(), lire_zone())
    return ecrire_en_base(mesures) if len(mesures) else 0

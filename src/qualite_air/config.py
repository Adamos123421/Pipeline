import os
from datetime import timedelta

WFS_72H = ("https://dservices9.arcgis.com/7Sr9Ek9c1QTKmbwr/arcgis/services/"
           "mes_occitanie_72h_poll_princ/WFSServer")
COUCHE_72H = "mes_occitanie_72h_poll_princ:mes_occitanie_72h_poll_princ"

BASE = os.environ.get(
    "QUALITE_AIR_DB", "postgresql://admin:admin@localhost:5432/qualite_air")

FUSEAU_SOURCE = os.environ.get("FUSEAU_SOURCE", "Europe/Paris")
RETARD_MAX = timedelta(hours=3)
TAILLE_PAGE = 2000

OPEN_METEO = "https://api.open-meteo.com/v1/forecast"
# Variable Open-Meteo -> colonne de la table meteo
VARIABLES_METEO = {
    "temperature_2m": "temperature",
    "relative_humidity_2m": "humidite",
    "precipitation": "precipitation",
    "surface_pressure": "pression",
    "wind_speed_10m": "vent_vitesse",
    "wind_direction_10m": "vent_direction",
    "boundary_layer_height": "couche_limite",
}
JOURS_PASSES_METEO = 3
STATIONS_PAR_APPEL = 50

# Capteurs citoyens : moyenne de la dernière heure de chaque capteur du monde
SENSOR_COMMUNITY_1H = "https://data.sensor.community/static/v2/data.1h.json"
# Code Sensor.Community -> polluant, avec les mêmes noms qu'Atmo
POLLUANTS_CITOYENS = {"P1": "PM10", "P2": "PM2.5"}
# Marge autour des stations Atmo pour choisir les capteurs citoyens, en degrés
MARGE_ZONE = 0.2
VALEUR_MAX_CITOYENNE = 1000
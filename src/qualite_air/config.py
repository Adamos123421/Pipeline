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
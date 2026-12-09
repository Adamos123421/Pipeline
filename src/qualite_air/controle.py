import logging

from qualite_air.chargement import connexion
from qualite_air.config import RETARD_MAX

log = logging.getLogger(__name__)

_REQUETE = """
    SELECT nom_station, max(debut) AS derniere
    FROM mesures
    WHERE source = 'atmo_72h'
    GROUP BY nom_station
    HAVING max(debut) < now() - %s
    ORDER BY derniere
"""


def verifier_retards() -> list[str]:
    with connexion() as conn, conn.cursor() as cur:
        cur.execute(_REQUETE, (RETARD_MAX,))
        en_retard = cur.fetchall()
    for station, derniere in en_retard:
        log.warning("Station en retard : %s, dernière mesure %s", station, derniere)
    return [station for station, _ in en_retard]
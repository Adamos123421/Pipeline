import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

from qualite_air.config import BASE

CLE = ["station", "polluant", "debut"]

_REQUETE = """
    INSERT INTO mesures (station, nom_station, commune, polluant, valeur,
                         debut, valide, lon, lat, source)
    VALUES %s
    ON CONFLICT (station, polluant, debut) DO UPDATE
    SET valeur = EXCLUDED.valeur,
        valide = EXCLUDED.valide,
        source = EXCLUDED.source
    RETURNING (xmax = 0)
"""


def connexion():
    return psycopg2.connect(BASE)


def _en_lignes(mesures: pd.DataFrame) -> list[tuple]:
    return [
        (r.station, r.nom_station, r.commune, r.polluant,
         None if pd.isna(r.valeur) else float(r.valeur),
         r.debut.to_pydatetime(), bool(r.valide),
         float(r.lon), float(r.lat), r.source)
        for r in mesures.itertuples(index=False)
    ]


def ecrire_en_base(mesures: pd.DataFrame, taille_lot: int = 5000) -> int:
    mesures = mesures.drop_duplicates(subset=CLE, keep="last")
    lignes = _en_lignes(mesures)
    nouvelles = 0
    with connexion() as conn, conn.cursor() as cur:
        for i in range(0, len(lignes), taille_lot):
            resultats = execute_values(cur, _REQUETE, lignes[i:i + taille_lot],
                                       page_size=1000, fetch=True)
            nouvelles += sum(1 for (insere,) in resultats if insere)
    return nouvelles
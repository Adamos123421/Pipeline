import io
from pathlib import Path

import pandas as pd
import requests

from qualite_air.config import COUCHE_72H, TAILLE_PAGE, WFS_72H


def telecharger_72h(taille_page: int = TAILLE_PAGE) -> pd.DataFrame:
    pages, debut = [], 0
    while True:
        params = {
            "service": "WFS", "version": "2.0.0", "request": "GetFeature",
            "typeNames": COUCHE_72H, "outputFormat": "CSV",
            "count": taille_page, "startIndex": debut,
        }
        reponse = requests.get(WFS_72H, params=params, timeout=60)
        reponse.raise_for_status()
        texte = reponse.content.decode("utf-8-sig")
        lot = pd.read_csv(io.StringIO(texte)) if texte.strip() else pd.DataFrame()
        pages.append(lot)
        if len(lot) < taille_page:
            return pd.concat(pages, ignore_index=True)
        debut += taille_page


def lire_fichier_annuel(chemin: str | Path) -> pd.DataFrame:
    return pd.read_csv(chemin, sep=None, engine="python", encoding="utf-8-sig")
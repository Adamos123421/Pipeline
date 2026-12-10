CREATE TABLE IF NOT EXISTS meteo (
    station          text              NOT NULL,
    heure            timestamptz       NOT NULL,
    temperature      double precision,
    humidite         double precision,
    precipitation    double precision,
    pression         double precision,
    vent_vitesse     double precision,
    vent_direction   double precision,
    couche_limite    double precision,
    source           text              NOT NULL,
    collecte_le      timestamptz       NOT NULL DEFAULT now(),

    PRIMARY KEY (station, heure)
);

COMMENT ON TABLE  meteo IS 'Météo Open-Meteo à la position de chaque station Atmo, une ligne par heure';
COMMENT ON COLUMN meteo.heure IS 'Heure de la valeur météo, en UTC';
COMMENT ON COLUMN meteo.temperature IS 'Température à 2 m, en °C';
COMMENT ON COLUMN meteo.humidite IS 'Humidité relative à 2 m, en %';
COMMENT ON COLUMN meteo.precipitation IS 'Pluie et neige cumulées sur l''heure précédente, en mm';
COMMENT ON COLUMN meteo.pression IS 'Pression au sol, en hPa';
COMMENT ON COLUMN meteo.vent_vitesse IS 'Vent à 10 m, en m/s';
COMMENT ON COLUMN meteo.vent_direction IS 'Direction d''où vient le vent à 10 m, en degrés';
COMMENT ON COLUMN meteo.couche_limite IS 'Hauteur de la couche limite, en m : basse = pollution bloquée au sol';

-- Chaque mesure de polluant avec la météo de la même station à la même heure.
CREATE OR REPLACE VIEW mesures_meteo AS
SELECT m.station, m.nom_station, m.commune, m.polluant, m.valeur, m.debut,
       m.valide, m.lon, m.lat,
       w.temperature, w.humidite, w.precipitation, w.pression,
       w.vent_vitesse, w.vent_direction, w.couche_limite
FROM mesures m
LEFT JOIN meteo w ON w.station = m.station AND w.heure = m.debut;

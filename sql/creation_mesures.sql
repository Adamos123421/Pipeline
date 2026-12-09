

CREATE TABLE IF NOT EXISTS mesures (
    station      text              NOT NULL,
    nom_station  text,
    commune      text,
    polluant     text              NOT NULL,
    valeur       double precision,
    debut        timestamptz       NOT NULL,
    valide       boolean           NOT NULL,
    lon          double precision,
    lat          double precision,
    source       text              NOT NULL,
    collecte_le  timestamptz       NOT NULL DEFAULT now(),

    PRIMARY KEY (station, polluant, debut)
);

COMMENT ON COLUMN mesures.valeur IS 'Concentration en µg/m³';
COMMENT ON COLUMN mesures.debut  IS 'Début de l''heure de mesure, en UTC';

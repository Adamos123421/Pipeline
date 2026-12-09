from datetime import datetime, timedelta

from airflow.decorators import dag, task


@dag(
    schedule="25 * * * *",
    start_date=datetime(2026, 12, 10),
    catchup=False,
    default_args={"retries": 3, "retry_delay": timedelta(minutes=5)},
    tags=["qualite_air"],
)
def collecte_atmo():

    @task
    def collecter() -> int:
        from qualite_air.chargement import ecrire_en_base
        from qualite_air.extraction import telecharger_72h
        from qualite_air.transformation import mettre_en_forme_72h
        return ecrire_en_base(mettre_en_forme_72h(telecharger_72h()))

    @task
    def controler() -> list[str]:
        from qualite_air.controle import verifier_retards
        return verifier_retards()

    collecter() >> controler()


collecte_atmo()
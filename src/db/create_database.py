"""Создание базы данных PostgreSQL и таблиц проекта."""

import sys

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


def create_database(database_name: str, params: dict) -> None:
    """
    Пересоздаёт базу данных и создаёт таблицы countries и aeroplanes.

    :param database_name: имя создаваемой БД
    :param params: параметры подключения к PostgreSQL (host, port, user, password)
    """
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    conn_db = None
    conn_tables = None
    conn_params = {**params, "client_encoding": "UTF8"}

    try:
        conn_db = psycopg2.connect(dbname="postgres", **conn_params)
        conn_db.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

        with conn_db.cursor() as cur:
            cur.execute(
                """
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = %s
                  AND pid <> pg_backend_pid();
                """,
                (database_name,),
            )
            print(f"Завершены активные подключения к БД {database_name}")

            cur.execute(f'DROP DATABASE IF EXISTS "{database_name}"')
            print(f"База данных {database_name} удалена (если существовала)")

            cur.execute(f'CREATE DATABASE "{database_name}" WITH ENCODING = \'UTF8\'')
            print(f"База данных '{database_name}' успешно создана.")

        conn_tables = psycopg2.connect(dbname=database_name, **conn_params)
        conn_tables.autocommit = False

        with conn_tables.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    country_id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL UNIQUE,
                    latitude DOUBLE PRECISION,
                    longitude DOUBLE PRECISION,
                    lamin DOUBLE PRECISION NOT NULL,
                    lomin DOUBLE PRECISION NOT NULL,
                    lamax DOUBLE PRECISION NOT NULL,
                    lomax DOUBLE PRECISION NOT NULL
                );
                """
            )

            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS aeroplanes (
                    aeroplane_id SERIAL PRIMARY KEY,
                    icao24 VARCHAR(10) NOT NULL,
                    callsign VARCHAR(20),
                    origin_country VARCHAR(255),
                    longitude DOUBLE PRECISION,
                    latitude DOUBLE PRECISION,
                    baro_altitude DOUBLE PRECISION,
                    on_ground BOOLEAN,
                    velocity DOUBLE PRECISION,
                    true_track DOUBLE PRECISION,
                    vertical_rate DOUBLE PRECISION,
                    geo_altitude DOUBLE PRECISION,
                    squawk VARCHAR(10),
                    country_id INTEGER NOT NULL
                        REFERENCES countries(country_id) ON DELETE CASCADE
                );
                """
            )

        conn_tables.commit()
        print("Таблицы countries и aeroplanes успешно созданы.")

    except Exception as error:
        safe_err = str(error).encode("utf-8", errors="replace").decode("utf-8")
        print(f"Ошибка при создании БД: {safe_err}")
        raise
    finally:
        if conn_db is not None:
            conn_db.close()
        if conn_tables is not None:
            conn_tables.close()

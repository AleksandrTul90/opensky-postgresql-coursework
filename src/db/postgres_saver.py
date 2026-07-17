"""Загрузка данных о странах и самолётах в PostgreSQL."""

from typing import Any

import psycopg2


class PostgresSaver:
    """Сохраняет полученные из API данные в таблицы PostgreSQL."""

    def __init__(self, database_name: str, params: dict) -> None:
        """
        Инициализирует загрузчик данных.

        :param database_name: имя БД
        :param params: параметры подключения к PostgreSQL
        """
        self.database_name = database_name
        self.params = {**params, "client_encoding": "UTF8"}

    def _connect(self):
        """Открывает соединение с БД."""
        return psycopg2.connect(dbname=self.database_name, **self.params)

    def save_countries(self, countries: list[dict[str, Any]]) -> dict[str, int]:
        """
        Заполняет таблицу countries и возвращает соответствие имя → country_id.

        :param countries: список словарей с данными стран
        :return: словарь {имя_страны: country_id}
        """
        name_to_id: dict[str, int] = {}
        insert_query = """
            INSERT INTO countries (
                name, latitude, longitude, lamin, lomin, lamax, lomax
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE SET
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                lamin = EXCLUDED.lamin,
                lomin = EXCLUDED.lomin,
                lamax = EXCLUDED.lamax,
                lomax = EXCLUDED.lomax
            RETURNING country_id, name;
        """

        with self._connect() as conn:
            with conn.cursor() as cur:
                for country in countries:
                    cur.execute(
                        insert_query,
                        (
                            country["name"],
                            country["latitude"],
                            country["longitude"],
                            country["lamin"],
                            country["lomin"],
                            country["lamax"],
                            country["lomax"],
                        ),
                    )
                    country_id, name = cur.fetchone()
                    name_to_id[name] = country_id
            conn.commit()

        print(f"В таблицу countries загружено стран: {len(name_to_id)}")
        return name_to_id

    def save_aeroplanes(
        self,
        aeroplanes: list[dict[str, Any]],
        country_name_to_id: dict[str, int],
    ) -> int:
        """
        Заполняет таблицу aeroplanes.

        :param aeroplanes: список самолётов
        :param country_name_to_id: соответствие имя страны воздушного пространства → id
        :return: количество вставленных записей
        """
        insert_query = """
            INSERT INTO aeroplanes (
                icao24,
                callsign,
                origin_country,
                longitude,
                latitude,
                baro_altitude,
                on_ground,
                velocity,
                true_track,
                vertical_rate,
                geo_altitude,
                squawk,
                country_id
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            );
        """

        inserted = 0
        with self._connect() as conn:
            with conn.cursor() as cur:
                # Перед новой загрузкой очищаем таблицу, чтобы не копить дубликаты
                cur.execute("DELETE FROM aeroplanes;")
                for plane in aeroplanes:
                    airspace = plane.get("airspace_country")
                    country_id = country_name_to_id.get(airspace)
                    if country_id is None:
                        continue
                    cur.execute(
                        insert_query,
                        (
                            plane.get("icao24"),
                            plane.get("callsign"),
                            plane.get("origin_country"),
                            plane.get("longitude"),
                            plane.get("latitude"),
                            plane.get("baro_altitude"),
                            plane.get("on_ground"),
                            plane.get("velocity"),
                            plane.get("true_track"),
                            plane.get("vertical_rate"),
                            plane.get("geo_altitude"),
                            plane.get("squawk"),
                            country_id,
                        ),
                    )
                    inserted += 1
            conn.commit()

        print(f"В таблицу aeroplanes загружено самолётов: {inserted}")
        return inserted

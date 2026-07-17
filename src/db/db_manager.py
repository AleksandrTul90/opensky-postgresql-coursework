"""Класс DBManager для чтения и агрегации данных о странах и самолётах."""

from typing import Any

import psycopg2


class DBManager:
    """Подключается к PostgreSQL и предоставляет методы выборки данных."""

    def __init__(self, database_name: str, params: dict) -> None:
        """
        Создаёт менеджер БД.

        :param database_name: имя базы данных
        :param params: параметры подключения (host, port, user, password)
        """
        self.database_name = database_name
        self.params = {**params, "client_encoding": "UTF8"}

    def _connect(self):
        """Открывает соединение с PostgreSQL."""
        return psycopg2.connect(dbname=self.database_name, **self.params)

    def get_countries_and_aeroplanes_count(self) -> list[tuple[Any, ...]]:
        """
        Возвращает список всех стран и количество самолётов в их воздушном пространстве.

        Использует JOIN между countries и aeroplanes.
        """
        query = """
            SELECT
                c.name,
                COUNT(a.aeroplane_id) AS aeroplanes_count
            FROM countries AS c
            LEFT JOIN aeroplanes AS a ON c.country_id = a.country_id
            GROUP BY c.country_id, c.name
            ORDER BY aeroplanes_count DESC, c.name;
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()

    def get_all_aeroplanes(self) -> list[tuple[Any, ...]]:
        """Возвращает список всех воздушных судов с названием страны воздушного пространства."""
        query = """
            SELECT
                a.icao24,
                a.callsign,
                a.origin_country,
                a.longitude,
                a.latitude,
                a.baro_altitude,
                a.on_ground,
                a.velocity,
                a.true_track,
                a.vertical_rate,
                a.geo_altitude,
                a.squawk,
                c.name AS airspace_country
            FROM aeroplanes AS a
            JOIN countries AS c ON a.country_id = c.country_id
            ORDER BY c.name, a.callsign;
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()

    def get_avg_speed(self) -> float | None:
        """
        Возвращает среднюю скорость по самолётам (поле velocity, м/с).

        Самолёты без скорости (NULL) в расчёт не включаются.
        """
        query = """
            SELECT AVG(velocity)
            FROM aeroplanes
            WHERE velocity IS NOT NULL;
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                result = cur.fetchone()
                return float(result[0]) if result and result[0] is not None else None

    def get_aeroplanes_with_higher_speed(self) -> list[tuple[Any, ...]]:
        """Возвращает самолёты, у которых скорость выше средней по всем судам."""
        query = """
            SELECT
                icao24,
                callsign,
                origin_country,
                velocity,
                latitude,
                longitude
            FROM aeroplanes
            WHERE velocity IS NOT NULL
              AND velocity > (
                  SELECT AVG(velocity)
                  FROM aeroplanes
                  WHERE velocity IS NOT NULL
              )
            ORDER BY velocity DESC;
        """
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple[Any, ...]]:
        """
        Возвращает самолёты, в позывном которых содержатся переданные символы.

        Фильтрация выполняется в SQL через WHERE и оператор LIKE.
        Пример: 'ACA' — самолёты авиакомпании Air Canada.

        :param keyword: подстрока для поиска в callsign
        """
        query = """
            SELECT
                icao24,
                callsign,
                origin_country,
                velocity,
                latitude,
                longitude
            FROM aeroplanes
            WHERE callsign IS NOT NULL
              AND callsign ILIKE %s
            ORDER BY callsign;
        """
        pattern = f"%{keyword}%"
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (pattern,))
                return cur.fetchall()

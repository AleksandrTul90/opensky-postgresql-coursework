"""Клиент публичного API OpenSky Network для данных о самолётах в воздухе."""

import time
from typing import Any

import requests


class OpenSkyAPI:
    """Запрашивает state vectors воздушных судов через OpenSky REST API."""

    BASE_URL = "https://opensky-network.org/api/states/all"

    def __init__(self, timeout: int = 60, request_delay: float = 2.0) -> None:
        """
        Инициализирует клиент OpenSky.

        :param timeout: таймаут HTTP-запроса в секундах
        :param request_delay: пауза между запросами (учёт rate limit)
        """
        self.timeout = timeout
        self.request_delay = request_delay
        self._session = requests.Session()

    def get_states_by_bbox(
        self,
        lamin: float,
        lomin: float,
        lamax: float,
        lomax: float,
    ) -> list[dict[str, Any]]:
        """
        Возвращает список самолётов в заданном bounding box.

        :param lamin: минимальная широта
        :param lomin: минимальная долгота
        :param lamax: максимальная широта
        :param lomax: максимальная долгота
        :return: список словарей с данными воздушных судов
        """
        params = {
            "lamin": lamin,
            "lomin": lomin,
            "lamax": lamax,
            "lomax": lomax,
        }
        response = self._session.get(self.BASE_URL, params=params, timeout=self.timeout)
        response.raise_for_status()
        payload = response.json()
        time.sleep(self.request_delay)

        states = payload.get("states") or []
        return [self._parse_state(state) for state in states]

    def get_aeroplanes_for_country(self, country: dict[str, Any]) -> list[dict[str, Any]]:
        """
        Получает самолёты в воздушном пространстве конкретной страны.

        :param country: словарь страны с ключами lamin, lomin, lamax, lomax, name
        :return: список самолётов с привязкой к имени страны воздушного пространства
        """
        aeroplanes = self.get_states_by_bbox(
            lamin=country["lamin"],
            lomin=country["lomin"],
            lamax=country["lamax"],
            lomax=country["lomax"],
        )
        for plane in aeroplanes:
            plane["airspace_country"] = country["name"]
        print(
            f"OpenSky: в воздушном пространстве {country['name']} "
            f"найдено самолётов: {len(aeroplanes)}"
        )
        return aeroplanes

    @staticmethod
    def _parse_state(state: list[Any]) -> dict[str, Any]:
        """
        Преобразует сырой state vector OpenSky в словарь.

        Индексы полей соответствуют документации OpenSky REST API.
        """
        return {
            "icao24": state[0],
            "callsign": (state[1] or "").strip() or None,
            "origin_country": state[2],
            "longitude": state[5],
            "latitude": state[6],
            "baro_altitude": state[7],
            "on_ground": state[8],
            "velocity": state[9],
            "true_track": state[10],
            "vertical_rate": state[11],
            "geo_altitude": state[13],
            "squawk": state[14],
        }

"""Клиент публичного API Nominatim (OpenStreetMap) для геоданных стран."""

import time
from typing import Any

import requests


class NominatimAPI:
    """Получает географические координаты и bounding box стран через Nominatim."""

    BASE_URL = "https://nominatim.openstreetmap.org/search"
    # Nominatim требует идентифицирующий User-Agent
    HEADERS = {
        "User-Agent": "SkyTrackerCoursework/1.0 (student project; educational use)",
        "Accept-Language": "en",
    }

    def __init__(self, timeout: int = 30, request_delay: float = 1.1) -> None:
        """
        Инициализирует клиент Nominatim.

        :param timeout: таймаут HTTP-запроса в секундах
        :param request_delay: пауза между запросами (политика Nominatim — не чаще 1 req/s)
        """
        self.timeout = timeout
        self.request_delay = request_delay
        self._session = requests.Session()
        self._session.headers.update(self.HEADERS)

    def get_country_data(self, country_name: str) -> dict[str, Any] | None:
        """
        Возвращает данные о стране: координаты центра и границы bounding box.

        :param country_name: название страны на английском
        :return: словарь с полями name, latitude, longitude, lamin, lomin, lamax, lomax
                 или None, если страна не найдена
        """
        params = {
            "q": country_name,
            "format": "json",
            "limit": 1,
            "featuretype": "country",
            "addressdetails": 1,
        }
        response = self._session.get(self.BASE_URL, params=params, timeout=self.timeout)
        response.raise_for_status()
        results = response.json()

        # Соблюдаем лимит частоты запросов Nominatim
        time.sleep(self.request_delay)

        if not results:
            return None

        item = results[0]
        bbox = item.get("boundingbox")
        if not bbox or len(bbox) != 4:
            return None

        # Nominatim: boundingbox = [south, north, west, east]
        lamin, lamax, lomin, lomax = map(float, bbox)

        return {
            "name": country_name,
            "latitude": float(item["lat"]),
            "longitude": float(item["lon"]),
            "lamin": lamin,
            "lomin": lomin,
            "lamax": lamax,
            "lomax": lomax,
        }

    def get_countries_data(self, country_names: list[str]) -> list[dict[str, Any]]:
        """
        Получает геоданные для списка стран.

        :param country_names: список названий стран
        :return: список словарей с данными стран (без пропущенных)
        """
        countries: list[dict[str, Any]] = []
        for name in country_names:
            data = self.get_country_data(name)
            if data is not None:
                countries.append(data)
                print(f"Nominatim: получены данные для {name}")
            else:
                print(f"Nominatim: страна не найдена — {name}")
        return countries

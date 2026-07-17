"""Сервис сбора данных из внешних API и подготовки к загрузке в БД."""

from typing import Any

from src.api.nominatim_api import NominatimAPI
from src.api.opensky_api import OpenSkyAPI


class DataCollector:
    """Координирует получение данных о странах и самолётах из внешних API."""

    def __init__(
        self,
        nominatim_api: NominatimAPI | None = None,
        opensky_api: OpenSkyAPI | None = None,
    ) -> None:
        """
        Инициализирует сборщик данных.

        :param nominatim_api: клиент Nominatim (можно подменить для тестов)
        :param opensky_api: клиент OpenSky (можно подменить для тестов)
        """
        self.nominatim_api = nominatim_api or NominatimAPI()
        self.opensky_api = opensky_api or OpenSkyAPI()

    def collect_countries(self, country_names: list[str]) -> list[dict[str, Any]]:
        """
        Собирает геоданные по списку стран.

        :param country_names: названия стран
        :return: список словарей с данными стран
        """
        return self.nominatim_api.get_countries_data(country_names)

    def collect_aeroplanes(
        self,
        countries: list[dict[str, Any]],
        tracked_names: list[str],
    ) -> list[dict[str, Any]]:
        """
        Собирает данные о самолётах для выбранных стран.

        :param countries: полный список стран с bounding box
        :param tracked_names: имена стран, по которым запрашиваем OpenSky
        :return: объединённый список самолётов
        """
        tracked_set = {name.lower() for name in tracked_names}
        tracked_countries = [
            country
            for country in countries
            if country["name"].lower() in tracked_set
        ]

        aeroplanes: list[dict[str, Any]] = []
        for country in tracked_countries:
            try:
                planes = self.opensky_api.get_aeroplanes_for_country(country)
                aeroplanes.extend(planes)
            except Exception as error:
                print(
                    f"OpenSky: не удалось получить данные для "
                    f"{country['name']}: {error}"
                )
        return aeroplanes

"""Точка входа: создание БД, загрузка данных и демонстрация методов DBManager."""

from config import COUNTRIES, DB_NAME, TRACKED_COUNTRIES, config
from src.db.create_database import create_database
from src.db.db_manager import DBManager
from src.db.postgres_saver import PostgresSaver
from src.services.data_collector import DataCollector


def print_section(title: str) -> None:
    """Печатает заголовок секции вывода."""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


def run() -> None:
    """
    Основной сценарий курсовой работы:

    1. Создание БД и таблиц
    2. Получение данных из Nominatim и OpenSky
    3. Загрузка данных в PostgreSQL
    4. Демонстрация методов класса DBManager
    """
    print_section("1. Создание базы данных и таблиц")
    create_database(DB_NAME, config)

    print_section("2. Получение данных из API")
    collector = DataCollector()
    countries = collector.collect_countries(COUNTRIES)
    if len(countries) < 10:
        raise RuntimeError(
            f"Нужно минимум 10 стран, получено: {len(countries)}"
        )

    aeroplanes = collector.collect_aeroplanes(countries, TRACKED_COUNTRIES)

    print_section("3. Загрузка данных в PostgreSQL")
    saver = PostgresSaver(DB_NAME, config)
    country_ids = saver.save_countries(countries)
    saver.save_aeroplanes(aeroplanes, country_ids)

    print_section("4. Работа с данными через DBManager")
    db = DBManager(DB_NAME, config)

    print("\n--- Страны и количество самолётов ---")
    for row in db.get_countries_and_aeroplanes_count():
        print(f"{row[0]}: {row[1]}")

    print("\n--- Все воздушные суда (первые 15) ---")
    all_planes = db.get_all_aeroplanes()
    for row in all_planes[:15]:
        print(row)
    print(f"Всего самолётов: {len(all_planes)}")

    avg_speed = db.get_avg_speed()
    print(f"\n--- Средняя скорость: {avg_speed} ---")

    print("\n--- Самолёты со скоростью выше средней (первые 15) ---")
    faster = db.get_aeroplanes_with_higher_speed()
    for row in faster[:15]:
        print(row)
    print(f"Всего таких самолётов: {len(faster)}")

    keyword = "LH"
    print(f"\n--- Самолёты с ключевым словом в позывном: '{keyword}' ---")
    by_keyword = db.get_aeroplanes_with_keyword(keyword)
    for row in by_keyword[:15]:
        print(row)
    print(f"Найдено: {len(by_keyword)}")


if __name__ == "__main__":
    run()

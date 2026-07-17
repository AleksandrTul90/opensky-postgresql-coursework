"""Конфигурация подключения к PostgreSQL и параметров приложения."""

import os

from dotenv import load_dotenv

load_dotenv()

# Параметры подключения к PostgreSQL (используются в psycopg2.connect)
config = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
}

# Имя базы данных проекта
DB_NAME = os.getenv("DB_NAME", "aeroplanes_db")

# Страны для заполнения таблицы countries (не менее 10)
# За самолётами следим минимум по 4 странам — TRACKED_COUNTRIES
COUNTRIES = [
    "Germany",
    "France",
    "Italy",
    "Spain",
    "Poland",
    "Netherlands",
    "Belgium",
    "Switzerland",
    "Austria",
    "Czech Republic",
    "Sweden",
    "Norway",
]

# Страны, по воздушному пространству которых запрашиваем самолёты OpenSky
TRACKED_COUNTRIES = [
    "Germany",
    "France",
    "Italy",
    "Spain",
]

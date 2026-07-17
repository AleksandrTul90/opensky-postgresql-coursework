# Курсовая работа: самолёты в воздухе + PostgreSQL

Проект получает географические данные о странах через
[Nominatim](https://nominatim.openstreetmap.org/) и сведения о воздушных судах
через [OpenSky Network API](https://opensky-network.org/), сохраняет их в
PostgreSQL и предоставляет выборки через класс `DBManager`.

## Возможности

- Не менее **10 стран** в таблице `countries` (геоданные Nominatim)
- Отслеживание самолётов минимум по **4 странам** через OpenSky (bounding box)
- Таблицы `countries` и `aeroplanes` в PostgreSQL (`psycopg2`)
- Класс `DBManager` с методами агрегации и фильтрации (JOIN, AVG, WHERE/LIKE)

## Структура проекта

```
├── main.py                 # Точка входа
├── config.py               # Настройки БД и списки стран
├── requirements.txt
├── .env.example
├── src/
│   ├── api/
│   │   ├── nominatim_api.py
│   │   └── opensky_api.py
│   ├── db/
│   │   ├── create_database.py
│   │   ├── postgres_saver.py
│   │   └── db_manager.py
│   └── services/
│       └── data_collector.py
```

## Требования

- Python 3.10+
- PostgreSQL 12+
- Доступ в интернет (Nominatim, OpenSky)

## Установка

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Скопируйте `.env.example` в `.env` и укажите параметры PostgreSQL:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=aeroplanes_db
```

## Запуск

```bash
python main.py
```

Скрипт:

1. Пересоздаёт БД `aeroplanes_db` и таблицы
2. Загружает страны из Nominatim
3. Запрашивает самолёты OpenSky по выбранным странам
4. Сохраняет данные в PostgreSQL
5. Демонстрирует методы `DBManager`

## Методы DBManager

| Метод | Описание |
| --- | --- |
| `get_countries_and_aeroplanes_count()` | страны и число самолётов (JOIN) |
| `get_all_aeroplanes()` | все воздушные суда |
| `get_avg_speed()` | средняя скорость |
| `get_aeroplanes_with_higher_speed()` | скорость выше средней |
| `get_aeroplanes_with_keyword(keyword)` | поиск по позывному (`WHERE ... LIKE`) |

## API

- OpenSky: https://openskynetwork.github.io/opensky-api/rest.html
- Nominatim: https://nominatim.org/release-docs/latest/api/Overview/

## Примечание по лимитам

Nominatim ограничивает частоту запросов (~1 req/s). OpenSky имеет дневной
лимит кредитов для анонимных запросов. При ошибке `429` подождите и запустите
скрипт позже.

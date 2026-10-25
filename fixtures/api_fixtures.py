from pathlib import Path

import allure
import pytest
import requests

from config.api_config import BASE_URL
from helpers.api_helpers import ApiSession

import psycopg
from psycopg.rows import dict_row

@pytest.fixture(scope='session')
def api_session():
    with allure.step('Создание сессии'):
        with requests.Session() as session:
                yield ApiSession(session)


@pytest.fixture()
def add_and_delete_rows_db():

    conn_params = {
        'dbname': 'my-shows-rating',
        'user': 'postgres',
        'password': '123456',
        'host': 'localhost',
        'port': '5432'
    }

    sql_path = Path(__file__).resolve().parent.parent / "data" / 'series.sql'

    sql_script = sql_path.read_text(encoding='utf-8')

    with allure.step('Подключение к БД и добавление данных'):
        with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute(sql_script)

    yield

    with allure.step('Подключение к БД и очистка данных'):
        with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                            DELETE FROM series
                            """)

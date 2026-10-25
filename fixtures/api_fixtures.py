from pathlib import Path

import allure
import pytest
import requests

from config.api_config import BASE_URL
from helpers.api_helpers import ApiSession

import psycopg
from psycopg.rows import dict_row

from helpers.template_responses import template_response_3


@pytest.fixture(scope='session')
def api_session():
    with allure.step('Создание сессии'):
        with requests.Session() as session:
                yield ApiSession(session)


@pytest.fixture()
def add_and_delete_rows_db(request):

    conn_params = {
        'dbname': 'my-shows-rating',
        'user': 'postgres',
        'password': '123456',
        'host': 'localhost',
        'port': '5432'
    }

    if hasattr(request, 'param'):
        sql_file, expected_response = request.param
    else:
        sql_file = 'series_3_rows.sql'
        expected_response = template_response_3

    sql_path = Path(__file__).resolve().parent.parent / "data" / sql_file

    if sql_file == 'series_0_row.sql':
        row_count = 0
    else:
        sql_script = sql_path.read_text(encoding='utf-8')
        with allure.step('Подключение к БД и добавление данных'):
            with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
                with conn.cursor() as cur:
                    cur.execute(sql_script)
                    row_count = cur.rowcount

    yield row_count, expected_response

    with allure.step('Подключение к БД и очистка данных'):
        with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                            DELETE FROM series
                            """)

@pytest.fixture()
def add_and_delete_one_row_db():

    conn_params = {
        'dbname': 'my-shows-rating',
        'user': 'postgres',
        'password': '123456',
        'host': 'localhost',
        'port': '5432'
    }

    with allure.step('Подключение к БД и добавление данных об одном сериале'):
        with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                            INSERT INTO series (name, photo, rating, status, review)
                            VALUES (%s, %s, %s, %s, %s)
                            RETURNING id
                            """, ('Человек-паук',
                                  'https://cdnrrviubnyuntopbez5.svc.cdn.yandex.net/get-kinopoisk-image/9784475/9d8f64fc-dc63-43c5-9279-b6fb527426e2/600x900',
                                  8,
                                  'watched',
                                  'хорошо'
                                  )
                            )
                result = cur.fetchone()
                id = result['id']

    yield id

    with allure.step('Подключение к БД и очистка данных о добавленном одном сериале'):
        with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                            DELETE FROM series
                            WHERE id = %s
                            """, (id,)
                            )
    

from http import HTTPStatus

import allure
import psycopg
import pytest
from psycopg.rows import dict_row

from config.api_config import BASE_URL
from helpers.file_helpers import load_yaml
from jsonschema import validate
from deepdiff import DeepDiff

from helpers.template_responses import template_response_0, template_response_1, template_response_3

conn_params = {
        'dbname': 'my-shows-rating',
        'user': 'postgres',
        'password': '123456',
        'host': 'localhost',
        'port': '5432'
    }

@allure.suite('Тесты на сервис с сериалами')
class TestMySeries:
    @allure.title('Тест на получение списка сериалов')
    @pytest.mark.parametrize('add_and_delete_rows_db',
                             [
                                 ('series_0_row.sql', template_response_0),
                                 ('series_1_row.sql', template_response_1),
                                 ('series_3_rows.sql', template_response_3)
                             ],
                             indirect = True,
                             ids = [
                                 '0 сериалов',
                                 '1 сериал',
                                 '3 сериала'
                             ])
    def test_get_series(self, api_session, add_and_delete_rows_db):

        with allure.step('Отправка GET-запроса на получение списка сериалов'):
            response = api_session.get(
                BASE_URL + 'series'
            )
        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        body = response.json()

        row_count, expected_response = add_and_delete_rows_db

        with allure.step('Проверка на предмет совпадения количества строк с тем, что вернула фикстура'):
            assert len(body) == row_count

        with allure.step('Чтение и парсинг yaml-файла'):
            template = load_yaml("list_series.yml")

        with allure.step('Проверка соответствия ответа схеме'):
            validate(body, template)

        with allure.step('Проверка корректности значений тела'):
            compare = DeepDiff(
                expected_response, body,
                exclude_regex_paths=[
                    r"root\[\d+\]\['id'\]"
                ]
            )
            assert not compare, compare

    @allure.title('Тест на изменение информации по сериалу')
    @pytest.mark.parametrize('param, value',
                             [('name', 'Человек-капибара'),
                              ('photo', 'https://cdnrrviubnyuntopbez5.svc.cdn.yandex.net/get-kinopoisk-image/10893610/f3a6739d-177e-462b-b0e3-fa4afbf70486/600x900'),
                              ('rating', 1),
                              ('status', 'watching'),
                              ('review', 'отлично')],
                             ids=['Изменение названия',
                                  'Изменение картинки',
                                  'Изменение рейтинга',
                                  'Изменение статуса',
                                  'Изменение ревью'
                                  ])
    def test_change_serial_information(self, api_session, add_and_delete_one_row_db, param, value):

        with allure.step('Получение id добавленного сериала'):
            id = add_and_delete_one_row_db

        with allure.step('Отправка GET-запроса на получение информации о добавленном сериале'):
            response = api_session.get(
                BASE_URL + 'series/' + str(id),
            )

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        body = response.json()
        body[param] = value

        with allure.step('Отправка PUT-запроса на обновление значения поля сериала'):
            response = api_session.put(
                BASE_URL + 'series/' + str(id),
                json=body
            )

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Получение из БД информации об измененном сериале'):
            with psycopg.connect(**conn_params, row_factory=dict_row) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        SELECT *
                        FROM series
                        WHERE id = %s
                        """, (id,)
                    )
                    result = cur.fetchone()

        with allure.step('Проверка того, что поле в БД действительно поменялось'):
            assert result[param] == value

        with allure.step('Отправка GET-запроса на получение информации об измененном сериале'):
            response = api_session.get(
                BASE_URL + 'series/' + str(id),
            )

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        new_body = response.json()

        with allure.step('Проверка того, что поле в ответе действительно изменилось'):
            assert new_body[param] == value











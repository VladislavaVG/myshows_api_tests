from http import HTTPStatus

import allure

from config.api_config import BASE_URL
from helpers.file_helpers import load_yaml
from jsonschema import validate
from deepdiff import DeepDiff

@allure.suite('Тесты на сервис с сериалами')
class TestMySeries:
    @allure.title('Тест на получение списка сериалов')
    def test_get_series(self, api_session, add_and_delete_rows_db):

        with allure.step('Отправка GET-запроса на получение списка сериалов'):
            response = api_session.get(
                BASE_URL + 'series'
            )
        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        body = response.json()

        with allure.step('Чтение и парсинг yaml-файла'):
            template = load_yaml("list_series.yml")

        with allure.step('Проверка соответствия ответа схеме'):
            validate(body, template)

        template_response =  [
                {
                    "id": 123,
                    "name": "Постучись в мою дверь",
                    "photo": "https://cdnrrviubnyuntopbez5.svc.cdn.yandex.net/get-ott/224348/2a00000198527c432d24223c63cd4e2ab000/600x900",
                    "rating": 10,
                    "status": "watching",
                    "review": "пересмотрела на 10 раз"
                },
                {
                    "id": 123,
                    "name": "Клюквенный щербет",
                    "photo": "https://cdnrrviubnyuntopbez5.svc.cdn.yandex.net/get-ott/18164279/50b3ce82-b167-4db5-af00-e38c6434123e/600x900",
                    "rating": 8,
                    "status": "watched",
                    "review": "ну затянули конечно"
                },
                {
                    "id": 123,
                    "name": "Овчарка",
                    "photo": "https://cdnrrviubnyuntopbez5.svc.cdn.yandex.net/get-ott/18701600/8ce01147-0a5d-47b2-b219-d3a5335c033b/600x900",
                    "rating": 9,
                    "status": "will_watch",
                    "review": "посмотрим"
                },
                {
                    "id": 123,
                    "name": "Чудо",
                    "photo": "https://cdnrrviubnyuntopbez5.svc.cdn.yandex.net/get-ott/2385704/2a000001a04a2f195b659b7da0debe2f0fca/600x900",
                    "rating": 7,
                    "status": "watching",
                    "review": "ну не особо глубоко"
                }
            ]

        with allure.step('Проверка корректности значений тела'):
            compare = DeepDiff(
                template_response, body,
                exclude_regex_paths=[
                    r"root\[\d+\]\['id'\]"
                ]
            )
            assert not compare, compare





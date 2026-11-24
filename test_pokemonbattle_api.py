# validate - проверка ответа на соответствие схеме (yaml схеме в моем случае)

from http import HTTPStatus

import allure
import pytest
from jsonschema import validate
from deepdiff import DeepDiff

from data.api_constants import *
from config.api_config import BASE_URL
from helpers.file_helpers import load_yaml, pokemons_knockout, \
    create_new_pokemon


@allure.suite('Тесты на ручку /trainers')
class TestTrainersGet:

    @allure.title('Тест на поиск тренеров по городу')
    @pytest.mark.positive
    def test_get_trainers_by_city(self,api_session):
        city = "Tokyo"

        with allure.step('Отправка GET-запроса на получение тренеров по '
                         'городу'):
            response = api_session.get(
                BASE_URL + 'trainers',
                params={'city': city}
            )

        body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка соответствия полученных городов '
                         'необходимому'):
            if isinstance(body['data'], list):
                for i in body['data']:
                    assert i['city'].lower() == city.lower()
            else:
                assert body['data'] == 'Тренеры не найдены'

    @allure.title('Позитивный тест на поиск тренера по id')
    @pytest.mark.api
    @pytest.mark.positive
    def test_positive_get_trainer_by_id(self,api_session):

        with allure.step('Отправка GET-запроса на получение тренера по id'):
            response = api_session.get(
                BASE_URL + 'trainers/' + my_trainer_id
            )

        body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка соответствия полученного id '
                             'запрашиваемому'):
            assert body['id'] == my_trainer_id

        with allure.step('Проверка соответствия полученного имени тренера '
                             'запрашиваемому'):
            assert body['trainer_name'] == my_name

    @allure.title('Негативный тест на поиск тренера по id')
    @pytest.mark.negative
    def test_negative_get_trainer_by_id(self,api_session):
        id = '-100'

        with allure.step('Отправка GET-запроса на получение тренера по '
                         'некорректному id'):
            response = api_session.get(
                BASE_URL + 'trainers/' + id
            )

        body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.NOT_FOUND

        with allure.step('Проверка корректности message'):
            assert body['message'] == 'Тренер отсутствует'

    @allure.title('Тест на сортировку тренеров по городу в порядке убывания '
                  'level')
    @pytest.mark.skip('Просто так надо по заданию')
    @pytest.mark.positive
    def test_get_trainers_by_city_sorted_by_desc_level(self, api_session):
        city = "Tokyo"

        with allure.step('Отправка GET-запроса на получение списка тренеров '
                         'по городу в порядке убывания'):
            response = api_session.get(
                BASE_URL + 'trainers',
                params={'city': city,
                        'sort': 'desc_level'}
            )

        body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка корректности полученных городов '
                         'запрашиваемому'):
            for i in body['data']:
                assert i['city'].lower() == city.lower()

        with allure.step('Проверка порядка убывания'):
            for i in range(0, len(body['data']) - 1):
                assert int(body['data'][i]['level']) >= int(body['data'][i + 1][
                    'level'])

# Задание 3

@allure.suite('Тесты на ручку /pokemons')
class TestChangePokemonName:

    @allure.title('Тест на изменение имени покемона')
    @pytest.mark.api
    @pytest.mark.positive
    def test_change_pokemon_name(self, api_session):

        with allure.step('Нокаут всех покемонов тренера'):
            pokemons_knockout(api_session)

        with allure.step('Создание нового покемона'):
            new_pokemon_id = create_new_pokemon(api_session)

        with allure.step('Отправка PATCH-запроса на изменение имени покемона'):
            response = api_session.patch(
                BASE_URL + 'pokemons',
                json = {
                    "pokemon_id": new_pokemon_id,
                    "name": "Бангкок"
                }
            )

        body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка корректности message'):
            assert body['message'] == "Информация о покемоне обновлена"

        with allure.step('Отправка GET-запроса на получение покемона по id'):
            response = api_session.get(
                BASE_URL + 'pokemons/' + str(new_pokemon_id),
            )

        body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка того, что имя покемона изменилось'):
            assert body['name'] == 'Бангкок'

@allure.suite('Тесты на ручку /battle')
class TestBattle:

    @allure.title('Тест на получение списка битв')
    def test_get_list_of_battles(self, api_session):

        with allure.step('Отправка GET-запроса на получение списка битв'):
            response = api_session.get(
                BASE_URL + 'battle'
            )

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        body = response.json()

        with allure.step('Чтение и парсинг yaml-файла'):
            template = load_yaml("list_of_battles.yml")

        with allure.step('Проверка соответствия ответа схеме'):
            validate(body, template)

@allure.suite('Тесты на ручку /achievements')
class TestAchievements:

    @allure.title('Позитивный тест на получение ачивок')
    @pytest.mark.api
    def test_positive_get_achievements(self, api_session):

        with allure.step('Отправка GET-запроса на получение списка ачивок'):
            response = api_session.get(
                BASE_URL + 'achievements'
            )

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        body = response.json()

        with allure.step('Чтение и парсинг yaml-файла'):
            template = load_yaml("list_of_achievements.yml")

        with allure.step('Проверка соответствия ответа схеме'):
            validate(body, template)

        template_response =  {
            "data": [
        {
            "slug": "beginning",
            "is_reached": True
        },
        {
            "slug": "out_of_battles",
            "is_reached": False
        },
        {
            "slug": "self_knockout",
            "is_reached": True
        },
        {
            "slug": "max_level",
            "is_reached": True
        },
        {
            "slug": "one_vs_seven",
            "is_reached": False
        },
        {
            "slug": "five_battles",
            "is_reached": False
        },
        {
            "slug": "three_defends",
            "is_reached": True
        }
                    ]
                        }

        with allure.step('Проверка корректности значений тела, исключая is_reached '):
            compare = DeepDiff(
                template_response, body,
                exclude_regex_paths=[
                    r"root\['data'\]\[\d+\]\['is_reached'\]"
                ]
            )
            assert not compare, compare

    @allure.title('Негативный тест на получение ачивок')
    def test_negative_get_achievements(self, api_session, check):

        with allure.step('Отправка GET-запроса на получение списка ачивок с '
                         'некорректным значением is_reached'):
            response = api_session.get(
                BASE_URL + 'achievements',
                params={'is_reached': 'hi'}
            )

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT

        body = response.json()

        with allure.step('Преобразование текста в объект python'):
            parsed_message = eval(body['message'])

        with allure.step('Soft-проверка на корректность status'):
            with check:
                assert body['status'] == 'error'

        with allure.step('Soft-проверка на корректность message'):
            with check:
                assert parsed_message == [{'input': 'hi', 'loc': ('query', 'is_reached'),
                                    'msg': 'Input should be a valid boolean, unable to interpret input',
                                    'type': 'bool_parsing'}]

@allure.suite('Тесты прохождения битвы покемонов')
class TestPokemonBattle:
    @allure.title('Битва покемонов - позитивный сценарий')
    def test_e2e_positive_battle(self, api_session, prepare_and_clear_battle):
        with allure.step('Поиск соперника'):
            response = api_session.get(
                BASE_URL + 'pokemons',
                params={'in_pokeball': 1},
            )

            body = response.json()['data']

            with allure.step('Проверка кода ответа'):
                assert response.status_code == HTTPStatus.OK

            available_pokemons = [x['id'] for x in body if x['trainer_id'] != my_trainer_id]
            enemy_pokemon_id = available_pokemons[0]
            attacking_pokemon_id = prepare_and_clear_battle

        with allure.step('Отправка POST-запроса на проведение битвы'):
            response = api_session.post(
                BASE_URL + 'battle',
                json={
                    "attacking_pokemon": attacking_pokemon_id,
                    "defending_pokemon": enemy_pokemon_id
                    }
            )

        body = response.json()

        with allure.step('Проверка успешности проведения битвы'):
            assert response.status_code == HTTPStatus.OK
            assert body["message"] == "Битва проведена"

        if body['result'] == 'Твой покемон проиграл':
            with allure.step('Получение информации о своем покемоне'):
                response = api_session.get(
                    BASE_URL + 'pokemons/' + attacking_pokemon_id
                )

                body = response.json()

            with allure.step('Проверка кода ответа'):
                assert response.status_code == HTTPStatus.OK

            with allure.step('Проверка корректности состояния покемона, если он проиграл битву'):
                assert body['in_pokeball'] == 0
                assert body['status'] == 0

        elif body['result'] == 'Твой покемон победил':
            with allure.step('Получение информации о своем покемоне'):
                response = api_session.get(
                    BASE_URL + 'pokemons/' + attacking_pokemon_id
                )

                body = response.json()

            with allure.step('Проверка кода ответа'):
                assert response.status_code == HTTPStatus.OK

            with allure.step('Проверка корректности состояния покемона, если он выйграл битву'):
                assert body['in_pokeball'] == 1
                assert body['status'] == 1

        else:
            pytest.fail(f"Неожиданный результат битвы: {body['result']}")

@allure.suite('Тесты Премиума')
class TestPremium:
    @allure.title('Позитивный тест - оплата прошла успешно')
    def test_e2e_positive_premium(self, api_session, cancel_premium_and_days):

        with allure.step('Получение рандомного количества дней подписки'):
            days = cancel_premium_and_days

        with allure.step('Отправка POST-запроса на оформление подписки'):
            response = api_session.post(
                'https://lavka.pokemonbattle.ru/' + 'payments',
                json={
                        "order_type": "premium",
                        "details": {
                        "days": days,
                        "card_number": '4444333322221111',
                        "card_name": "vlada abramova",
                        "card_actual": "01/28",
                        "card_cvv": "125",
                        "secure_code": "56456"
                                    }
                    }
            )

        body = response.json()

        with allure.step('Проверка корректности оформления подписки'):
            assert response.status_code == HTTPStatus.OK
            assert body['message'] == 'Транзакция успешна'
            assert body['days'] == days

        with allure.step('Отправка GET-запроса на получение информации о своем тренере'):
            response = api_session.get(
                BASE_URL + 'me',
            )

        body = response.json()['data'][0]

        with allure.step('Проверка статуса ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка наличия подписки'):
            assert body['is_premium'] == True


    @allure.title('Негативный тест - платеж не прошел - отклоненный платеж')
    @pytest.mark.parametrize('param, value, message',
                             [
                                 ('card_cvv', '300', 'Недостаточно средств для оплаты'),
                                 ('card_cvv', '400', 'Не верный CVV код для данной карты'),
                                 ('secure_code', '56455', 'Неправильно введен подтверждающий код 3D-secure')

                             ], ids=['нет денег на карте',
                                     'введен неверный cvv код',
                                     'неверный код от смс']
                             )
    def test_e2e_negative_premium_declined_payment(self, api_session, cancel_premium_and_days, param, value, message):

        with allure.step('Получение рандомного количества дней подписки'):
            days = cancel_premium_and_days

        body_json = {"order_type": "premium",
                "details": {
                    "days": days,
                    "card_number": '4444333322221111',
                    "card_name": "vlada abramova",
                    "card_actual": "01/28",
                    "card_cvv": "125",
                    "secure_code": "56456"
                           }
                }
        body_json['details'][param] = value

        with allure.step('Отправка POST-запроса на оформление подписки'):
            response = api_session.post(
                'https://lavka.pokemonbattle.ru/' + 'payments',
                json=body_json
            )
        body = response.json()

        with allure.step('Проверка ошибки оформления подписки'):
            assert response.status_code == 400
            assert body['message'] == message

        with allure.step('Отправка GET-запроса на получение информации о своем тренере'):
            response = api_session.get(
                BASE_URL + 'me',
            )

        body = response.json()['data'][0]

        with allure.step('Проверка статуса ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка отсутствия подписки'):
            assert body['is_premium'] == False

        with allure.step('Отправка GET-запроса на получение списка покупок моего тренера'):
            response = api_session.get(
                'https://lavka.pokemonbattle.ru/' + 'payments',
            )

        body = response.json()['data']

        with allure.step('Проверка статуса ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка записи данных о последней подписке'):
            assert body[0]['order_type'] == "premium"
            assert body[0]['details']['trainer_id'] == int(my_trainer_id)
            assert body[0]['details']['status'] == 0

    @allure.title('Негативный тест - платеж не прошел - ошибка валидации')
    @pytest.mark.parametrize('param, value, message',
                             [
                                 ('card_number', '111111', 'Некорректная длина номера карты'),
                                 ('card_actual', '01/21', 'Введена некорректная дата окончания срока действия карты, либо срок действия карты истек')

                             ], ids=['некорректный номер карты',
                                     'просроченная карта']
                             )
    def test_e2e_negative_premium_validation_error(self, api_session, cancel_premium_and_days, param, value, message):
        with allure.step('Получение рандомного количества дней подписки'):
            days = cancel_premium_and_days

        body_json = {"order_type": "premium",
                     "details": {
                         "days": days,
                         "card_number": '4444333322221111',
                         "card_name": "vlada abramova",
                         "card_actual": "01/28",
                         "card_cvv": "125",
                         "secure_code": "56456"
                     }
                     }
        body_json['details'][param] = value

        with allure.step('Отправка GET-запроса на получение списка покупок моего тренера до попытки оформить подписку'):
            response = api_session.get(
                'https://lavka.pokemonbattle.ru/' + 'payments',
            )

        with allure.step('Проверка статуса ответа'):
            assert response.status_code == HTTPStatus.OK

        count_of_entries_1 = len(response.json()['data'])

        with allure.step('Отправка POST-запроса на оформление подписки'):
            response = api_session.post(
                'https://lavka.pokemonbattle.ru/' + 'payments',
                json=body_json
            )
        body = response.json()

        with allure.step('Проверка ошибки оформления подписки'):
            assert response.status_code == 400
            assert body['message'] == message

        with allure.step('Отправка GET-запроса на получение информации о своем тренере'):
            response = api_session.get(
                BASE_URL + 'me',
            )

        body = response.json()['data'][0]

        with allure.step('Проверка статуса ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка отсутствия подписки'):
            assert body['is_premium'] == False

        with allure.step('Отправка GET-запроса на получение списка покупок моего тренера после попытки оформить подписку'):
            response = api_session.get(
                'https://lavka.pokemonbattle.ru/' + 'payments',
            )

        count_of_entries_2 = len(response.json()['data'])

        with allure.step('Проверка статуса ответа'):
            assert response.status_code == HTTPStatus.OK

        with allure.step('Проверка того, что количество записей в списке покупок не поменялось'):
            assert count_of_entries_1 == count_of_entries_2

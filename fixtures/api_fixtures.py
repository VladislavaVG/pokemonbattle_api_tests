import os
import random
from http import HTTPStatus

import allure
import pytest
import requests
from dotenv import load_dotenv

from config.api_config import BASE_URL
from data.api_constants import my_trainer_id
from helpers.api_helpers import ApiSession

load_dotenv()

@pytest.fixture(scope='session')
def api_session():

    with allure.step('Создание сессии'):
        with requests.Session() as session:
            with allure.step('Настройка токена авторизации'):
                session.headers.update({'trainer_token': os.getenv('POKEMONBATTLE_TOKEN')})

                yield ApiSession(session)

@pytest.fixture()
def prepare_and_clear_battle(api_session):
    with allure.step('Отправка GET-запроса на получение информации о своем тренере'):
        response = api_session.get(
            BASE_URL + 'me',
        )

        body = response.json()['data'][0]

    with allure.step('Проверка кода ответа'):
        assert response.status_code == HTTPStatus.OK

    if body['pokemons_in_pokeballs']:
        pokemon_id = body['pokemons_in_pokeballs'][0]['id']

    else:
        with allure.step('Отправка GET-запроса на получение информации о наличии у своего тренера живых покемонов'):
            response = api_session.get(
                BASE_URL + 'pokemons',
                params={'trainer_id': my_trainer_id, 'status': 1},
            )

            body = response.json()

        with allure.step('Проверка кода ответа'):
            assert response.status_code == HTTPStatus.OK

        if 'data' in body:
            pokemon_id = body['data'][0]['id']

        else:
            with allure.step('Отправка POST-запроса на создание покемона'):
                response = api_session.post(
                    BASE_URL + 'pokemons',
                    json={
                        "name": "Лондон",
                        "photo_id": -1
                    }
                )

            body = response.json()

            with allure.step('Проверка кода ответа'):
                assert response.status_code == HTTPStatus.CREATED

            pokemon_id = body['id']

        with allure.step('Отправка POST-запроса на поимку покемона в покебол'):
            response = api_session.post(
                BASE_URL + 'trainers/add_pokeball',
                json={'pokemon_id': pokemon_id},
            )

        body = response.json()

        with allure.step('Проверка успешности отправки покемона в покебол'):
            assert response.status_code == HTTPStatus.OK
            assert body['message'] == 'Покемон пойман в покебол'

    yield pokemon_id

    with allure.step('Отправка POST-запроса на нокаут покемона'):
        api_session.post(
            BASE_URL + 'pokemons/knockout',
            json={"pokemon_id": pokemon_id}
        )

@pytest.fixture()
def cancel_premium_and_days(api_session):

    with allure.step('Отправка POST-запроса на отмену premium-подписки'):
        response = api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'cancel_premium')
    days = random.randint(1, 999)

    yield days

    with allure.step('Отправка POST-запроса на отмену premium-подписки'):
        response = api_session.post(
            'https://lavka.pokemonbattle.ru/' + 'cancel_premium')




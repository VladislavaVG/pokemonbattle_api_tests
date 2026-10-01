from http import HTTPStatus
import requests
import pytest

BASE_URL = 'https://api.pokemonbattle.ru/v2/'


@pytest.fixture(scope='session')
def api_session():
    with requests.Session() as session:
        yield session

class TestTrainersGet:
    def test_get_trainers_by_city(self,api_session):
        city = "Tokyo"

        response = api_session.get(
            BASE_URL + 'trainers',
            params={'city': city}
        )

        body = response.json()

        assert response.status_code == HTTPStatus.OK

        for i in body['data']:
            assert i['city'].lower() == city.lower()

    def test_positive_get_trainer_by_id(self,api_session):
        id = '68680'
        name = "Vladislava"

        response = api_session.get(
            BASE_URL + 'trainers/' + id
        )

        body = response.json()

        assert response.status_code == HTTPStatus.OK

        assert body['id'] == id

        assert body['trainer_name'] == name

    def test_negative_get_trainer_by_id(self,api_session):
        id = '-100'

        response = api_session.get(
            BASE_URL + 'trainers/' + id
        )

        body = response.json()

        assert response.status_code == HTTPStatus.NOT_FOUND

        assert body['message'] == 'Тренер отсутствует'

    def test_get_trainers_by_city_sorted_by_desc_level(self, api_session):
        city = "Tokyo"

        response = api_session.get(
            BASE_URL + 'trainers',
            params={'city': city,
                    'sort': 'desc_level'}
        )

        body = response.json()

        assert response.status_code == HTTPStatus.OK

        for i in body['data']:
            assert i['city'].lower() == city.lower()

        for i in range(0, len(body['data']) - 1):
            assert int(body['data'][i]['level']) >= int(body['data'][i + 1][
                'level'])



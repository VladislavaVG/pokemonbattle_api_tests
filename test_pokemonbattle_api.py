from http import HTTPStatus
import requests
import pytest

BASE_URL = 'https://api.pokemonbattle.ru/v2/'
AUTH_HEADER = {'trainer_token': 'c61e42d0aeaaf3427ad1f4aed89eb77e'}
my_trainer_id = '68680'
my_name = "Vladislava"
random_trainer_id = '68641'

@pytest.fixture(scope='session')
def api_session():
    with requests.Session() as session:
        session.headers.update(AUTH_HEADER)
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
        response = api_session.get(
            BASE_URL + 'trainers/' + my_trainer_id
        )

        body = response.json()

        assert response.status_code == HTTPStatus.OK
        assert body['id'] == my_trainer_id
        assert body['trainer_name'] == my_name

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

# Задание 3

class TestChangePokemonName:
    def pokemons_knockout(self, api_session):
        response_before_knockout = api_session.get(
            BASE_URL + 'pokemons',
            params={'trainer_id': my_trainer_id}
        )

        body = response_before_knockout.json()

        if len(body) > 2:
            for i in body['data']:
                if i['status'] == 1:
                    res = api_session.post(
                        BASE_URL + 'pokemons/knockout',
                        json = {"pokemon_id": i['id']}
                    )
                    assert res.status_code == HTTPStatus.OK

        response_after_knockout = api_session.get(
            BASE_URL + 'pokemons',
            params={'trainer_id': my_trainer_id}
        )

        body = response_after_knockout.json()

        if len(body) > 2:
            for i in body['data']:
                assert i['status'] == 0

    def create_new_pokemon(self, api_session):
        res = api_session.post(
            BASE_URL + 'pokemons',
            json = {
                "name": "Маракеш",
                "photo_id": -1
            }
        )

        body = res.json()

        assert res.status_code == HTTPStatus.CREATED

        id_pokemon = body['id']

        return id_pokemon


    def test_change_pokemon_name(self, api_session):
        self.pokemons_knockout(api_session)
        new_pokemon_id = self.create_new_pokemon(api_session)

        response = api_session.patch(
            BASE_URL + 'pokemons',
            json = {
                "pokemon_id": new_pokemon_id,
                "name": "Бангкок"
            }
        )

        body = response.json()

        assert response.status_code == HTTPStatus.OK
        assert body['message'] == "Информация о покемоне обновлена"

        response = api_session.get(
            BASE_URL + 'pokemons/' + str(new_pokemon_id),
        )

        body = response.json()

        assert response.status_code == HTTPStatus.OK
        assert body['name'] == 'Бангкок'

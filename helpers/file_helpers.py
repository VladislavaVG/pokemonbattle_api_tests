# Здесь читаем файл yaml и парсим его (yaml.safe_load(x))
# __file__ - объект, который содержит полный путь до файла, в котором находимся
# Path(__file__).parent.parent - корень проекта
from http import HTTPStatus
from pathlib import Path
import yaml

from config.api_config import BASE_URL
from data.api_constants import my_trainer_id


def load_yaml(filename: str) -> dict:
    path = Path(__file__).parent.parent / "schemas" / filename
    with path.open(mode="r", encoding='utf-8') as file:
        return yaml.safe_load(file)

def pokemons_knockout(api_session):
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

def create_new_pokemon(api_session):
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




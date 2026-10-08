import os

import pytest
import requests

@pytest.fixture(scope='session')
def api_session():
    with requests.Session() as session:
        session.headers.update({'trainer_token': os.getenv('POKEMONBATTLE_TOKEN')})
        yield session
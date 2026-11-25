# Здесь путь до файла, содержащего фикстуру
# Conftest кладется в корень папки проекта
# Сами фикстуры напрямую импортировать нельзя
import subprocess

pytest_plugins = ['fixtures.api_fixtures']


def pytest_addoption(parser):
    parser.addoption(
        '--html-report',
        action='store_true',
        default=False,
        help='Сгенерировать отчет в формате HTML в директорию allure report'
    )

# Писать хуки нужно здесь. Хуки - функции, которые выполняются на определенных этапах. Данный хук выполнится, когда закончится
# вся тестовая сессия.
# Здесь "session" это сессия самого pytest
# subprocess отвечает за запуск команд операционной системы


def pytest_sessionfinish(session):
    if session.config.getoption('--html-report'):
        subprocess.call(['allure', 'generate', '--clean', '--single-file', 'allure-results'])

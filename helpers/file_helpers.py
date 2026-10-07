# Здесь читаем файл yaml и парсим его (yaml.safe_load(x))
# __file__ - объект, который содержит полный путь до файла, в котором находимся
# Path(__file__).parent.parent - корень проекта


from pathlib import Path
import yaml

def load_yaml(filename: str) -> dict:
    path = Path(__file__).parent.parent / "schemas" / filename
    with path.open(mode="r", encoding='utf-8') as file:
        return yaml.safe_load(file)




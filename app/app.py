import os
import socket
import tempfile

from filelock import FileLock

from dotenv import load_dotenv
from flask import Flask, jsonify

# Читаем настройки из файла .env
load_dotenv()

PORT = int(os.getenv("PORT", "8080"))
DATA_FILE = os.getenv("DATA_FILE", "/data/counter.txt")

# Имя контейнера: внутри Docker hostname совпадает с ID/именем контейнера
CONTAINER_NAME = socket.gethostname()

SERVICE_NAME = os.getenv("SERVICE_NAME") or CONTAINER_NAME

app = Flask(__name__)
app.json.ensure_ascii = False  # чтобы русский текст в JSON был читаемым


def read_counter():
    print("Читаем счетчик")
    """Читает число из файла. Если файла ещё нет — считаем, что счётчик 0."""
    if not os.path.exists(DATA_FILE):
        return 0
    with open(DATA_FILE) as f:
        text = f.read().strip()
    return int(text) if text else 0


def write_counter(value):
    folder = os.path.dirname(DATA_FILE) or "."
    with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False) as tmp:
        try:
            tmp.write(str(value))
            tmp.close()
            os.replace(tmp.name, DATA_FILE)
        finally:
            if os.path.exists(tmp.name):
                os.unlink(tmp.name)

def ok_response(value):
    """Обычный ответ: счётчик, имя контейнера, путь к файлу."""
    return jsonify(
        counter=value,
        container=CONTAINER_NAME,
        service_name=SERVICE_NAME,
        data_file=DATA_FILE,
    )


def error_response(message, error):
    """Ответ с ошибкой и кодом 500."""
    return jsonify(
        error_message=message,
        details=str(error),
        container=CONTAINER_NAME,
        service_name=SERVICE_NAME,
        data_file=DATA_FILE,
    ), 500

@app.route("/health")
def health():
    """Health-check: файл счётчика читается и валиден."""
    try:
        read_counter()
    except (OSError, ValueError) as e:
        return error_response("Хранилище недоступно", e)
    return jsonify(status="ok", container=CONTAINER_NAME, service_name=SERVICE_NAME)

@app.route("/hit")
def hit():
    """Увеличивает счётчик на 1, сохраняет в файл и возвращает его."""
    try:
        os.makedirs(os.path.dirname(DATA_FILE) or ".", exist_ok=True)
        with FileLock(DATA_FILE + ".lock", timeout=10):
            value = read_counter() + 1
            write_counter(value)
    except (OSError, ValueError) as e:
        return error_response("Не удалось обновить счётчик в файле. " \
        "Проверьте, возможно вы выбрали режим для чтения ", e)
    return ok_response(value)


@app.route("/count")
def count():
    """Просто показывает текущее значение, ничего не записывая."""
    try:
        value = read_counter()
    except (OSError, ValueError) as e:
        return error_response("Не удалось прочитать счётчик из файла", e)
    return ok_response(value)


if __name__ == "__main__":
    # 0.0.0.0 — чтобы сервис был доступен снаружи контейнера
    app.run(host="0.0.0.0", port=PORT)                          
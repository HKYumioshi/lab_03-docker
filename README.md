# Лабораторная работа 3. Docker Compose

Две реплики Flask за Nginx. Общий счётчик хранится в `./data/counter.txt`.

## Запуск

Из папки `lab_03`. Compose читает настройки реплик из `backend-1.env` и `backend-2.env`.

```powershell
docker compose up --build -d --wait
docker compose ps
```

Nginx запускается после успешного `/health` у обеих реплик.

## Проверка

1. Несколько раз откройте [localhost/hit](http://localhost/hit). Поле `service_name` чередуется, `counter` растёт на единицу.
2. Сравните [localhost/count](http://localhost/count) с `data/counter.txt`.
3. В выводе `docker ps` порт `80` опубликован только у Nginx. Запрос к `localhost:8080` должен завершиться ошибкой подключения.

```powershell
curl.exe --max-time 3 http://localhost:8080
```

## Отказ реплики

```powershell
docker compose stop backend-1
```

На [localhost/hit](http://localhost/hit) отвечает `backend-2`, счётчик продолжает расти.

```powershell
docker compose start backend-1
```

## Точки отказа

- **Nginx.** Через него идут все запросы с хоста. При остановке Nginx обе реплики теряют внешний вход.

## Остановка

```powershell
docker compose down
```

Файл `data/counter.txt` сохраняется.

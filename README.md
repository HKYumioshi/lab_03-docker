# Лабораторная работа 3. Docker Compose

Nginx доступен на порту 8080 компьютера и по очереди передаёт их двум экземплярам Flask из ЛР2. Оба приложения слушают порт 8080 внутри сети Compose. Каждая реплика получает PORT, DATA_FILE и SERVICE_NAME через свой env_file. Файлы backend-1.env и backend-2.env уже заполнены, а .env.example содержит пустой шаблон.

## Запуск

Запустите Docker Desktop и откройте PowerShell в папке lab_03. Запросы к Nginx идут через http://localhost:8080.

```powershell
docker compose up --build -d --wait
docker compose ps
```

Compose запускает Nginx после успешной проверки /health у обеих реплик. Проверку выполняет curl внутри каждого контейнера приложения. Файл nginx.conf заменяет главный конфиг Nginx и задаёт группу backend_pool из двух реплик. В выводе ps у бэкендов будет статус healthy, а публикация порта 8080 будет указана у loadbalancer.

## Проверка

```powershell
1..4 | ForEach-Object { curl.exe -fsS http://localhost:8080/hit }
curl.exe -fsS http://localhost:8080/count
Get-Content ./data/counter.txt
docker compose port loadbalancer 80
```

В ответах /hit поле service_name чередуется между backend-1 и backend-2, а counter растёт на единицу. Значение из /count совпадает с содержимым файла на хосте. Последняя команда показывает, что порт 80 контейнера Nginx опубликован на порту 8080 компьютера. Порты Flask доступны внутри сети Compose.

## Остановка одной реплики

```powershell
docker compose stop backend-1
1..3 | ForEach-Object { curl.exe -fsS http://localhost:8080/hit }
docker compose up -d --wait backend-1
```

Пока первая реплика остановлена, запросы обслуживает backend-2. Первая попытка подключения к остановленной реплике может задержать ответ. После запуска backend-1 балансировщик снова начнёт передавать ей запросы.

## Ограничения архитектуры

Nginx остаётся единственной точкой входа. При его остановке клиент теряет доступ к обеим репликам. Отказ Docker-хоста останавливает весь стек, а повреждение общего файла затрагивает оба приложения. Блокировка файла защищает счётчик от потери увеличений при параллельных запросах. Атомарная замена позволяет читателям видеть целое значение во время записи.

## Завершение работы

```powershell
docker compose down
```

Файл data/counter.txt остаётся на хосте. При следующем запуске счёт продолжается с сохранённого значения.


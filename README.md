# Бэкенд для логирования экспериментов


Запуск:
```
docker compose up
```
После появления в консоли сообщений о завершении инициализации можно нажать кнопку d для отключения от потока сообщений конвейеров.
```
llm_lab_init_clickhouse exited with code 0
llm_lab_init_arangodb exited with code 0
```



Запуск при изменении docker-образа:
```
docker compose up --build
```

Завершение:
```
docker compose down
```

Просмотр запущенных docker-контейнеров:
```
docker ps -a
```

Для сервисов llm_lab_init_arangodb и llm_lab_init_clickhouse статус должен быть Exited, для остальных - Up.
```
$ docker logs llm_lab_init_arangodb
Connecting to db
Creating experiments collection
Creating forked_from collection
```


После первого запуска:
```
 ✔ Network lab_demo_default          Created
 ✔ Volume lab_demo_arangodb_data     Created
 ✔ Volume lab_demo_clickhouse_data   Created
 ✔ Container llm_lab_arangodb        Created
 ✔ Container llm_lab_clickhouse      Created
 ✔ Container llm_lab_api             Created
 ✔ Container llm_lab_init_arangodb   Created
 ✔ Container llm_lab_init_clickhouse Created
```


Просмотр содержимого и точки входа в контейнер с сервером:
```
docker exec -it llm_lab_api /bin/sh
```
Внутри контейнера будет:
```
# ls
app  requirements.txt
# pwd
/code
```
По умолчанию все команды будут запускаться из директории /code.


Просмотр томов (volumes):
```
docker volume ls
```
должны появиться тома:
```
local     lab_demo_arangodb_data
local     lab_demo_clickhouse_data
```

Для запуска скриптов инициализации с нуля удалите тома:
```
docker volume rm lab_demo_arangodb_data lab_demo_clickhouse_data
```

Логи инициализации ClickHouse:
```
$ docker logs llm_lab_init_clickhouse

-- Метрики обучения LLM: loss по шагам для каждого эксперимента.
CREATE TABLE IF NOT EXISTS llm_lab.training_loss (
    experiment_id String,
    step UInt32,
    loss Float32,
    timestamp DateTime DEFAULT now(),
    INDEX idx_loss_minmax loss TYPE minmax GRANULARITY 1
) ENGINE = MergeTree()
-- Главный индекс: данные физически лежат отсортированными по (experiment_id, step).
-- experiment_id первым — основной паттерн доступа: "все шаги для одного эксперимента".
ORDER BY (experiment_id, step);
```

Логи инициализации ArangoDB:
```
$ docker logs llm_lab_init_arangodb 
Выполнено успешное подключение к базе данных
Создана коллекция experiments
Создана edge-коллекция forked_from
```


Логи контейнера с API бэкенда:
```
$ docker logs llm_lab_api 
INFO:     Will watch for changes in these directories: ['/code']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [1] using WatchFiles
INFO:     Started server process [8]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

По адресу http://0.0.0.0:8000/docs - Swagger с конечными ручками (endpoint).


![alt text](docs/image.png)
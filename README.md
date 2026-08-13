# PostgreSQL → Kafka → ClickHouse Pipeline

Учебный pipeline для передачи событий пользователей из PostgreSQL через Apache Kafka в ClickHouse.

## Architecture

```text
PostgreSQL
    |
    | SELECT WHERE sent_to_kafka = FALSE
    v
Producer
    |
    | JSON messages
    v
Kafka topic: user_events_v2
    |
    v
Consumer
    |
    | INSERT
    v
ClickHouse
```

## PostgreSQL

Исходные события хранятся в таблице `user_logins_v2`.

Основные поля:

```text
id
username
event_type
event_time
sent_to_kafka
```

Поле `sent_to_kafka` используется для защиты от повторной отправки записей. По дефолту новые записи имеют:
`sent_to_kafka = FALSE`

## Producer

Producer подключается к PostgreSQL, выбирает только записи с `sent_to_kafka = FALSE`, преобразует их в JSON, отправляет сообщения в Kafka topic `user_events_v2`. Ждёт подтверждения успешной отправки от Kafka и далее выставляет `sent_to_kafka = TRUE`. 

При повторном запуске producer уже не выбирает эти строки и не отправляет их повторно.



## Kafka 
Kafka выступает промежуточным message broker между PostgreSQL и ClickHouse.

## Consumer

Consumer подписан на `user_events_v2`. Он получает JSON-сообщения из Kafka и сохраняет их в ClickHouse. Используется consumer group: `clickhouse-consumer`, что позволяет Kafka хранить offset обработанных сообщений.

## ClickHouse

Consumer автоматически создаёт таблицу:

```sql
CREATE TABLE IF NOT EXISTS user_logins_v2 (
    username String,
    event_type String,
    event_time DateTime
)
ENGINE = MergeTree()
ORDER BY event_time;
```

После получения сообщения consumer добавляет запись в эту таблицу.

## Run

Запустить Docker-контейнеры:

```bash
docker compose up -d
```

Проверить контейнеры:

```bash
docker compose ps
```

Инициализировать PostgreSQL:

```bash
python init_postgres.py
```

Запустить consumer:

```bash
python consumer.py
```

В отдельном терминале запустить producer:

```bash
python producer.py
```

Producer отправит только ранее не отправленные записи.

Для проверки защиты от дубликатов повторно запустить:

```bash
python producer.py
```

Уже обработанные записи не будут повторно отправлены, поскольку для них установлено:

```text
sent_to_kafka = TRUE
```


Таким образом, pipeline обеспечивает передачу данных PostgreSQL → Kafka → ClickHouse и предотвращает повторную отправку уже обработанных PostgreSQL-записей.

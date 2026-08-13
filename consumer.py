from kafka import KafkaConsumer
import json
import clickhouse_connect
from config import CLICKHOUSE_CONFIG, KAFKA_BOOTSTRAP_SERVERS


consumer = KafkaConsumer(
    "user_events",
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    group_id="clickhouse-consumer",
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)


client = clickhouse_connect.get_client(**CLICKHOUSE_CONFIG)

client.command("""
CREATE TABLE IF NOT EXISTS user_logins_v2 (
    username String,
    event_type String,
    event_time DateTime
) ENGINE = MergeTree()
ORDER BY event_time
""")

for message in consumer:
    data = message.value
    print("Received:", data)
    client.command(
        f"INSERT INTO user_logins_v2 (username, event_type, event_time) VALUES ('{data['user']}', '{data['event']}', toDateTime({data['timestamp']}))"
    )
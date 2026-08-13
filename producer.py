from kafka import KafkaProducer
import json
import time
import psycopg2
from config import POSTGRES_CONFIG, KAFKA_BOOTSTRAP_SERVERS


producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

conn = psycopg2.connect(**POSTGRES_CONFIG)
cursor = conn.cursor()

# Берём записи, которые ещё не отправляли в Kafka
cursor.execute("""
    SELECT
        id,
        username,
        event_type,
        extract(epoch FROM event_time)
    FROM user_logins_v2
    WHERE sent_to_kafka = FALSE
    ORDER BY id
""")
rows = cursor.fetchall()

for row in rows:
    row_id = row[0]
    data = {
        "user": row[1],
        "event": row[2],
        "timestamp": float(row[3])  # преобразуем Decimal → float
    }
    producer.send("user_events", value=data).get(timeout=10)
    # после успешной отправки ставим TRUE
    cursor.execute("""
               UPDATE user_logins_v2
               SET sent_to_kafka = TRUE
               WHERE id = %s
           """, (row_id,))
    conn.commit()
    print("Sent:", data)
    time.sleep(0.5)

producer.flush()
cursor.close()
conn.close()
print("Producer finished")
import psycopg2
import psycopg2
from config import POSTGRES_CONFIG


def init_postgres():
    conn = psycopg2.connect(**POSTGRES_CONFIG)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_logins_v2 (
            id BIGSERIAL PRIMARY KEY,
            username VARCHAR(255),
            event_type VARCHAR(255),
            event_time TIMESTAMP,
            sent_to_kafka BOOLEAN NOT NULL DEFAULT FALSE
        )
    """)

    conn.commit()

    cursor.close()
    conn.close()

    print("PostgreSQL table user_logins_v2 is ready")

def insert_test_data():
    conn = psycopg2.connect(**POSTGRES_CONFIG)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO user_logins_v2 (username, event_type, event_time)
        VALUES
            ('alice', 'login', NOW()),
            ('bob', 'login', NOW()),
            ('alice', 'logout', NOW()),
            ('charlie', 'login', NOW()),
            ('charlie', 'logout', NOW())
    """)

    conn.commit()
    cursor.close()
    conn.close()

if __name__ == "__main__":
    init_postgres()
    insert_test_data()
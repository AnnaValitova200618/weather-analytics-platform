"""Create only additive BI views, using the existing ClickHouse configuration."""
import os
from pathlib import Path
import clickhouse_connect
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[1]

def main():
    load_dotenv(ROOT / '.env', encoding='utf-8-sig')
    client = clickhouse_connect.get_client(host=os.getenv('CLICKHOUSE_HOST','localhost'),
        port=int(os.getenv('CLICKHOUSE_PORT','8123')),
        username=os.getenv('CLICKHOUSE_USER','weather_user'),
        password=os.environ['CLICKHOUSE_PASSWORD'], database='weather')
    try:
        if client.query('SELECT count() FROM (SELECT station_id FROM stations GROUP BY station_id HAVING count()>1)').first_row[0]:
            raise RuntimeError('Duplicate station IDs: fix the reference data before creating BI views')
        sql = (ROOT / 'analytics/sql/05_superset_views.sql').read_text(encoding='utf-8-sig')
        sql = '\n'.join(line for line in sql.splitlines() if not line.lstrip().startswith('--'))
        for statement in sql.split(';'):
            if statement.strip(): client.command(statement)
        print('Analytics views ready')
    finally:
        client.close()
if __name__ == '__main__': main()

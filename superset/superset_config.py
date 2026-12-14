import os
SECRET_KEY = os.environ['SUPERSET_SECRET_KEY']
from urllib.parse import quote
SQLALCHEMY_DATABASE_URI = "postgresql+psycopg2://superset:" + quote(os.environ["POSTGRES_PASSWORD"], safe="") + "@postgres/superset"
CACHE_CONFIG = {"CACHE_TYPE": "RedisCache", "CACHE_REDIS_URL": "redis://redis:6379/0",
                "CACHE_DEFAULT_TIMEOUT": 10, "CACHE_KEY_PREFIX": "weather_meta_"}
DATA_CACHE_CONFIG = dict(CACHE_CONFIG, CACHE_KEY_PREFIX="weather_data_")
WTF_CSRF_ENABLED = True
TALISMAN_ENABLED = False
FEATURE_FLAGS = {'DASHBOARD_NATIVE_FILTERS': True}
# Local single-process teaching environment; not a production deployment.

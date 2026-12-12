FROM apache/superset:3.1.0
USER root
RUN pip install --no-cache-dir 'clickhouse-connect==0.7.19' 'psycopg2-binary==2.9.9' 'redis==4.6.0' 'marshmallow<4'
USER superset

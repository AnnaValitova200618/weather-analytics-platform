"""Idempotent local BI provisioning for Superset 3.1."""
import json
import os
import uuid
from superset.app import create_app
app = create_app()
with app.app_context():
    from superset import db, security_manager
    from superset.models.core import Database
    from superset.models.slice import Slice
    from superset.models.dashboard import Dashboard
    from superset.connectors.sqla.models import SqlaTable
    user = security_manager.find_user(username=os.environ['ADMIN_USERNAME'])
    if not user:
        user = security_manager.add_user(os.environ['ADMIN_USERNAME'], 'Weather', 'Admin', os.environ['ADMIN_EMAIL'], security_manager.find_role('Admin'), os.environ['ADMIN_PASSWORD'])
    if not user:
        raise RuntimeError('Cannot provision admin')
    database = db.session.query(Database).filter_by(database_name='ClickHouse Weather').one_or_none()
    if not database:
        database = Database(database_name='ClickHouse Weather')
        db.session.add(database)
    from urllib.parse import quote
    database.set_sqlalchemy_uri('clickhousedb://weather_user:' + quote(os.environ['CLICKHOUSE_PASSWORD'], safe='') + '@clickhouse:8123/weather')
    db.session.commit()
    datasets = {}
    for name in ['analytics_readings','analytics_hourly']:
        ds = db.session.query(SqlaTable).filter_by(database_id=database.id, table_name=name, schema='weather').one_or_none()
        if ds is None:
            ds = SqlaTable(table_name=name, schema='weather', database=database, owners=[user])
            db.session.add(ds)
            db.session.commit()
        ds.fetch_metadata()
        for column in ds.columns:
            column.verbose_name = {'city':'Город','hour':'Час (UTC)','weather_type':'Тип погоды','station_id':'Станция'}.get(column.column_name, column.column_name)
        db.session.commit()
        datasets[name] = ds
    def metric(sql, label):
        return {'expressionType':'SQL','sqlExpression':sql,'label':label,'optionName':label,'hasCustomLabel':True}
    def chart(title, dataset, viz, params):
        ds = datasets[dataset]
        ch = db.session.query(Slice).filter_by(slice_name=title).one_or_none()
        if ch is None:
            ch = Slice(slice_name=title, owners=[user], datasource_id=ds.id, datasource_type='table', viz_type=viz)
            db.session.add(ch)
        ch.datasource_id=ds.id
        ch.datasource_type='table'
        ch.viz_type=viz
        ch.params=json.dumps(({'row_limit':10000,'datasource':f'{ds.id}__table','viz_type':viz,'time_range':'No filter','color_scheme':'supersetColors'} | params))
        db.session.commit()
        return ch
    count=metric('count()','Наблюдения')
    charts=[
        chart('Температура по городам','analytics_hourly','echarts_timeseries_line',{'granularity_sqla':'hour','x_axis':'hour','markerEnabled':True,'markerSize':6,'time_grain_sqla':'PT1H','metrics':[metric('sum(avg_temperature * readings_count) / nullIf(sum(readings_count),0)','Температура')],'groupby':['city'],'adhoc_filters':[]}),
        chart('Структура погоды','analytics_readings','pie',{'groupby':['weather_type'],'metric':count,'adhoc_filters':[],'show_legend':True,'donut':True,'labels_outside':True}),
        chart('Метки аномалий генератора','analytics_readings','table',{'query_mode':'aggregate','groupby':['city'],'metrics':[metric('countIf(is_anomaly=1)','Метки генератора'),count],'order_by_cols':[],'row_limit':5,'order_desc':True,'adhoc_filters':[]}),
        chart('Всего наблюдений','analytics_readings','big_number_total',{'metric':count,'adhoc_filters':[]}),
        chart('Станции на связи за 15 минут', 'analytics_readings', 'big_number_total', {
            'metric': metric('uniqExactIf(station_id, timestamp >= now() - INTERVAL 15 MINUTE)', 'Активные станции'),
            'adhoc_filters': [],
        }),
        chart('Сильный ветер по городам · доля наблюдений', 'analytics_readings', 'table', {
            'query_mode': 'aggregate', 'groupby': ['city'],
            'metrics': [metric('round(100 * countIf(wind_speed >= 15) / count(), 1)', 'Ветер ≥ 15, %'), count],
            'adhoc_filters': [], 'order_desc': True, 'show_cell_bars': True,
        }),
        chart('Поток данных по городам · наблюдений в час', 'analytics_hourly', 'echarts_timeseries_bar', {
            'granularity_sqla': 'hour', 'x_axis': 'hour', 'time_grain_sqla': 'PT1H',
            'metrics': [metric('sum(readings_count)', 'Наблюдения')],
            'groupby': ['city'], 'adhoc_filters': [], 'stack': 'Stack',
        }),
    ]
    dash=db.session.query(Dashboard).filter_by(slug='meteopulse').one_or_none()
    if dash is None:
        dash=Dashboard(dashboard_title='MeteoPulse | Аналитика погоды',slug='meteopulse',published=True,owners=[user])
        db.session.add(dash)
    dash.slices=charts
    layout={'DASHBOARD_VERSION_KEY':'v2','ROOT_ID':{'id':'ROOT_ID','type':'ROOT','children':['GRID_ID']},'GRID_ID':{'id':'GRID_ID','type':'GRID','children':[],'parents':['ROOT_ID']},'HEADER_ID':{'id':'HEADER_ID','type':'HEADER','meta':{'text':dash.dashboard_title}}}
    for i in range(0,len(charts),2):
        row=f'ROW-{i}';layout['GRID_ID']['children'].append(row)
        layout[row]={'id':row,'type':'ROW','children':[],'parents':['ROOT_ID','GRID_ID'],'meta':{'background':'BACKGROUND_TRANSPARENT'}}
        for ch in charts[i:i+2]:
            cid=f'CHART-{ch.id}';layout[row]['children'].append(cid)
            layout[cid]={'id':cid,'type':'CHART','children':[],'parents':['ROOT_ID','GRID_ID',row],'meta':{'chartId':ch.id,'width':12 if i == len(charts)-1 else 6,'height':48,'sliceName':ch.slice_name,'uuid':str(ch.uuid)}}
    dash.position_json=json.dumps(layout)
    dash.json_metadata=json.dumps({'refresh_frequency':10,'timed_refresh_immune_slices':[],'expanded_slices':{},'native_filter_configuration':[{'id':'NATIVE_FILTER-city','name':'Город','filterType':'filter_select','type':'NATIVE_FILTER','targets':[{'datasetId':datasets['analytics_readings'].id,'column':{'name':'city'}}],'defaultDataMask':{},'controlValues':{'multiSelect':True,'enableEmptyFilter':False,'inverseSelection':False,'searchAllOptions':False},'scope':{'rootPath':['ROOT_ID'],'excluded':[]},'cascadeParentIds':[],'chartsInScope':[c.id for c in charts]}]})
    db.session.commit()
    print('Dashboard provisioned:',dash.slug)

"""Verify provisioned charts and city filtering through Superset's HTTP API."""
import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv
ROOT = Path(__file__).resolve().parents[1]

def main():
    load_dotenv(ROOT / '.env', encoding='utf-8-sig')
    base = os.getenv('SUPERSET_URL', 'http://localhost:8088').rstrip('/')
    session = requests.Session()
    response = session.post(base+'/api/v1/security/login', json={
        'username':os.getenv('SUPERSET_ADMIN_USERNAME','admin'),
        'password':os.environ['SUPERSET_ADMIN_PASSWORD'], 'provider':'db', 'refresh':True},timeout=30)
    response.raise_for_status()
    session.headers['Authorization']='Bearer '+response.json()['access_token']
    csrf=session.get(base+'/api/v1/security/csrf_token/',timeout=30)
    csrf.raise_for_status()
    session.headers['X-CSRFToken']=csrf.json()['result']
    response=session.get(base+'/api/v1/dashboard/meteopulse/charts',timeout=30)
    response.raise_for_status()
    charts=response.json()['result']
    assert len(charts)==7, 'Expected exactly seven dashboard charts'
    results=[]
    for chart in charts:
        params=chart.get('form_data') or chart.get('params')
        if isinstance(params,str): params=json.loads(params)
        if not params:
            detail=session.get(base+f"/api/v1/chart/{chart['id']}",timeout=30)
            detail.raise_for_status(); params=json.loads(detail.json()['result']['params'])
        dataset_id=int(params['datasource'].split('__')[0])
        metrics=params.get('metrics') or [params['metric']]
        columns=list(params.get('groupby',[]))
        if params.get('x_axis'): columns.append(params['x_axis'])
        for city in [None,'Sochi']:
            query={'columns':columns,'metrics':metrics,'filters':[] if city is None else [{'col':'city','op':'IN','val':[city]}],
                   'time_range':'No filter','row_limit':10000}
            response=session.post(base+'/api/v1/chart/data',json={
                'datasource':{'id':dataset_id,'type':'table'},'force':True,
                'queries':[query],'result_format':'json','result_type':'full'},timeout=90)
            response.raise_for_status()
            payload=response.json()['result'][0]
            assert not payload.get('error'), payload.get('error')
            cached_response = session.post(base+'/api/v1/chart/data', json={
                'datasource': {'id': dataset_id, 'type': 'table'}, 'force': False,
                'queries': [query], 'result_format': 'json', 'result_type': 'full'}, timeout=90)
            cached_response.raise_for_status()
            cached = cached_response.json()['result'][0]
            assert cached.get('is_cached'), 'Repeated chart request did not use Redis cache'
            assert cached.get('data') == payload.get('data'), 'Cached result differs'
            rows=payload.get('data',[])
            if city and 'city' in columns:
                assert all(row['city']==city for row in rows)
            results.append({'chart':chart.get('slice_name',chart['id']),'city':city,'rows':len(rows)})
    target=ROOT/'analytics/results/superset-validation.json'
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS: seven charts, city filtering and repeated requests served from cache')
if __name__=='__main__': main()

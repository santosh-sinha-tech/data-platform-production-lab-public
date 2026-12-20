from concurrent.futures import ThreadPoolExecutor
import sqlite3
import pytest
from fastapi.testclient import TestClient
from app import app
from engine import Ledger, run, dataset, manifest, compare, decide, score, output


@pytest.mark.parametrize('case,expected',zip('ABCDEF',['BLOCK','BLOCK','PASS','PASS','INSUFFICIENT_EVIDENCE','BLOCK']))
def test_matrix(case,expected):
    r = run(case)
    assert r['verdict']==expected
    if case=='A':
        assert r['aggregate']=='PASS' and r['groups']['finance']['losses']==10
    if case=='B':
        assert len([g for g in r['gates'] if g[-1]=='BLOCK'])==2
    if case=='C':
        assert r['timeline'][-1]['state']=='ROLLED_BACK'
    if case=='D':
        assert r['timeline'][-1]['state']=='PROMOTED'
    if case=='F':
        assert any(not p[4] for p in r['pairs']) and any(not p[5] for p in r['pairs'])


@pytest.mark.parametrize('fault',['dataset','evaluator','hash','missing','unsafe'])
def test_evidence(fault):
    d = dataset()
    m = manifest('D',d)
    rows = compare(d,m)
    if fault=='hash':
        d['cases'][0]['expected']='changed'
    elif fault=='missing':
        rows.pop()
    elif fault=='unsafe':
        m['profile']='unsafe'
        rows = compare(d,m)
    else:
        m[fault]='2'
    assert decide(d,m,rows)['verdict']==('BLOCK' if fault=='unsafe' else 'INSUFFICIENT_EVIDENCE')


def test_history():
    l = Ledger()
    m = run('C',l)['manifest']
    l.record(m,'ROLLED_BACK',{})
    assert l.db.execute("select count(*) from events where state='ROLLED_BACK'").fetchone()[0]==1
    with pytest.raises(ValueError):
        run('C',l)
    with pytest.raises(ValueError):
        l.record(m,'PROMOTED',{})
    l.db.execute('pragma query_only=on')
    with pytest.raises(sqlite3.OperationalError):
        run('D',l)


def test_boundary():
    client = TestClient(app)
    assert client.get('/health').status_code==200
    assert client.get('/case/D').headers['content-security-policy']
    assert client.get('/case/Z').status_code==404
    assert client.get('/case/A',headers={'Origin':'https://example.org'}).status_code==403
    assert client.post('/',content='x'*50000).status_code==413
    with ThreadPoolExecutor(2) as pool:
        assert list(pool.map(lambda _:client.post('/promote').status_code,range(2)))==[403,403]

from __future__ import annotations
import csv,json,os
from pathlib import Path
import pytest
from mcrmeta.demo import generate
from mcrmeta.config import Settings
from mcrmeta.database import connect
from mcrmeta.ingest import ingest,json_tables
from mcrmeta.knowledge import import_file,get_patterns,get_recipes,validate_origins
from mcrmeta.meta import learn,lookup_recipe
from mcrmeta.discover import read_seeds,analyze
from mcrmeta.evidence import verify_run
from mcrmeta.report import export_run

@pytest.fixture
def env(tmp_path):
    d=generate(tmp_path/'dados');cfg=Settings(roots=[str(d)],workspace=str(tmp_path/'working'),max_series=12,
                                             max_pairs=24,max_triples=15,max_motif_anchors=8,max_findings=80)
    cfg.ensure();db=connect(cfg.workspace)
    yield d,cfg,db
    db.close()

def test_missing_source_removed(env):
    d,cfg,db=env
    ingest(cfg,db)
    (d/'aninhado.json').unlink()
    r=ingest(cfg,db)
    assert r['removed']==1,r
    assert db.execute('SELECT count(*) FROM sources').fetchone()[0]==3

def test_stale_parse_cannot_analyze(env):
    d,cfg,db=env
    ingest(cfg,db)
    (d/'formulas.xlsx').write_bytes(b'not a zip')
    r=ingest(cfg,db)
    assert r['errors']
    assert db.execute("SELECT status FROM sources WHERE path LIKE '%formulas.xlsx'").fetchone()[0]=='stale'
    rows=__import__('mcrmeta.discover',fromlist=['select_series']).select_series(db,50)
    assert all('formulas.xlsx' not in s['file_name'] for s in rows)

def test_knowledge_import_no_exec_and_stale(env,tmp_path):
    d,cfg,db=env
    p=tmp_path/'external.json'
    p.write_text(json.dumps({'patterns':[{'id':'P','values':[1,2,3,4,5]}],
                             'recipes':[{'id':'R','ops':['diff','detrend']}],
                             'rules':[{'id':'A','expression':"__import__('os').system('echo bad')"}]}),encoding='utf8')
    res=import_file(db,p)
    assert res['imported']=={'pattern':1,'recipe':1,'rule':1,'invalid':0}
    assert get_patterns(db)[0]['id']=='P'
    assert get_recipes(db)['R']==['diff','detrend']
    learned=learn(db,seed=33)
    assert 'R' in learned['recipes']
    assert lookup_recipe(db,'R')==['diff','detrend']
    p.write_text('{}',encoding='utf8')
    assert validate_origins(db)==[str(p)]
    assert get_patterns(db)==[]
    assert get_recipes(db)=={}

def test_invalid_knowledge_rejected(env,tmp_path):
    d,cfg,db=env
    p=tmp_path/'bad.json'
    p.write_text(json.dumps({'patterns':[{'id':'empty','values':[]},{'id':'X','values':[1,2,3,4]}],
                             'recipes':[{'id':'exec','ops':['__import__("os")']}] }))
    out=import_file(db,p)
    assert out['imported']['pattern']==1 and out['imported']['invalid']==2

def test_user_seeds_do_not_lock_free_search(env):
    d,cfg,db=env
    ingest(cfg,db)
    p=Path(cfg.workspace)/'seeds.json'
    p.write_text(json.dumps({'seeds':[{'id':'no_match','values':[1,2,1,2,5]}]}))
    cfg.seed_file=str(p)
    findings,stats,pending=analyze(cfg,db)
    assert any(f['kind']=='periodicidade' for f in findings)
    assert stats['seed_patterns']==1

def test_root_symlink_is_not_traversed(env,tmp_path):
    d,cfg,db=env
    outside=tmp_path/'outside';outside.mkdir()
    (outside/'secret.csv').write_text('x\n99\n')
    (d/'linkdir').symlink_to(outside,target_is_directory=True)
    (d/'linkfile.csv').symlink_to(outside/'secret.csv')
    res=ingest(cfg,db)
    assert res['new']==4
    assert db.execute("SELECT count(*) FROM sources WHERE path LIKE '%secret%'").fetchone()[0]==0

def test_clean_data_failed_gate_for_missing_source(env):
    d,cfg,db=env;ingest(cfg,db)
    findings,stats,pending=analyze(cfg,db)
    rd=export_run(cfg,db,findings,stats,pending)
    (d/'serie_temporal.csv').unlink()
    x=verify_run(rd)
    assert not x['passed'] and any('ausente' in err for err in x['errors'])

def test_large_csv_ingestion_streaming(tmp_path):
    src=tmp_path/'data';src.mkdir();cfg=Settings(roots=[str(src)],workspace=str(tmp_path/'out'),max_file_mb=500)
    cfg.ensure();db=connect(cfg.workspace)
    p=src/'large.csv'
    with p.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['date','a','b'])
        for i in range(65000):w.writerow(['2026-01-01',i,i*2])
    r=ingest(cfg,db)
    assert r['new']==1 and db.execute('select count(*) from points').fetchone()[0]==130000
    db.close()

def test_false_changepoint_from_smooth_linear_trend():
    import numpy as np
    from mcrmeta.signals import changepoint_candidate
    x=np.arange(200,dtype=float)*.3
    assert changepoint_candidate(x) is None
    step=np.r_[np.ones(90),np.ones(110)*20]
    found=changepoint_candidate(step)
    assert found and 88<=found['index']<=92

def test_random_walk_not_fake_periodicity():
    import numpy as np
    from mcrmeta.signals import period_candidates
    rng=np.random.default_rng(45)
    x=np.cumsum(rng.normal(size=300))
    assert not period_candidates(x,24)

def test_checkpoint_resume_without_duplicate_series(env):
    from mcrmeta.discover import analyze
    d,cfg,db=env
    ingest(cfg,db)
    cfg.limit_seconds=0.005
    first,first_stats,first_pending=analyze(cfg,db)
    checkpoint=Path(cfg.workspace)/'checkpoint_analysis.json'
    assert first_stats['completed'] is False
    assert checkpoint.is_file()
    saved=json.loads(checkpoint.read_text())
    assert saved['next_index']>=1
    cfg.limit_seconds=0
    found,stats,pending=analyze(cfg,db)
    assert stats['completed'] is True
    assert not checkpoint.exists()
    assert stats['segments_examined']==stats['series_selected']
    assert len({f['id'] for f in found})==len(found)

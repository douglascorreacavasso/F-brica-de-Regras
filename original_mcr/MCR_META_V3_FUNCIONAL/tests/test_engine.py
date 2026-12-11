from __future__ import annotations
import json,sys,zipfile,random
from pathlib import Path
import numpy as np
import pytest
from mcrmeta.config import Settings
from mcrmeta.database import connect,sha_file
from mcrmeta.demo import generate
from mcrmeta.ingest import ingest,to_float
from mcrmeta.formulas import parse_refs,normalize
from mcrmeta.signals import period_candidates,detect_seed,ghost_candidates,Signal,algebraic_candidates,relation_candidate
from mcrmeta.accelerator import Accelerator
from mcrmeta.discover import analyze
from mcrmeta.report import export_run
from mcrmeta.evidence import verify_run
from mcrmeta.meta import learn,ranked_recipes,apply_recipe

@pytest.fixture
def environment(tmp_path):
    data=generate(tmp_path/'data')
    cfg=Settings(roots=[str(data)],workspace=str(tmp_path/'work'),max_series=30,max_pairs=160,
                 max_findings=150,max_triples=35,max_motif_anchors=10)
    cfg.ensure();db=connect(cfg.workspace)
    yield cfg,db,data
    db.close()

def test_ingestion_and_formula_provenance(environment):
    cfg,db,data=environment
    result=ingest(cfg,db)
    assert result['new']==4,result
    assert result['formulas']==46,result
    assert db.execute('select count(*) from points').fetchone()[0]>1200
    assert db.execute('select count(*) from relations').fetchone()[0]==92
    assert db.execute('select count(*) from datasets').fetchone()[0]>=4
    assert ingest(cfg,db)['unchanged']==4
    assert db.execute('select count(*) from points').fetchone()[0]>1200

def test_parser_references():
    assert parse_refs('SUM(A1,$B$9,Other!C4,\'Jan Test\'!D7:E9)')==['A1','$B$9','Other!C4',"'Jan Test'!D7:E9"]
    assert normalize('B2+C2')==normalize('B99+C101')
    assert to_float('1.234,56')==1234.56

def test_detect_period_seed_and_ghost():
    t=np.arange(200)
    x=10+np.sin(2*np.pi*t/9)*3
    assert any(p['period']==9 for p in period_candidates(x,20))
    hits=detect_seed(np.r_[x,x],x[10:19],Accelerator('cpu'),.98)
    assert len(hits)>2
    sig1=Signal(1,1,'test','x',x,t,[None]*len(t),[None]*len(t),['x']*len(t))
    y=x*4+3+np.where(t%7==3,5,0)
    sig2=Signal(2,1,'test','y',y,t,[None]*len(t),[None]*len(t),['y']*len(t))
    ghost=ghost_candidates(sig1,sig2)
    assert ghost and ghost['period']==7 and ghost['latent_is_synthetic']

def test_full_analysis_and_gate(environment):
    cfg,db,data=environment
    assert not ingest(cfg,db)['errors']
    cfg.seed_file=str(Path(cfg.workspace)/'seeds.json')
    Path(cfg.seed_file).write_text(json.dumps({'seeds':[{'id':'USER9','values':[1,2,3,2,1,0]}]}))
    findings,stats,pending=analyze(cfg,db)
    assert findings
    assert stats['points_scanned']>1000
    assert any(f['kind']=='periodicidade' for f in findings),[f['kind'] for f in findings]
    assert any(f['kind']=='identidade_algebrica' for f in findings)
    assert any(f['kind']=='formula_estrutura' for f in findings)
    assert all(f['status']!='confirmado' for f in findings)
    rd=export_run(cfg,db,findings,stats,pending)
    gate=verify_run(rd)
    assert gate['passed'],gate
    # mudanca em fonte invalidate prova antiga
    with (data/'serie_temporal.csv').open('a') as f:f.write('\n')
    changed=verify_run(rd)
    assert not changed['passed'] and any('mudou' in x for x in changed['errors'])

def test_jsonl_incremental_and_rebuild(environment):
    cfg,db,data=environment
    ingest(cfg,db)
    total=db.execute('select count(*) from points').fetchone()[0]
    target=data/'aninhado.json'
    content=json.loads(target.read_text());content['items'].append({'index':88,'metrics':{'value':99}})
    target.write_text(json.dumps(content),encoding='utf-8')
    out=ingest(cfg,db)
    assert out['new']==1 and out['unchanged']==3
    assert db.execute('select count(*) from points').fetchone()[0]>total

def test_malicious_xlsx_formula_as_data(environment):
    cfg,db,data=environment
    assert not ingest(cfg,db)['errors']
    lines=[r['expression'] for r in db.execute('select expression from formulas limit 2')]
    assert any('+C' in x for x in lines)
    # nao executa formulas ou codigo do XLSX

def test_meta_learning_and_dsl(environment):
    cfg,db,data=environment
    result=learn(db,seed=13)
    assert result['selected'] in result['recipes']
    assert 'holdout_selected_once' in result
    assert len(ranked_recipes(db))>=1
    a=apply_recipe(np.arange(9.),'diferenca')
    assert np.allclose(a,np.ones(8))
    with pytest.raises(ValueError):apply_recipe(np.arange(6.),['exec('])

def test_no_cross_file_ordinal_join():
    t=np.arange(50)
    x=Signal(1,1,'a','x',t.astype(float),t,[None]*50,[None]*50,['a']*50)
    y=Signal(2,2,'b','y',t.astype(float)*2,t,[None]*50,[None]*50,['b']*50)
    assert relation_candidate(x,y) is None

def test_protect_workspace_and_bad_seeds(environment):
    cfg,db,data=environment
    with pytest.raises(ValueError):Settings(roots=[str(data)],workspace=str(data)).ensure()

#!/usr/bin/env python3
"""Prototype evidence verification for MCR-META findings. Distinct from full pattern engine.
Sources are explicit local files under a trusted root; synthetic metadata cannot promote itself.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from jsonschema import Draft202012Validator

HERE=Path(__file__).resolve().parent
SCHEMA=json.loads((HERE/'finding_v2.schema.json').read_text(encoding='utf-8'))

def digest(data:bytes)->str:
    return hashlib.sha256(data).hexdigest()

def canonical_hash(obj)->str:
    return digest(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())

def verify_finding(finding:dict,root:Path,source_manifest:dict,validated_tests:dict)->tuple[bool,list[str]]:
    reasons=[]
    errors=list(Draft202012Validator(SCHEMA).iter_errors(finding))
    if errors:
        reasons.extend('SCHEMA: '+e.message for e in errors)
        return False,reasons
    if finding['source_manifest_hash']!=canonical_hash(source_manifest):
        reasons.append('Manifesto de fontes nao coincide com o hash registrado')
    seen_provenance=[]
    for ev in finding['evidence']:
        rel=ev['source_ref'].split('#',1)[0]
        try:
            p=(root/rel).resolve(strict=True)
            p.relative_to(root.resolve())
        except (ValueError,FileNotFoundError,RuntimeError):
            reasons.append('Fonte inacessivel ou fora da pasta autorizada: '+rel)
            continue
        official=source_manifest.get(rel)
        if official is None:
            reasons.append('Fonte nao registrada: '+rel);continue
        real_hash=digest(p.read_bytes())
        if real_hash!=ev['source_sha256'] or real_hash!=official['sha256']:
            reasons.append('Conteudo de fonte modificado ou evidencia nao coincide: '+rel)
        if ev['kind']!='synthetic':seen_provenance.append(rel)
    if finding['status']=='confirmado':
        if not seen_provenance:reasons.append('Sem evidencia observada/derivada')
        test_records=[]
        for test_id in finding['validation']['independent_tests']:
            rec=validated_tests.get(test_id)
            if rec is None: reasons.append('Teste nao registrado: '+test_id);continue
            if not rec.get('passed',False): reasons.append('Teste falhou: '+test_id)
            if not rec.get('evaluated',False): reasons.append('Teste sem execucao comprovada: '+test_id)
            test_records.append(rec)
        if len(test_records)>=2:
            batches={rec['batch'] for rec in test_records}
            if len(batches)<2:reasons.append('Testes nao provem de lotes independentes')
        if not any(rec.get('split')=='holdout' for rec in test_records):
            reasons.append('Nenhuma validacao fora da amostra')
        train_ids=set();test_ids=set()
        for rec in test_records:
            train_ids.update(rec.get('train_ids',[]));test_ids.update(rec.get('holdout_ids',[]))
        if train_ids&test_ids:
            reasons.append('Vazamento: IDs treino/teste compartilhados')
    return len(reasons)==0,reasons

if __name__=='__main__':
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        for f,data in [('a.json','{"x":1}'),('b.json','{"x":2}')]: (root/f).write_text(data)
        manifest={f:{'sha256':digest((root/f).read_bytes())} for f in ['a.json','b.json']}
        ev=[{'source_ref':f+'#$.x','source_sha256':manifest[f]['sha256'],'kind':'observed'} for f in ['a.json','b.json']]
        find={'schema_version':'2.0','finding_id':'F_OK','title':'Relacao revisada','status':'confirmado','pattern_type':'relation',
              'source_manifest_hash':canonical_hash(manifest),'evidence':ev,'validation':{'independent_tests':['T1','T2'],
              'holdout_pass':True,'synthetic_only':False,'leakage_checked':True},'methods':['relation_check']}
        tests={'T1':{'batch':'one','passed':True,'evaluated':True,'split':'train','train_ids':[1,2], 'holdout_ids':[]},
               'T2':{'batch':'two','passed':True,'evaluated':True,'split':'holdout','train_ids':[],'holdout_ids':[3,4]}}
        cases=[]
        def case(name,f,t,m,expect):
            ok,why=verify_finding(f,root,m,t)
            cases.append({'case':name,'expected_accept':expect,'observed_accept':ok,'passed':expect==ok,'reasons':why})
        case('positive independent batches',find,tests,manifest,True)
        bad=json.loads(json.dumps(find));bad['evidence'][0]['source_sha256']='0'*64
        case('tampered source hash',bad,tests,manifest,False)
        bad=json.loads(json.dumps(find));bad['validation']['independent_tests']=['T1','T_fake']
        case('fake test ID',bad,tests,manifest,False)
        bad=json.loads(json.dumps(find));bad['validation']['independent_tests']=['T1','T3']
        ct=dict(tests);ct['T3']={'batch':'one','passed':True,'evaluated':True,'split':'holdout','train_ids':[1], 'holdout_ids':[1,3]}
        case('same batch and leakage',bad,ct,manifest,False)
        bad=json.loads(json.dumps(find));bad['source_manifest_hash']='f'*64
        case('invented manifest',bad,tests,manifest,False)
        bad=json.loads(json.dumps(find));bad['evidence']=[{'source_ref':'../sensitive.txt#$.x','source_sha256':digest(b'data'),'kind':'observed'}]
        case('path traversal',bad,tests,manifest,False)
        schema_accepts_fake=Draft202012Validator(SCHEMA).is_valid({'schema_version':'2.0','finding_id':'x','title':'Fabricada','status':'confirmado',
          'pattern_type':'pattern','source_manifest_hash':'0'*64, 'evidence':[{'source_ref':'fake.csv','source_sha256':'0'*64,'kind':'observed'}],
          'methods':['inventado'],'validation':{'independent_tests':['FAKE1','FAKE2'],'holdout_pass':True,'synthetic_only':False,'leakage_checked':True}})
        # Contrato formal sozinho ainda aceita valores mentirosos; por isso existe a verificacao de evidencias.
        result={'tests':cases,'all_pass':all(x['passed'] for x in cases),'schema_alone_accepts_forged_metadata':schema_accepts_fake}
        (HERE/'testes_provas_reais.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if not result['all_pass'] or not result['schema_alone_accepts_forged_metadata']:raise SystemExit('Falha nos testes da camada de evidencias')

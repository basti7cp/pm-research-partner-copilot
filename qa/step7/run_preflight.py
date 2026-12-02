#!/usr/bin/env python3
"""Offline acceptance exercise. All approved claims are SYNTHETIC, not market evidence."""
import argparse,copy,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests')]
from helpers import run_fixture,approved_case,synthetic_review_with_assessments
from import_legacy import initial_research
from review_state import derive_final
from storage import read_json,write_json_atomic,sha256_file

INSTRUCTIONS=['.github/copilot-instructions.md','prompts/system.md','prompts/routing.json',
 'prompts/masters/ethernet.md','docs/data-contract.md','docs/implementation-notes.md',
 'docs/workflow.md','docs/copilot-operation.md','knowledge/index.md']
class Preflight:
 def __init__(self,out):
  self.out=out.resolve();self.out.mkdir(parents=True,exist_ok=False)
  self.catalog=read_json(ROOT/'config/catalog.json');self.records=[];self.cases={}
 def check(self,label,condition):
  if not condition:raise AssertionError(label)
  self.records.append({'check':label,'result':'passed'})
 def cli(self,rd,op,*extra,registry=None,expected=0):
  args=[sys.executable,str(ROOT/'scripts/run_pipeline.py'),op,'--run-dir',str(rd),*extra]
  if registry:args+=['--baselines',str(registry)]
  p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True)
  self.check(f'{rd.name}: {op} {" ".join(extra)} exits {expected}',p.returncode==expected)
  return p
 def pinned_run(self,name,language='de',policy='self_allowed'):
  run=run_fixture(['krohne','abb'],['coriolis','pressure'],['ethernet_apl','poe','podl'])
  run.update(run_id='SYNTHETIC-'+name,language=language,review_policy=policy,
   execution_context={'surface':'offline-python-acceptance','model':None},
   instruction_refs=[{'path':p,'sha256':sha256_file(ROOT/p)} for p in INSTRUCTIONS],
   catalog_ref={'path':'config/catalog.json','sha256':sha256_file(ROOT/'config/catalog.json')})
  return run
 def fixture(self,run):
  research=initial_research(run,self.catalog);decisions=[]
  statuses={('krohne','coriolis','ethernet_apl'):'available',('krohne','coriolis','poe'):'available',
   ('krohne','coriolis','podl'):'available',('krohne','pressure','ethernet_apl'):'planned',
   ('abb','coriolis','ethernet_apl'):'not_available',('abb','coriolis','poe'):'available',
   ('abb','pressure','podl'):'available'}
  _,_,template=approved_case()
  for i,cov in enumerate(research['coverage'],1):
   key=tuple(cov[k] for k in ['company_id','principle_id','technology_id']);status=statuses.get(key,'no_info');q=f'q{i}'
   cov.update(research_state='searched',review_state='completed',search_ids=[q],provisional_status=status)
   search={'search_id':q,'coverage_ids':[cov['coverage_id']],'query':'SYNTHETIC fixture only; no web access',
    'executed_at':'2026-10-19','outcome':'no_sufficient_evidence' if status=='no_info' else 'relevant_found','result_source_ids':[]}
   research['searches'].append(search)
   decision=copy.deepcopy(template['decisions'][0]);decision.update(decision_id=f'd{i}',reason='SYNTHETIC fixture; not a manufacturer review')
   if status=='no_info':
    decision.update(target_type='coverage',target_id=cov['coverage_id'],final_status='no_info',evidence_ids=[],approved_profiles=[],checks={},confidence=None)
   else:
    _,r,_=approved_case(cov['technology_id']);candidate=r['candidates'][0];source=r['sources'][0];ev=r['evidence'][0]
    cid=f'c{i}';sid=f's{i}';eid=f'e{i}'
    candidate.update(candidate_id=cid,coverage_id=cov['coverage_id'],product_scope='SYNTHETIC DEVICE '+cid,
     product_scope_id='synthetic-'+cid,provisional_status=status,evidence_ids=[eid],search_ids=[q])
    if status!='available':candidate['communication_profiles']=[]
    source.update(source_id=sid,title='SYNTHETIC TEST SOURCE '+sid,url='https://example.invalid/'+sid)
    ev.update(evidence_id=eid,source_id=sid,candidate_id=cid,claim_scope='SYNTHETIC '+status+' '+cov['coverage_id'],pdf_visual_check='not_applicable')
    if cov['technology_id']!='ethernet_apl' or status!='available':ev['supports_fields']=['status']
    cov['candidate_ids']=[cid];search['result_source_ids']=[sid]
    research['candidates'].append(candidate);research['sources'].append(source);research['evidence'].append(ev)
    decision.update(target_id=cid,final_status=status,approved_scope=candidate['product_scope'],evidence_ids=[eid],approved_profiles=candidate['communication_profiles'],
     historical_checks={'baseline_supported':True,'historical_scope_matches':True,'historical_evidence_ids':[eid],'reason':'Synthetic same status at baseline'})
    if status=='planned':decision['checks'].update(explicit_official_plan=True,plan_scope_matches=True)
    if status=='not_available':decision['checks'].update(explicit_official_negative=True,entire_category_scope_covered=True)
   decisions.append(decision)
  cov=next(c for c in research['coverage'] if c['coverage_id']=='krohne|coriolis|ethernet_apl');cid=cov['candidate_ids'][0]
  parent=next(d for d in decisions if d['target_id']==cid)
  ev=copy.deepcopy(next(e for e in research['evidence'] if e['candidate_id']==cid))
  ev.update(evidence_id='license-evidence',claim_scope='SYNTHETIC license claim',supports_fields=['license_model'])
  research['evidence'].append(ev);next(c for c in research['candidates'] if c['candidate_id']==cid)['evidence_ids'].append(ev['evidence_id'])
  research['criteria']=[{'criterion_id':'license','candidate_id':cid,'key':'license_model','value':'SYNTHETIC LICENSE','evidence_ids':[ev['evidence_id']]}]
  decision=copy.deepcopy(parent);decision.update(decision_id='license-review',target_type='criterion',target_id='license',final_status=None,
   evidence_ids=[ev['evidence_id']],checks={'criterion_value_supported':True});decisions.append(decision)
  reviews={**copy.deepcopy(template),'run_id':run['run_id'],'reviewer_identity':'SYNTHETIC fixture assertions, no real reviewer','decisions':decisions}
  return research,reviews,cid
 def exercise(self,name,language='de',policy='self_allowed',pdf_block=False):
  rd=self.out/name;rd.mkdir();run=self.pinned_run(name,language,policy)
  original=rd/'synthetic-original.csv';original.write_text('SYNTHETIC BASELINE,NOT MANUFACTURER DATA\n')
  run['baseline_sha256']=sha256_file(original)
  research,reviews,cid=self.fixture(run)
  old_run=copy.deepcopy(run);old_run['review_policy']='self_allowed';old_run['current_as_of']=run['baseline_as_of']
  old_r=copy.deepcopy(research);old_v=copy.deepcopy(reviews)
  old_c=next(c for c in old_r['candidates'] if c['candidate_id']==cid);old_c.update(provisional_status='planned',communication_profiles=[])
  next(c for c in old_r['coverage'] if c['coverage_id']==old_c['coverage_id'])['provisional_status']='planned'
  old_anchor=next(e for e in old_r['evidence'] if e['candidate_id']==cid and e['relationship']=='anchor')
  old_anchor.update(claim_scope='SYNTHETIC explicit roadmap at baseline',paraphrase='SYNTHETIC planned device at baseline')
  old_d=next(d for d in old_v['decisions'] if d['target_id']==cid and d['target_type']=='candidate')
  old_d.update(final_status='planned',approved_profiles=[]);old_d['checks'].update(explicit_official_plan=True,plan_scope_matches=True)
  baseline,problems=derive_final(old_run,old_r,synthetic_review_with_assessments(old_run,old_r,old_v),self.catalog)
  self.check(name+': synthetic normalized baseline complete',baseline['coverage_complete'] and not any(p.code.startswith('E_') for p in problems))
  normalized=rd/'synthetic-normalized.json';write_json_atomic(normalized,baseline)
  registry=rd/'synthetic-registry.json';write_json_atomic(registry,{'schema_version':'1.0','baselines':[{
   'baseline_id':run['baseline_id'],'route_id':'ethernet','as_of':run['baseline_as_of'],'approval_state':'approved',
   'original_path':str(original),'original_sha256':run['baseline_sha256'],'normalized_path':str(normalized),'normalized_sha256':sha256_file(normalized)}]})
  current_anchor=next(e for e in research['evidence'] if e['candidate_id']==cid and e['relationship']=='anchor')
  current_anchor['valid_from']='2026-10-01'
  next(s for s in research['sources'] if s['source_id']==current_anchor['source_id'])['revision_date']='2026-10-01'
  next(d for d in reviews['decisions'] if d['target_id']==cid and d['target_type']=='candidate')['historical_checks']={'baseline_supported':False}
  event=copy.deepcopy(current_anchor);event.update(evidence_id='launch-event',source_id='launch-source',
   claim_scope='SYNTHETIC availability event 2026-10-01',supports_fields=['event_date'],relationship='support',temporal_basis='dated_event',event_type='availability_start',event_date='2026-10-01')
  research['sources'].append({'source_id':'launch-source','title':'SYNTHETIC launch source','url':'https://example.invalid/launch',
   'source_type':'official_release','access_state':'retrieved','retrieved_at':'2026-10-19','publication_date':'2026-10-01','revision_date':None})
  research['evidence'].append(event);next(c for c in research['candidates'] if c['candidate_id']==cid)['evidence_ids'].append(event['evidence_id'])
  launch_review=next(d for d in reviews['decisions'] if d['target_id']==cid and d['target_type']=='candidate')
  launch_review['evidence_ids'].append(event['evidence_id'])
  launch_review['event_checks']={'event_scope_matches':True,'event_evidence_ids':[event['evidence_id']],'reason':'Synthetic exact product launch'}
  secondary=copy.deepcopy(current_anchor)
  secondary.update(evidence_id='context-article',source_id='context-source',relationship='support',supports_fields=['background'])
  research['sources'].append({'source_id':'context-source','title':'SYNTHETIC secondary context','url':'https://example.invalid/context',
   'source_type':'third_party','access_state':'retrieved','retrieved_at':'2026-10-19','publication_date':None,'revision_date':None})
  research['evidence'].append(secondary)
  next(c for c in research['candidates'] if c['candidate_id']==cid)['evidence_ids'].append('context-article')
  launch_review['evidence_ids'].append('context-article')
  if pdf_block:
   ev=next(e for e in research['evidence'] if e['evidence_id']=='license-evidence');ev.update(pdf_required=True,pdf_visual_check='not_applicable')
  write_json_atomic(rd/'run.json',run);self.cli(rd,'init',registry=registry)
  write_json_atomic(rd/'research.json',research,overwrite=True);self.cli(rd,'freeze','--round','round-001',registry=registry)
  receipt=read_json(rd/'snapshots/round-001.receipt.json');reviews.update(snapshot_sha256=receipt['research_sha256'])
  write_json_atomic(rd/'reviews/round-001.json',synthetic_review_with_assessments(run,research,reviews))
  self.cli(rd,'validate','--round','round-001',registry=registry)
  blocked=policy!='self_allowed' or pdf_block
  if blocked:self.cli(rd,'build','--round','round-001',registry=registry,expected=2)
  self.cli(rd,'build','--round','round-001',*(['--allow-partial'] if blocked else []),registry=registry)
  f=read_json(rd/'output/round-001/final.json');changes=read_json(rd/'output/round-001/changes.json')['changes']
  self.check(name+': 12 coverage cells',len(f['cells'])==12)
  self.check(name+': release matches actual policy/criterion gate',f['content_release']==('partial' if blocked else 'approved'))
  if not blocked:
   self.check(name+': exactly one dated market event',len(changes)==1 and changes[0]['delta_type']=='new' and changes[0]['market_change']=='yes')
   pc=changes[0]['product_changes']
   self.check(name+': launch event tied to changed product',len(pc)==1 and pc[0]['new_candidate_id']==cid
      and pc[0]['delta_type']=='new' and pc[0]['evidence_ids']==['launch-event'])
   self.check(name+': history not transferred between candidates',
      next(p for c in f['cells'] for p in c['products'] if p['candidate_id']==cid)['historical_state']=='open'
      and all(p['historical_state']=='supported' for c in f['cells'] for p in c['products'] if p['candidate_id']!=cid))
   claim=next(p for c in f['cells'] for p in c['products'] if p['candidate_id']==cid)
   self.check(name+': final cutoffs bound to run',f['baseline_as_of']==run['baseline_as_of'] and f['current_as_of']==run['current_as_of'] and baseline['current_as_of']==run['baseline_as_of'])
   self.check(name+': historical tasks independent from current release',any(t['candidate_id']==cid and t['as_of']==run['baseline_as_of'] for t in f['historical_tasks']) and f['coverage_complete'])
   self.check(name+': secondary context retained without approval','context-article' in claim['context_evidence_ids']
     and 'context-article' not in claim['evidence_ids'] and bool(claim['status_anchor_ids']))
   audit=next(a for a in f['evidence_review'] if a['evidence_id']=='context-article')
   self.check(name+': context never has effective fields',audit['usage']=='context' and audit['effective_fields']==[] and audit['target_released'])
  if policy!='self_allowed':self.check(name+': no approval from self under independent policy',all(c['final_status'] is None for c in f['cells']))
  if pdf_block:self.check(name+': PDF criterion withheld',f['criteria'][0]['value'] is None)
  self.inspect_excel(rd,language,blocked)
  self.cases[name]={'relative_path':name,'language':language,'content_release':f['content_release'],'coverage':len(f['cells']),
   'workbook_sha256':sha256_file(rd/'output/round-001/market_intelligence.xlsx'),'synthetic':True}
  return rd,registry,f
 def inspect_excel(self,rd,language,blocked):
  import openpyxl
  out=rd/'output/round-001';manifest=read_json(out/'manifest.json')
  for name,digest in manifest['output_hashes'].items():self.check(rd.name+': output hash '+name,sha256_file(out/name)==digest)
  w=openpyxl.load_workbook(out/'market_intelligence.xlsx',read_only=False,data_only=True)
  self.check(rd.name+': six sheets readable',len(w.sheetnames)==6)
  self.check(rd.name+': synthetic title', 'SYNTHETIC' in w.worksheets[0]['A1'].value)
  source=w['Sources' if language=='en' else 'Quellenverzeichnis'];self.check(rd.name+': source filter/panes',bool(source.auto_filter.ref) and source.freeze_panes=='D2')
  self.check(rd.name+': technical acceptance remains separate',manifest['export_release']=='pending_independent_and_visual_checks')
  self.check(rd.name+': full print areas and landscape',all(s.print_area and s.page_setup.orientation=='landscape' for s in w.worksheets))
  matrices=[w['Ethernet-APL Matrix'],w['PoE-PoDL Matrix']]
  self.check(rd.name+': matrix fit width and data-only filters',all(s.sheet_properties.pageSetUpPr.fitToPage and s.page_setup.fitToWidth==1 and s.page_setup.fitToHeight==0 and s.freeze_panes=='B5' and s.auto_filter.ref.startswith('A4:') and int(''.join(c for c in s.auto_filter.ref.split(':')[1] if c.isdigit()))<s.max_row for s in matrices))
  self.check(rd.name+': printed rows and repeated identifiers',all(s.print_title_rows=='$1:$4' and s.print_title_cols=='$A:$A' for s in matrices) and source.print_title_rows=='$1:$1' and source.print_title_cols=='$A:$C')
  details=[source,w['Change log' if language=='en' else 'Delta- und Change-Log'],w['Review status' if language=='en' else 'Prüfstand']]
  self.check(rd.name+': detail scale filters and panes',all(s.page_setup.paperSize==8 and s.page_setup.scale==100 and not s.sheet_properties.pageSetUpPr.fitToPage and s.auto_filter.ref for s in details) and [s.freeze_panes for s in details]==['D2','C2','C2'])
  self.check(rd.name+': draft or approved footer and no visual release',all(('DRAFT' if language=='en' else 'ENTWURF') in s.oddFooter.left.text if blocked else ('CONTENT APPROVED' if language=='en' else 'FACHLICH FREIGEGEBEN') in s.oddFooter.left.text for s in w.worksheets) and manifest['visual_excel_validation']=='not_run' and manifest['print_layout_version']=='1.0')
  summary_sheet=w['Management Summary']
  self.check(rd.name+': summary print width and sections',summary_sheet.page_setup.paperSize==9 and summary_sheet.page_setup.fitToWidth==1 and summary_sheet.page_setup.fitToHeight==0 and summary_sheet.freeze_panes=='A3' and summary_sheet.print_title_rows=='$1:$2' and len(summary_sheet.row_breaks.brk)==4)
  self.check(rd.name+': layout warnings recorded without visual approval',manifest['layout_warning_count']==sum(p['code']=='W_LAYOUT_OVERFLOW' for p in read_json(out/'problems.json')['problems']) and manifest['visual_excel_validation']=='not_run')
  metrics=read_json(out/'report_metrics.json');final=read_json(out/'final.json');comparison=read_json(out/'comparison.json')['changes']
  summary=list(w['Management Summary'].values);delta=w['Change log' if language=='en' else 'Delta- und Change-Log'];dr=list(delta.values)
  index={k:i for i,k in enumerate(dr[0])};cid='Coverage ID' if language=='en' else 'Coverage-ID'
  self.check(rd.name+': metrics coverage and numeric summary',metrics['completion']['total']==len(final['cells']) and metrics['completion']['completed']==sum(c['complete'] is True for c in final['cells']) and
    any(r[0]==('Completed positions' if language=='en' else 'Vollständig bearbeitete Positionen') and type(r[1])==int and r[1]==metrics['completion']['completed'] for r in summary))
  self.check(rd.name+': delta rows equal published comparison',len(dr[0])==24 and len(dr)-1==metrics['delta']['published'] and {r[index[cid]] for r in dr[1:]}=={x['coverage_id'] for x in comparison if x['delta_type']!='unchanged'})
  self.check(rd.name+': confirmed market count and quality consistency',metrics['delta']['confirmed_market_coverage']==sum(x['market_change']=='yes' and x['delta_type']!='unchanged' for x in comparison) and
    f"Bestätigte Marktänderungen (Coverage): {metrics['delta']['confirmed_market_coverage']}" in (out/'quality_report.md').read_text(encoding='utf-8') and
    any(r[0]==('Confirmed market changes (coverage)' if language=='en' else 'Bestätigte Marktänderungen (Coverage)') and r[1]==metrics['delta']['confirmed_market_coverage'] for r in summary))
  if not blocked:
   self.check(rd.name+': APL profile visible',w['Ethernet-APL Matrix']['B5'].value=='PROFINET')
   self.check(rd.name+': planning shown',w['Ethernet-APL Matrix']['C5'].value==('planned' if language=='en' else 'in Planung'))
   self.check(rd.name+': negative status red',w['Ethernet-APL Matrix']['B6'].fill.fgColor.rgb=='FFF8696B')
   self.check(rd.name+': PoE+PoDL turquoise',w['PoE-PoDL Matrix']['B5'].value=='PoE + PoDL' and w['PoE-PoDL Matrix']['B5'].fill.fgColor.rgb=='FF00B0F0')
   self.check(rd.name+': PoDL blue',w['PoE-PoDL Matrix']['C6'].value=='PoDL' and w['PoE-PoDL Matrix']['C6'].fill.fgColor.rgb=='FF5B9BD5')
   review=w['Review status' if language=='en' else 'Prüfstand'];rr=list(review.values)
   headers=rr[0];by_id={row[0]:dict(zip(headers,row)) for row in rr[1:]}
   final=read_json(out/'final.json')
   self.check(rd.name+': review coverage IDs and filter',len(headers)==17 and len(by_id)==len(rr)-1==len(final['cells']) and set(by_id)=={c['coverage_id'] for c in final['cells']} and review.auto_filter.ref.endswith(str(len(rr))))
   status_header='Content status' if language=='en' else 'Fachstatus'
   profile_header='Approved communication profiles' if language=='en' else 'Freigegebene Kommunikationsprofile'
   status_labels={'available':'available','planned':'planned','no_info':'no information','not_available':'not available'} if language=='en' else self.catalog['statuses']
   self.check(rd.name+': review status and profiles match JSON',all(
     by_id[c['coverage_id']][status_header]==status_labels.get(c['final_status'],'') and
     (by_id[c['coverage_id']][profile_header] or '')==' / '.join(sorted(set(c['approved_profiles']))) for c in final['cells']))
   mapping_header='Product-specific profile mapping' if language=='en' else 'Produktbezogene Profilzuordnung'
   self.check(rd.name+': product profile and evidence mapping',all(
     {p['candidate_id']:(p['claim_status'],p['approved_profiles'],p['evidence_ids']) for p in json.loads(by_id[c['coverage_id']][mapping_header])}
     =={p['candidate_id']:(p['claim_status'],sorted(set(p['approved_profiles'])),sorted(set(p['evidence_ids']))) for p in c['products']} for c in final['cells']))
   audit=final['evidence_review']
   self.check(rd.name+': exact current profile evidence mapping',all(
     m['profile_evidence_ids']=={profile:sorted({a['evidence_id'] for a in audit if
       a['target_type']=='candidate' and a['target_id']==m['candidate_id'] and a['target_released'] is True
       and a['usage']=='decisive' and 'communication_profiles' in a['effective_fields']
       and profile in a['effective_profiles'] and a['evidence_id'] in m['evidence_ids']})
       for profile in m['approved_profiles']}
     for c in final['cells'] for m in json.loads(by_id[c['coverage_id']][mapping_header])))
   apl=w['Ethernet-APL Matrix'];scope=final['scope']
   colors={'available':'FF70AD47','planned':'FFFFD966','no_info':'FFBFBFBF','not_available':'FFF8696B'}
   self.check(rd.name+': all APL positions match JSON text and color',all(
     apl.cell(5+scope['company_ids'].index(c['company_id']),2+scope['principle_ids'].index(c['principle_id'])).value==
       ((' / '.join(sorted(set(c['approved_profiles']))) or 'Ethernet-APL') if c['final_status']=='available' else status_labels[c['final_status']])
     and apl.cell(5+scope['company_ids'].index(c['company_id']),2+scope['principle_ids'].index(c['principle_id'])).fill.fgColor.rgb==colors[c['final_status']]
     for c in final['cells'] if c['technology_id']=='ethernet_apl'))
   apl_labels=[row[0] for row in apl.values]
   power_labels=[row[0] for row in w['PoE-PoDL Matrix'].values]
   self.check(rd.name+': matrix-specific legends', 'PoE + PoDL' not in apl_labels and 'PoE + PoDL' in power_labels and
     ('available' if language=='en' else 'verfügbar') in apl_labels)
   delta=w['Change log' if language=='en' else 'Delta- und Change-Log']
   pc=[c.value for c in delta[1]].index('Product changes' if language=='en' else 'Produktänderungen')+1
   self.check(rd.name+': product delta and evidence exported','launch-event' in str(delta.cell(2,pc).value))
   rows=list(source.values);headers=rows[0]
   usage=headers.index('Usage' if language=='en' else 'Verwendung')
   typ=headers.index('Source type' if language=='en' else 'Quellenart')
   self.check(rd.name+': temporal export fields present',('Review cutoff' if language=='en' else 'Review-Stichtag') in headers and ('Temporal basis' if language=='en' else 'Zeitliche Belegart') in headers)
   self.check(rd.name+': source use and type exported',any(row[0]=='context-article' and row[usage]=='context' and row[typ]=='third_party' for row in rows[1:]))
  w.close()
 def real_import(self):
  rd=self.out/'real-baseline-draft';rd.mkdir();run=self.pinned_run('real-baseline-draft');run['run_kind']='baseline_audit'
  run['run_id']='real-baseline-draft';run['scope']={'company_ids':list(self.catalog['companies']),'principle_ids':list(self.catalog['principles']),'technology_ids':['ethernet_apl','poe','podl']}
  b=read_json(ROOT/'config/baselines.json')['baselines'][0];run.update(baseline_id=b['baseline_id'],baseline_as_of=b['as_of'],current_as_of=b['as_of'],baseline_sha256=b['original_sha256'])
  original=ROOT/b['original_path'];before=original.read_bytes();write_json_atomic(rd/'run.json',run)
  self.cli(rd,'init');self.cli(rd,'import-legacy','--input',str(original),'--format','baseline01')
  self.cli(rd,'freeze','--round','round-001');self.cli(rd,'validate','--round','round-001')
  self.cli(rd,'build','--round','round-001',expected=2);self.cli(rd,'build','--round','round-001','--allow-partial')
  f=read_json(rd/'output/round-001/final.json');changes=read_json(rd/'output/round-001/changes.json')['changes']
  self.check('Real baseline: 288 cells stay open',len(f['cells'])==288 and all(c['final_status'] is None for c in f['cells']))
  opened=read_json(rd/'output/round-001/open_coverage.json')['coverage']
  self.check('Real baseline: open coverage retains work metadata',
             len(opened)==288 and opened==f['cells'] and all(
             c['work_state']=='not_started' and c['research_state']=='not_started'
             and c['review_state']=='not_started' and c['block_reason'] is None for c in opened))
  self.check('Real baseline: 288 unclear comparisons, no invented market changes',
             len(changes)==288 and len({c['coverage_id'] for c in changes})==288
             and all(c['delta_type']=='unclear' and c['change_cause']=='unresolved'
                     and c['market_change']=='unknown' and c['event_date'] is None
                     and c['evidence_ids']==[] for c in changes))
  comparison=read_json(rd/'output/round-001/comparison.json')['changes']
  self.check('Real baseline: unclear comparisons retained in both JSON exports',comparison==changes)
  import openpyxl
  w=openpyxl.load_workbook(rd/'output/round-001/market_intelligence.xlsx',read_only=False,data_only=True)
  try:
   review_rows=list(w['Prüfstand'].values)
   work_col=review_rows[0].index('Bearbeitungsstand')
   self.check('Real baseline: all open work states visible in review sheet',
              len(review_rows)==289 and all(row[work_col]=='Nicht begonnen' for row in review_rows[1:]))
   self.check('Real baseline: APL open status visible in matrix',w['Ethernet-APL Matrix']['B5'].value=='Nicht begonnen')
   apl=w['Ethernet-APL Matrix']
   self.check('Real baseline: A3 full matrix filter and print area',
              apl.page_setup.paperSize==8 and apl.auto_filter.ref=='A4:I16'
              and ('$I$'+str(apl.max_row)) in str(apl.print_area) and apl.freeze_panes=='B5')
   self.check('Real baseline: print draft and detail header repeats',
              all('ENTWURF' in s.oddFooter.left.text for s in w.worksheets)
              and w['Prüfstand'].print_title_cols=='$A:$B' and w['Delta- und Change-Log'].print_title_cols=='$A:$D')
   self.check('Real baseline: all APL cells display open work, no positive status',all(
       row[col]=='Nicht begonnen' for row in list(w['Ethernet-APL Matrix'].values)[4:16] for col in range(1,9)))
   self.check('Real baseline: 17 review columns and unique coverage rows',len(review_rows[0])==17 and len({row[0] for row in review_rows[1:]})==288)
   self.check('Real baseline: open status and profiles remain empty',all(not row[review_rows[0].index('Fachstatus')] and not row[review_rows[0].index('Freigegebene Kommunikationsprofile')] and json.loads(row[review_rows[0].index('Produktbezogene Profilzuordnung')])==[] for row in review_rows[1:]))
   delta=list(w['Delta- und Change-Log'].values);rows=[dict(zip(delta[0],r)) for r in delta[1:]]
   self.check('Real baseline: all unclear comparisons visible in Excel',
              len(rows)==288 and {row['Coverage-ID'] for row in rows}=={c['coverage_id'] for c in changes}
              and all(row['Delta']=='Unklar' and row['Marktänderung']=='Unklar' for row in rows))
   metrics=read_json(rd/'output/round-001/report_metrics.json')
   self.check('Real baseline: summary metrics no invented market events',metrics['delta']['types']['unclear']==288 and metrics['delta']['confirmed_market_coverage']==0 and metrics['delta']['confirmed_product_introductions']==0)
   self.check('Real baseline: 288 open positions in numeric summary',any(r[0]=='Offene Positionen' and r[1]==288 and type(r[1])==int for r in w['Management Summary'].values))
   self.check('Real baseline: manifest covers metrics',read_json(rd/'output/round-001/manifest.json')['output_hashes']['report_metrics.json']==sha256_file(rd/'output/round-001/report_metrics.json'))
  finally:w.close()
  reconstruction=read_json(rd/'output/round-001/baseline_reconstruction.json')
  self.check('Real baseline: reconstruction remains unapproved draft',reconstruction['approval_state']=='draft_not_promoted' and not reconstruction['coverage_complete'])
  self.check('Real baseline: original rows and cutoff preserved',reconstruction['as_of']==b['as_of'] and reconstruction['original_sha256']==b['original_sha256'] and len(reconstruction['rows'])==len(read_json(rd/'import_report.json')['rows']))
  self.check('Real baseline: no historic status invented',all(c['status'] is None for c in reconstruction['coverage']))
  self.check('Real baseline original byte-preserved',before==original.read_bytes())
  self.cases['real-baseline-draft']={'synthetic':False,'content_release':'partial','coverage':288,'workbook_sha256':sha256_file(rd/'output/round-001/market_intelligence.xlsx')}
 def run(self):
  de,reg,fd=self.exercise('complete-de');en,_,fe=self.exercise('complete-en','en')
  self.check('DE/EN facts identical',fd['cells']==fe['cells'] and fd['criteria']==fe['criteria'])
  self.exercise('independent-review-missing',policy='independent_required')
  self.exercise('criterion-pdf-missing',pdf_block=True)
  before=sha256_file(de/'snapshots/round-001.json');self.cli(de,'build','--round','round-001',registry=reg,expected=1)
  # Resume into a new round; original snapshot and output remain byte-identical.
  output_hash=sha256_file(de/'output/round-001/market_intelligence.xlsx')
  self.cli(de,'freeze','--round','round-002',registry=reg)
  v=read_json(de/'reviews/round-001.json');v.update(snapshot_ref='round-002.json',snapshot_sha256=read_json(de/'snapshots/round-002.receipt.json')['research_sha256'])
  write_json_atomic(de/'reviews/round-002.json',v);self.cli(de,'build','--round','round-002',registry=reg)
  self.check('Resume preserves first round snapshot',before==sha256_file(de/'snapshots/round-001.json'))
  self.check('Resume preserves first round output',output_hash==sha256_file(de/'output/round-001/market_intelligence.xlsx'))
  self.real_import()
  record={'date':'2026-10-19','checks':self.records,'check_count':len(self.records),'cases':self.cases,
   'limits':['Offline tests only; no Copilot/Enterprise execution','Synthetic approved records are not manufacturer evidence','Code review is self-review','No automatic baseline promotion or remote changes']}
  write_json_atomic(self.out/'results.json',record)
  print(json.dumps({'passed_checks':len(self.records),'cases':list(self.cases),'output':str(self.out)}))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output-dir',required=True,type=Path)
 args=parser.parse_args();Preflight(args.output_dir).run()
+str(apl.max_row) in str(apl.print_area) and apl.freeze_panes=='B5')
   self.check('Real baseline: print draft and detail header repeats',all('ENTWURF' in s.oddFooter.left.text for s in w.worksheets) and w['Prüfstand'].print_title_cols=='$A:$B' and w['Delta- und Change-Log'].print_title_cols=='$A:$D')
   self.check('Real baseline: all APL cells display open work, no positive status',all(
       row[col]=='Nicht begonnen' for row in list(w['Ethernet-APL Matrix'].values)[4:16] for col in range(1,9)))
   self.check('Real baseline: 17 review columns and unique coverage rows',len(review_rows[0])==17 and len({row[0] for row in review_rows[1:]})==288)
   self.check('Real baseline: open status and profiles remain empty',all(not row[review_rows[0].index('Fachstatus')] and not row[review_rows[0].index('Freigegebene Kommunikationsprofile')] and json.loads(row[review_rows[0].index('Produktbezogene Profilzuordnung')])==[] for row in review_rows[1:]))
   delta=list(w['Delta- und Change-Log'].values);rows=[dict(zip(delta[0],r)) for r in delta[1:]]
   self.check('Real baseline: all unclear comparisons visible in Excel',
              len(rows)==288 and {row['Coverage-ID'] for row in rows}=={c['coverage_id'] for c in changes}
              and all(row['Delta']=='Unklar' and row['Marktänderung']=='Unklar' for row in rows))
   metrics=read_json(rd/'output/round-001/report_metrics.json')
   self.check('Real baseline: summary metrics no invented market events',metrics['delta']['types']['unclear']==288 and metrics['delta']['confirmed_market_coverage']==0 and metrics['delta']['confirmed_product_introductions']==0)
   self.check('Real baseline: 288 open positions in numeric summary',any(r[0]=='Offene Positionen' and r[1]==288 and type(r[1])==int for r in w['Management Summary'].values))
   self.check('Real baseline: manifest covers metrics',read_json(rd/'output/round-001/manifest.json')['output_hashes']['report_metrics.json']==sha256_file(rd/'output/round-001/report_metrics.json'))
  finally:w.close()
  reconstruction=read_json(rd/'output/round-001/baseline_reconstruction.json')
  self.check('Real baseline: reconstruction remains unapproved draft',reconstruction['approval_state']=='draft_not_promoted' and not reconstruction['coverage_complete'])
  self.check('Real baseline: original rows and cutoff preserved',reconstruction['as_of']==b['as_of'] and reconstruction['original_sha256']==b['original_sha256'] and len(reconstruction['rows'])==len(read_json(rd/'import_report.json')['rows']))
  self.check('Real baseline: no historic status invented',all(c['status'] is None for c in reconstruction['coverage']))
  self.check('Real baseline original byte-preserved',before==original.read_bytes())
  self.cases['real-baseline-draft']={'synthetic':False,'content_release':'partial','coverage':288,'workbook_sha256':sha256_file(rd/'output/round-001/market_intelligence.xlsx')}
 def run(self):
  de,reg,fd=self.exercise('complete-de');en,_,fe=self.exercise('complete-en','en')
  self.check('DE/EN facts identical',fd['cells']==fe['cells'] and fd['criteria']==fe['criteria'])
  self.exercise('independent-review-missing',policy='independent_required')
  self.exercise('criterion-pdf-missing',pdf_block=True)
  before=sha256_file(de/'snapshots/round-001.json');self.cli(de,'build','--round','round-001',registry=reg,expected=1)
  # Resume into a new round; original snapshot and output remain byte-identical.
  output_hash=sha256_file(de/'output/round-001/market_intelligence.xlsx')
  self.cli(de,'freeze','--round','round-002',registry=reg)
  v=read_json(de/'reviews/round-001.json');v.update(snapshot_ref='round-002.json',snapshot_sha256=read_json(de/'snapshots/round-002.receipt.json')['research_sha256'])
  write_json_atomic(de/'reviews/round-002.json',v);self.cli(de,'build','--round','round-002',registry=reg)
  self.check('Resume preserves first round snapshot',before==sha256_file(de/'snapshots/round-001.json'))
  self.check('Resume preserves first round output',output_hash==sha256_file(de/'output/round-001/market_intelligence.xlsx'))
  self.real_import()
  record={'date':'2026-10-19','checks':self.records,'check_count':len(self.records),'cases':self.cases,
   'limits':['Offline tests only; no Copilot/Enterprise execution','Synthetic approved records are not manufacturer evidence','Code review is self-review','No automatic baseline promotion or remote changes']}
  write_json_atomic(self.out/'results.json',record)
  print(json.dumps({'passed_checks':len(self.records),'cases':list(self.cases),'output':str(self.out)}))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output-dir',required=True,type=Path)
 args=parser.parse_args();Preflight(args.output_dir).run()

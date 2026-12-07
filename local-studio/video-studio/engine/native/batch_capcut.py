"""UVT V1.6 R5: local, sequential batch operations on extracted work packages.
No CapCut UI automation; no modification to saved TTS drafts; no overwrites.
"""
import argparse, datetime, json, os, re, sys, tempfile, uuid
from pathlib import Path
from collections import Counter
import audit_output as A
import install as I
import sync_r41 as S
from runtime_env import resolve_tool
VERSION='UVT V1.6 R5'
MAX_PACKAGES=20

def default_root():
    return Path(os.environ.get('LOCALAPPDATA',''))/'CapCut/User Data/Projects/com.lveditor.draft'

def discover_packages(folder,include_synced=False):
    folder=folder.resolve()
    if not folder.is_dir(): raise ValueError('Work package folder does not exist: '+str(folder))
    paths=[]
    for current,dirs,files in os.walk(folder,followlinks=False):
        p=Path(current)
        dirs[:]=sorted(n for n in dirs if not (p/n).is_symlink() and n not in ('Draft','.git','node_modules','__pycache__') and (include_synced or n!='UVT_SYNCED'))
        if 'manifest.json' in files and (p/'Draft').is_dir():
            paths.append(p);dirs[:]=[]
        elif len(p.relative_to(folder).parts)>=8:dirs[:]=[]
        if len(paths)>(MAX_PACKAGES*2 if include_synced else MAX_PACKAGES):raise ValueError('Too many work packages; select a smaller folder (20 tasks).')
    if not paths: raise ValueError('No extracted work packages. Extract each ZIP into its own folder first.')
    return sorted(paths)

def describe(base):
    I.verify(base)
    plan=I.read(base/'timeline_plan.json'); d=I.read(base/'Draft/draft_content.json'); meta=I.read(base/'Draft/draft_meta_info.json')
    rid=plan['requestId']
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,59}',rid) or not S.task_name(d['name'],plan):
        raise ValueError('Unrecognized UVT project/request identity')
    # Stable daily template only; do not send already-synced projects back through TTS.
    synced=(base/'sync_timeline.json').is_file()
    if I.read(base/'export_mode.json').get('editable'): raise ValueError('Stable daily English packages only')
    if len(plan['scenes'])!=7 or len(d['tracks'][-1]['segments'])!=6: raise ValueError('Expected seven scenes and six narration clips')
    return {'requestId':rid,'title':d['name'],'draftId':meta['draft_id'],'timelineId':d['id'],'synced':synced},plan,d

def existing(base,root,info):
    dest=root/info['title']; idx=root/'root_meta_info.json'
    if not dest.exists():return False
    if not dest.is_dir() or dest.is_symlink():raise ValueError('Existing target is not a regular project directory')
    d=I.read(dest/'draft_content.json');m=I.read(dest/'draft_meta_info.json')
    if d['id']!=info['timelineId'] or m['draft_id']!=info['draftId']:raise ValueError('Existing target identity differs; not overwritten')
    entries=I.read(idx)['all_draft_store']; matches=[e for e in entries if str(e.get('draft_id','')).lower()==info['draftId'].lower()]
    if len(matches)!=1 or Path(matches[0].get('draft_fold_path','')).resolve()!=dest.resolve():raise ValueError('Existing target registry does not match; not overwritten')
    return True

def fingerprint(base):
    # Inputs affecting the sync; do not trust folder name or requestId alone.
    names=['manifest.json','timeline_plan.json','visual_timeline.json','estimated_timeline.json','audio-seed.json','export_mode.json']
    return {n:I.digest(base/n) for n in names}

def ready_project(base,root,plan,d,ff,probe,row):
    ready=[];row['projects']=[]
    for src in S.discover(root,d,plan):
        info={};row['projects'].append(info)
        try:
            voices=S.load_draft(base,d,plan,src,ff,info,probe)
            ready.append((src,voices,info))
        except Exception as e:info['error']=str(e)
    if not ready: return None,'WAIT_TTS' if not row['projects'] or all(not x.get('candidateCount') and not x.get('unrecognizedAudio') and x.get('identity') for x in row['projects']) else 'TTS_REVIEW_REQUIRED'
    if len(ready)!=1:return None,'AMBIGUOUS_TTS'
    src,voices,info=ready[0];row['selectedDraft']=str(src);row['ttsStatus']=info['status']
    # Do the same timing validation as the single-package preflight.
    rows,_=S.timing(plan,I.read(base/'visual_timeline.json')['scenes'],voices,I.read(base/'estimated_timeline.json')['scenes'])
    row['durationFrames']=rows[-1]['endFrame'];row['sourceVoiceEvidence']=[{k:s.get(k) for k in ('sha256','effectiveSourceUs','speed','outputDurationUs','warnings')} for _,s in voices]
    return voices,'TTS_READY'

def save_report(path,report):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=path.parent,delete=False) as f:
        tmp=Path(f.name);json.dump(report,f,ensure_ascii=False,indent=2)
    try:os.replace(tmp,path)
    finally:
        if tmp.exists():tmp.unlink()

def run(folder,root,mode,report_path,output_root=None,check_closed=I.closed,tools=resolve_tool):
    root=root.resolve();folder=folder.resolve();paths=discover_packages(folder,include_synced=mode=='install-synced')
    if mode=='install-synced':
        paths=[p for p in paths if (p/'sync_timeline.json').is_file()]
        if not paths:raise ValueError('No synchronized work packages found.')
    # Read-only against CapCut for scan/sync, but require CapCut closed for a stable snapshot.
    check_closed()
    if not root.is_dir() or not (root/'root_meta_info.json').is_file():raise ValueError('CapCut draft root or registry missing: '+str(root))
    ff=probe=None
    if mode in ('scan','sync'):
        ff=tools('ffmpeg');probe=tools('ffprobe')
    report={'version':VERSION,'mode':mode,'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packageRoot':str(folder),'capcutRoot':str(root),'items':[]}
    records=[]
    for base in paths:
        row={'package':str(base),'status':'FAIL'};report['items'].append(row)
        try:info,plan,d=describe(base);row.update(info);row['originalManifestSHA256']=I.digest(base/'manifest.json') if not info['synced'] else None;records.append((base,row,plan,d))
        except Exception as e:row['error']=str(e)
    counts=Counter((r['requestId'],r['synced']) for _,r,_,_ in records)
    for row in report['items']:
        if 'title' not in row:print('[FAIL] %s %s'%(row['package'],row.get('error','')),flush=True)
    for base,row,plan,d in records:
        try:
            if counts[(row['requestId'],row['synced'])]>1:raise ValueError('Duplicate request ID in same stage; select only one package per task')
            if mode in ('install','install-synced'):
                if existing(base,root,row):row['status']='ALREADY_INSTALLED'
                else:row['installation']=I.install(base,root,check_closed=check_closed);row['status']='INSTALLED'
            elif row['synced']:
                row['status']='SYNC_PACKAGE_READY';row['installed']=existing(base,root,row)
            else:
                check_closed();row['installed']=existing(base,root,row)
                fp=fingerprint(base);voices,state=ready_project(base,root,plan,d,ff,probe,row);row['status']=state
                if mode=='sync' and voices is not None:
                    # An output is reusable only for the same source package AND same verified TTS evidence.
                    parent=(output_root or (base.parent/'UVT_SYNCED')).resolve()
                    if parent==base.resolve() or base.resolve() in parent.parents:raise ValueError('Output directory must be outside original package')
                    parent.mkdir(parents=True,exist_ok=True)
                    evidence={'input':fp,'draft':row['selectedDraft'],'voices':row['sourceVoiceEvidence']}
                    previous=[]
                    for p in sorted(parent.iterdir()):
                        marker=p/'batch_sync_receipt.json'
                        if p.is_symlink() or not marker.is_file():continue
                        try:
                            if I.read(marker)==evidence:
                                I.verify(p);previous.append(p)
                        except Exception:continue
                    if len(previous)>1:raise ValueError('Multiple identical verified sync outputs; review manually')
                    if previous:row.update(status='ALREADY_SYNCED',output=str(previous[0]))
                    else:
                        if fingerprint(base)!=fp:raise ValueError('Source package changed during preflight')
                        out=parent/(row['requestId']+'-r4p1-'+uuid.uuid4().hex[:8]);r=S.build(base,out,voices);I.verify(out);save_report(out/'batch_sync_receipt.json',evidence)
                        row.update(status='SYNC_PACKAGE_CREATED',output=str(out),durationFrames=r['durationFrames'])
        except Exception as e:row.update(status='FAIL',error=str(e))
        print('[%s] %s %s'%(row['status'],row['title'],row.get('error','')),flush=True)
    report['counts']=dict(Counter(x['status'] for x in report['items']));report['status']='REVIEW_REQUIRED' if any(x['status'] in ('FAIL','WAIT_TTS','TTS_REVIEW_REQUIRED','AMBIGUOUS_TTS') for x in report['items']) else 'PASS'
    save_report(report_path,report);return report

# Audits are offline: no CapCut registry or running-process dependency.
def synced_duration(base,plan,d):
    f=I.read(base/'sync_timeline.json')['durationFrames']
    if type(f) is not int or not 0<f<=2700 or f!=plan['durationFrames'] or abs(d['duration']/1000000-f/30)>0.000002:
        raise ValueError('Synchronized timeline duration evidence disagrees')
    return f/30

def mp4_files(folder):
    result=[]
    for current,dirs,files in os.walk(folder,followlinks=False):
        p=Path(current)
        dirs[:]=sorted(n for n in dirs if not (p/n).is_symlink() and n not in ('Draft','UVT_SYNCED','.git','node_modules','__pycache__'))
        if (p/'manifest.json').is_file() and (p/'Draft').is_dir():dirs[:]=[];continue
        if len(p.relative_to(folder).parts)>=8:dirs[:]=[]
        result.extend(p/n for n in sorted(files) if Path(n).suffix.lower()=='.mp4' and not (p/n).is_symlink())
        if len(result)>200:raise ValueError('More than 200 MP4 candidates; select a smaller folder')
    return sorted(result)

def read_mapping(path,folder):
    if not path:return {}
    value=I.read(path)
    if not isinstance(value,dict) or any(not isinstance(k,str) or not isinstance(v,str) for k,v in value.items()):raise ValueError('MP4 mapping must be a JSON object: requestId -> relative MP4 path')
    result={}
    for rid,raw in value.items():
        f=(folder/raw).resolve()
        if folder not in f.parents or not f.is_file() or f.suffix.lower()!='.mp4':raise ValueError('Invalid mapping for '+rid)
        if f in result.values():raise ValueError('MP4 cannot be mapped to multiple requests')
        result[rid]=f
    return result

# CapCut may truncate the exported project title in the filename. Require
# at least 16 UUID hex digits (8-4-4) and a unique prefix across ALL tasks.
UUID_TOKEN=re.compile(r'(?<![a-z0-9])daily-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}(?:-[0-9a-f]{1,4}(?:-[0-9a-f]{1,12})?)?)(?![a-z0-9])',re.I)
REVISION_SUFFIX=re.compile(r'-(?:v15r[0-9]+|v16r[0-9]+|r41)-[0-9a-f]{8}(?![a-z0-9])',re.I)

def filename_identity(f,records):
    stem=f.stem.casefold()
    tokens=UUID_TOKEN.findall(stem)
    if not tokens:
        # A malformed/too-short daily UUID is not a generic renamed export.
        return (set(),True) if re.search(r'(?<![a-z0-9])daily-[0-9a-f]',stem) else (set(),False)
    owners=[{rid for rid in records if rid.casefold().startswith('daily-'+token.casefold())} for token in tokens]
    if len(tokens)!=1:return set(),True
    return owners[0],True

def task_scopes(folder,records,rid):
    rows=records[rid]
    return {r[0].parent.parent if r[0].parent.name=='UVT_SYNCED' else r[0].parent for r in rows}-{folder}

def in_scope(f,scopes):
    return any(s in f.parents for s in scopes)

def pairing_allowed(folder,records,rid,f):
    rows=records[rid];synced=[r for r in rows if r[1]['synced']]
    if len(synced)!=1:return False
    title=synced[0][1]['title'].casefold()
    owners,tagged=filename_identity(f,records)
    if tagged and owners!={rid}:return False
    if REVISION_SUFFIX.search(f.stem) and f.stem.casefold()!=title:return False
    if not tagged:
        # A generic filename inside another task's dedicated folder is not
        # a safe manual candidate. Shared/root folders remain selectable.
        scoped={key for key in records if in_scope(f,task_scopes(folder,records,key))}
        if scoped and rid not in scoped:return False
    return True

def pair_mp4(folder,records,files,mapping,warnings=None):
    warnings={} if warnings is None else warnings
    result={};used=set()
    # Filename evidence has precedence over historical or supplied mappings.
    for rid,rows in records.items():
        synced=[r for r in rows if r[1]['synced']]
        if len(synced)!=1:continue
        title=synced[0][1]['title'].casefold()
        allowed=[f for f in files if pairing_allowed(folder,records,rid,f)]
        exact=[f for f in allowed if f.stem.casefold()==title]
        matches=exact or [f for f in allowed if filename_identity(f,records)==({rid},True)]
        scoped=[f for f in matches if in_scope(f,task_scopes(folder,records,rid))]
        if scoped:matches=scoped
        if len(matches)==1 and matches[0] not in used:
            f=matches[0];result[rid]=(f,'EXACT_SYNCED_PROJECT_FILENAME' if exact else 'UNIQUE_REQUEST_ID_PREFIX');used.add(f)
    for rid,f in mapping.items():
        if not pairing_allowed(folder,records,rid,f):
            warnings.setdefault(rid,[]).append('USER_MAPPING_INVALIDATED: filename Request ID, revision or task folder conflicts: '+str(f));continue
        if rid in result:
            if result[rid][0]!=f:warnings.setdefault(rid,[]).append('USER_MAPPING_INVALIDATED: unique filename evidence takes precedence: '+str(f))
            continue
        if f in used:
            warnings.setdefault(rid,[]).append('USER_MAPPING_INVALIDATED: MP4 already assigned: '+str(f));continue
        result[rid]=(f,'USER_MAPPING');used.add(f)
    for rid,rows in records.items():
        if rid in result or len([r for r in rows if r[1]['synced']])!=1:continue
        candidates=[f for f in files if f not in used and pairing_allowed(folder,records,rid,f)]
        candidates.sort(key=lambda f:(not in_scope(f,task_scopes(folder,records,rid)),str(f)))
        result[rid]=(None,[str(f) for f in candidates])
    return result

def run_quality(folder,root,mode,report_path,mapping_path=None,retry=False,audit_fn=A.audit,check_closed=I.closed,interactive=False):
    folder=folder.resolve();root=root.resolve();report_path=report_path.resolve()
    records={};errors=[]
    for base in discover_packages(folder,include_synced=True):
        try:
            info,plan,d=describe(base);records.setdefault(info['requestId'],[]).append((base,info,plan,d))
        except Exception as e:errors.append({'package':str(base),'status':'FAIL','error':str(e)})
    if len(records)>MAX_PACKAGES:raise ValueError('Select at most 20 distinct tasks')
    mapping=read_mapping(mapping_path,folder)
    if set(mapping)-set(records):raise ValueError('Mapping contains unknown request ID(s): '+', '.join(sorted(set(mapping)-set(records))))
    files=mp4_files(folder)
    if any(f not in files for f in mapping.values()):raise ValueError('Mapping must point to an exported MP4 outside internal work packages')
    pair_warnings={};pairs=pair_mp4(folder,records,files,mapping,pair_warnings)
    audit_path=report_path if mode=='audit' else folder/'UVT_batch_audit_report.json'
    cached={};historical={}
    if audit_path.is_file():
        try:
            old=I.read(audit_path)
            if old.get('mode')=='audit' and old.get('packageRoot')==str(folder):
                historical={r['requestId']:r for r in old['items'] if 'requestId' in r}
                if old.get('version')==VERSION:cached=historical
        except Exception:pass
    report={'version':VERSION,'mode':mode,'packageRoot':str(folder),'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'items':errors,'notVerified':['TTS alignment','BGM-to-voice balance','countdown semantics','text legibility','CapCut playback','actual published content identity']}
    for rid,rows in records.items():
        row={'requestId':rid,'status':'FAIL','originalPackages':[str(r[0]) for r in rows if not r[1]['synced']], 'syncedPackages':[str(r[0]) for r in rows if r[1]['synced']]};report['items'].append(row)
        try:
            originals=[r for r in rows if not r[1]['synced']];synced=[r for r in rows if r[1]['synced']]
            if len(originals)>1 or len(synced)>1:raise ValueError('Multiple packages for same task/stage; isolate chosen revision before auditing')
            if mode=='status':
                row['installed']={}
                for base,info,_,_ in rows:
                    try:row['installed']['synced' if info['synced'] else 'original']=existing(base,root,info) if root.is_dir() else None
                    except Exception as e:row['installationWarning']=str(e)
                row['ttsEvidence']='SYNC_PACKAGE_PRESENT' if synced else 'NOT_RECHECKED'
            if not synced:row['status']='WAIT_SYNC';continue
            base,info,plan,d=synced[0];row['title']=info['title'];expected=synced_duration(base,plan,d);row['expectedSeconds']=expected
            f,match=pairs.get(rid,(None,[]))
            prior=cached.get(rid,{})
            previous=historical.get(rid,{})
            warnings=list(pair_warnings.get(rid,[]))
            if previous.get('pairing')=='USER_MAPPING' and previous.get('mp4'):
                candidate=Path(previous['mp4']).resolve()
                if candidate not in files or not pairing_allowed(folder,records,rid,candidate) or (f is not None and candidate!=f):
                    warnings.append('PREVIOUS_USER_MAPPING_INVALIDATED: '+str(candidate))
                elif f is None and rid not in mapping and previous.get('evidence',{}).get('draftId')==info['draftId']:
                    # Only restore verified same-version or legacy mapping if
                    # no other request claimed it; duplicate historical claims block reuse.
                    claims=sum(Path(v.get('mp4','')).resolve()==candidate for v in historical.values() if v.get('mp4'))
                    if claims==1 and candidate in files and not any(candidate==x[0] for key,x in pairs.items() if key!=rid) and previous['evidence'].get('mp4SHA256')==I.digest(candidate):f,match=candidate,'USER_MAPPING'
            if warnings:row['pairingWarnings']=warnings
            if f is None and interactive and mode=='audit':
                available=[x for x in files if pairing_allowed(folder,records,rid,x) and not any(x==y[0] for key,y in pairs.items() if key!=rid)]
                available.sort(key=lambda x:(not in_scope(x,task_scopes(folder,records,rid)),str(x)))
                if available:
                    print('Select actual exported MP4 for '+info['title']+' (verify correct synced revision; expected %.3f s):'%expected)
                    for i,x in enumerate(available,1):
                        try:seconds=A.duration_seconds(x) # metadata only; not an identity test
                        except Exception:seconds=None
                        print(f'  [{i}] {x.relative_to(folder)}'+(f' ({seconds:.3f} s)' if isinstance(seconds,(float,int)) else ''))
                    choice=input('Number (Enter to skip): ').strip()
                    if choice.isdigit() and 1<=int(choice)<=len(available):f,match=available[int(choice)-1],'USER_MAPPING'
            if f is None:
                row.update(status='PAIRING_REQUIRED' if match or files else 'WAIT_MP4',candidates=match);continue
            pairs[rid]=(f,match)
            row.update(mp4=str(f),pairing=match)
            evidence={'mp4SHA256':I.digest(f),'manifestSHA256':I.digest(base/'manifest.json'),'timelineSHA256':I.digest(base/'sync_timeline.json'),'draftId':info['draftId']}
            # Bind source only when the sync receipt actually identifies the source.
            receipt=base/'batch_sync_receipt.json'
            if receipt.is_file():
                source=I.read(receipt).get('input',{}).get('manifest.json')
                if isinstance(source,str) and re.fullmatch(r'[a-f0-9]{64}',source):
                    if originals and (originals[0][0]/'manifest.json').is_file() and I.digest(originals[0][0]/'manifest.json')!=source:raise ValueError('Original package differs from synchronization receipt')
                    evidence['originalManifestSHA256']=source
            row['evidence']=evidence
            valid=prior.get('evidence')==evidence and prior.get('mp4')==str(f) and prior.get('status')=='TECHNICAL_PASS' and prior.get('audit',{}).get('profile')=='formal'
            if (retry or mode=='status') and valid:row.update(status='TECHNICAL_PASS',audit=prior['audit'],reused=True)
            elif mode=='status':row['status']='AUDIT_REQUIRED'
            else:
                r=audit_fn(f,expected,'formal')
                if I.digest(f)!=evidence['mp4SHA256'] or I.digest(base/'manifest.json')!=evidence['manifestSHA256'] or I.digest(base/'sync_timeline.json')!=evidence['timelineSHA256']:raise ValueError('Input changed during audit')
                I.verify(base);row.update(status=r['status'],audit=r)
        except Exception as e:row.update(status='FAIL',error=str(e))
    for row in report['items']:print('[%s] %s %s'%(row['status'],row.get('requestId',row.get('package','')),row.get('error','')),flush=True)
    report['counts']=dict(Counter(r['status'] for r in report['items']));report['status']='PASS' if report['items'] and all(r['status']=='TECHNICAL_PASS' for r in report['items']) else 'REVIEW_REQUIRED'
    save_report(report_path,report);return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--packages',type=Path);p.add_argument('--project-root',type=Path,default=default_root());p.add_argument('--mode',choices=['install','scan','sync','install-synced','audit','status']);p.add_argument('--report',type=Path);p.add_argument('--output-root',type=Path);p.add_argument('--mapping',type=Path);p.add_argument('--retry-failed',action='store_true');a=p.parse_args()
    try:
        folder=a.packages or Path(input('Extracted work package folder (drag folder here): ').strip().strip('"'))
        if not a.packages and str(folder)=='.':raise ValueError('Select a folder explicitly')
        mode=a.mode
        if mode is None:
            print('1 Install packages | 2 Check TTS readiness | 3 Sync ready packages | 4 Install synced packages | 5 Audit exported MP4 | 6 Production status')
            mode={'1':'install','2':'scan','3':'sync','4':'install-synced','5':'audit','6':'status'}.get(input('Select operation: ').strip())
            if not mode:raise ValueError('Invalid operation')
        report=a.report or ((folder.parent if mode not in ('audit','status') and (folder/'manifest.json').is_file() else folder)/('UVT_batch_'+mode+'_report.json'))
        result=run_quality(folder,a.project_root,mode,report,a.mapping,a.retry_failed,interactive=a.mode is None) if mode in ('audit','status') else run(folder,a.project_root,mode,report,a.output_root);print('Report:',report);print(json.dumps(result['counts'],ensure_ascii=False));return 0 if result['status']=='PASS' else 2
    except Exception as e:print('ERROR:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

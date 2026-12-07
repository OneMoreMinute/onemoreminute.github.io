"""Install a NEW CapCut draft; no edits to existing drafts. Python 3.8+."""
from pathlib import Path
import argparse, json, hashlib, os, shutil, subprocess, sys, tempfile, uuid, datetime, wave
BASE=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def put(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def benign_extra(name):
 return Path(name).name.casefold() in {'thumbs.db','desktop.ini','.ds_store'}
def verify(base):
 manifest=read(base/'manifest.json');draft=base/'Draft'
 if not isinstance(manifest,dict) or not manifest or not draft.is_dir():raise RuntimeError('Invalid or missing manifest/Draft folder. Extract the complete UVT work package into a new folder.')
 for name,h in manifest.items():
  if not isinstance(name,str) or not name or '\\' in name or ':' in name or any(x in ('','.','..') for x in name.split('/')) or not isinstance(h,str) or not __import__('re').fullmatch('[a-f0-9]{64}',h):raise RuntimeError('Invalid manifest entry: '+str(name))
 files=list(draft.rglob('*'))
 if draft.is_symlink() or any(p.is_symlink() for p in files):raise RuntimeError('Symlink in Draft is not supported')
 actual={p.relative_to(draft).as_posix() for p in files if p.is_file()}
 missing=set(manifest)-actual;extra=actual-set(manifest);ignored={x for x in extra if benign_extra(x)};unexpected=extra-ignored
 if missing or unexpected:raise RuntimeError('Draft file list mismatch | Missing: '+(', '.join(sorted(missing)) or '(none)')+' | Unexpected: '+(', '.join(sorted(unexpected)) or '(none)')+' | Extract the original ZIP into a NEW empty folder; do not use an installed CapCut project as Draft.')
 if ignored:print('Ignored OS metadata: '+', '.join(sorted(ignored)),file=sys.stderr)
 actual=set(manifest)
 d=read(base/'Draft/draft_content.json');m=read(base/'Draft/draft_meta_info.json');t=read(base/'Draft/Timelines/project.json');
 if d['id']!=t['main_timeline_id'] or read(base/'Draft/Timelines'/d['id']/'draft_content.json')!=d:raise RuntimeError('Timeline mismatch')
 if d['name']!=m['draft_name'] or d['duration']!=m['tm_duration']:raise RuntimeError('Draft metadata mismatch')
 if d['fps']!=30 or (d['canvas_config']['width'],d['canvas_config']['height'])!=(1080,1920):raise RuntimeError('Invalid canvas')
 ids=[x['id'] for arr in d['materials'].values() if isinstance(arr,list) for x in arr];refs=set(ids);end=0
 if len(ids)!=len(refs):raise RuntimeError('Duplicate material IDs')
 if len({s['id'] for s in d['tracks'][0]['segments']})!=len(d['tracks'][0]['segments']):raise RuntimeError('Duplicate segment IDs')
 for seg in d['tracks'][0]['segments']:
  tr=seg['target_timerange']
  if tr['start']!=end or tr['duration']<=0 or seg['material_id'] not in refs or not set(seg['extra_material_refs'])<=refs:raise RuntimeError('Invalid timeline references')
  end+=tr['duration']
 if end!=d['duration']:raise RuntimeError('Duration mismatch')
 all_segments=[s for t in d['tracks'] for s in t['segments']]
 if len({s['id'] for s in all_segments})!=len(all_segments):raise RuntimeError('Duplicate segment IDs across tracks')
 text_ids={m['id'] for m in d['materials']['texts']};seen=set();audio_ids={m['id']:m for m in d['materials']['audios']};audio_seen=set()
 for t in d['tracks'][1:]:
  if t['type']=='audio':
   end=0
   for seg in t['segments']:
    tr=seg['target_timerange'];sr=seg['source_timerange'];mid=seg['material_id'];a=audio_ids.get(mid)
    if not a or mid in audio_seen or tr['start']<end or tr['duration']<=0 or tr['start']+tr['duration']>d['duration'] or sr['start']!=0 or sr['duration']!=tr['duration'] or sr['duration']>a['duration'] or not set(seg['extra_material_refs'])<=refs:raise RuntimeError('Invalid audio timeline')
    audio_seen.add(mid);end=tr['start']+tr['duration']
   continue
  if t['type']!='text':raise RuntimeError('Unexpected overlay track')
  end=0
  for s in t['segments']:
   tr=s['target_timerange'];mid=s['material_id']
   if tr['start']<end or tr['duration']<=0 or tr['start']+tr['duration']>d['duration'] or mid not in text_ids or mid in seen or not set(s['extra_material_refs'])<=refs:raise RuntimeError('Invalid text timeline')
   seen.add(mid);end=tr['start']+tr['duration']
 if audio_seen!=set(audio_ids):raise RuntimeError('Unreferenced audio material')
 if seen!=text_ids:raise RuntimeError('Unreferenced text material')
 for m in d['materials']['texts']:
  c=json.loads(m['content'])
  if not isinstance(c.get('text'),str) or not c['text'] or not c.get('styles'):raise RuntimeError('Invalid text content')
 for v in d['materials']['videos']+d['materials']['audios']:
  if not v['path'].startswith('__PROJECT_ROOT__/Resources/') or v['path'][len('__PROJECT_ROOT__/'):] not in actual:raise RuntimeError('Missing media')
 for a in d['materials']['audios']:
  path=base/'Draft'/a['path'][len('__PROJECT_ROOT__/'):]
  with wave.open(str(path),'rb') as w:
   if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,48000) or abs(w.getnframes()*1000000/48000-a['duration'])>1:raise RuntimeError('Audio WAV duration or format mismatch')
 for name,h in manifest.items():
  if digest(base/'Draft'/name)!=h:raise RuntimeError('SHA256 mismatch: '+name)
def closed():
 if os.name!='nt':raise RuntimeError('This installer is for Windows. Use --check-package on other OS.')
 out=subprocess.check_output(['tasklist','/FO','CSV','/NH'],stderr=subprocess.STDOUT).decode('mbcs',errors='replace')
 if any(x.strip().lower().startswith('"capcut') for x in out.splitlines()):raise RuntimeError('Close CapCut completely before installing.')
def patch(obj,root,dest,font):
 if isinstance(obj,list):return [patch(v,root,dest,font) for v in obj]
 if isinstance(obj,dict):return {k:patch(v,root,dest,font) for k,v in obj.items()}
 if isinstance(obj,str):
  if obj=='__CAPCUT_FONT__':return font.as_posix() if font else ''
  v=obj.replace('__PROJECT_ROOT__',dest.as_posix()).replace('__DRAFT_ROOT__',root.as_posix())
  if v.lower().endswith('/resources/font/systemfont/en.ttf') and not Path(v).is_file() and font:v=font.as_posix()
  return v
 return obj
def registration_entry(meta,root,dest):
 # Build registration exclusively from this package's metadata. Never clone a local project.
 # Scalar metadata is portable; per-draft material lists belong in draft_meta_info.json only.
 own=patch(meta,root,dest,None)
 entry={k:v for k,v in own.items() if isinstance(v,(str,bool,int,float))}
 entry.update(draft_fold_path=dest.as_posix(),draft_root_path=root.as_posix(),
              draft_json_file=(dest/'draft_content.json').as_posix(),
              draft_cover=(dest/'draft_cover.jpg').as_posix())
 if not {'draft_id','draft_name','tm_duration','tm_draft_create','tm_draft_modified'}.issubset(entry):
  raise RuntimeError('Package registration metadata incomplete; no changes made.')
 uuid.UUID(entry['draft_id'])
 return entry

def install(base,root,dry=False,check_closed=closed):
 verify(base);check_closed();root=root.resolve();meta=read(base/'Draft/draft_meta_info.json');TITLE=meta['draft_name'];
 if not __import__('re').fullmatch(r'OMM Daily [a-z0-9][a-z0-9_-]{0,79}',TITLE):raise RuntimeError('Invalid new project title')
 dest=root/TITLE;idx=root/'root_meta_info.json'
 if not idx.is_file():raise RuntimeError('root_meta_info.json not found. Specify actual CapCut draft root using --root.')
 if dest.exists():raise RuntimeError('Target already exists. No files overwritten: '+str(dest))
 before=idx.read_bytes();reg=json.loads(before.decode('utf-8-sig'));entries=reg.get('all_draft_store')
 if not isinstance(entries,list):raise RuntimeError('Unrecognized root index schema; no changes made.')
 if any(not isinstance(e,dict) for e in entries):raise RuntimeError('Unrecognized registry entries')
 def norm(x):return os.path.normcase(str(Path(x).resolve()))
 entry=registration_entry(meta,root,dest)
 def conflicts(e):return str(e.get('draft_id','')).lower()==entry['draft_id'].lower() or str(e.get('draft_name','')).casefold()==TITLE.casefold() or (isinstance(e.get('draft_fold_path'),str) and e['draft_fold_path'] and norm(e['draft_fold_path'])==norm(dest))
 stale=[]
 for e in entries:
  if not conflicts(e):continue
  # Only replace a stale registry record pointing to this exact absent destination.
  path=e.get('draft_fold_path')
  if isinstance(path,str) and path and norm(path)==norm(dest) and not Path(path).exists():stale.append(e)
  else:raise RuntimeError('Project already registered or ambiguous registry conflict; no changes made.')
 if stale:entries[:]=[e for e in entries if not any(e is x for x in stale)]
 if dry:return {'status':'DRY_RUN_PASS','target':str(dest),'existing_projects':len(entries),'stale_target_records':len(stale),'source_assets_verified':True,'registration':'PACKAGE_METADATA_ONLY','entry_keys':sorted(entry)}
 entries.insert(0,entry)
 appdir=Path(os.environ.get('LOCALAPPDATA',''))/'CapCut/Apps';fonts=list(appdir.glob('*/Resources/Font/SystemFont/en.ttf')) if appdir.is_dir() else [];font=max(fonts,key=lambda p:p.stat().st_mtime) if fonts else None
 stage=root/('.omm_stage_'+uuid.uuid4().hex);tmp=root/('.omm_index_'+uuid.uuid4().hex+'.tmp');backup=root/('root_meta_info.OMM_before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]+'.bak');registered=False;moved=False
 try:
  shutil.copytree(base/'Draft',stage,ignore=lambda folder,names:[n for n in names if (Path(folder)/n).is_file() and benign_extra(n) and (Path(folder)/n).relative_to(base/'Draft').as_posix() not in read(base/'manifest.json')])
  for p in stage.rglob('*.json'):
   put(p,patch(read(p),root,dest,font))
  d=read(stage/'draft_content.json');timeline=stage/'Timelines'/d['id']/'draft_content.json'
  if read(timeline)!=d:raise RuntimeError('Timeline mismatch')
  for k in ('videos','audios'):
   for m in d['materials'][k]:
    if m.get('path'):
     q=Path(m['path']);rel=q.relative_to(dest)
     if not (stage/rel).is_file():raise RuntimeError('Missing project asset '+str(q))
  put(tmp,reg);check_closed()
  if idx.read_bytes()!=before or dest.exists():raise RuntimeError('Root index changed; aborting without overwrite.')
  with backup.open('xb') as f:f.write(before)
  stage.rename(dest);moved=True
  if idx.read_bytes()!=before:raise RuntimeError('Root index changed during install; aborting.')
  os.replace(tmp,idx);registered=True
  result={'status':'INSTALLED_UNVERIFIED_IN_CAPCUT','registration':'PACKAGE_METADATA_ONLY','target':str(dest),'backup':str(backup),'new_draft_id':meta['draft_id'],'existing_projects':len(entries)-1,'new_total_projects':len(entries),'stale_target_records_removed':len(stale),'font_fallback':str(font) if font else None}
  put(dest/'OMM_install_result.json',result)
  return result
 except Exception:
  if moved and not registered:shutil.rmtree(dest,ignore_errors=True)
  raise
 finally:
  if stage.exists():shutil.rmtree(stage,ignore_errors=True)
  if tmp.exists():tmp.unlink()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(os.environ.get('LOCALAPPDATA',''))/'CapCut/User Data/Projects/com.lveditor.draft');p.add_argument('--dry-run',action='store_true');p.add_argument('--check-package',action='store_true');a=p.parse_args()
 try:
  if a.check_package:verify(BASE);r={'status':'PACKAGE_SHA256_PASS'}
  else:r=install(BASE,a.root,a.dry_run)
  print(json.dumps(r,ensure_ascii=False,indent=2));return 0
 except Exception as e:print('ERROR:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

"""R4.4: read-only CapCut TTS discovery and extraction, new seven-scene package.
Scene duration measured from decoded TTS samples; reveal positions remain proportional estimates.
"""
import argparse, array, copy, json, math, os, re, shutil, subprocess, sys, tempfile, time, uuid, wave
from pathlib import Path
from install import BASE, verify, read, put, digest, benign_extra
from runtime_env import resolve_tool
from tts_paths import resolve_audio
RATE=48000; FPS=30; SPF=1600
KINDS=['hook','demonstrate','explain','apply','quiz','answer','outro']
def uid(): return str(uuid.uuid4()).upper()
def us(f): return round(f*1000000/30)
def require(ok,msg):
 if not ok: raise ValueError(msg)
def tr(a,b): return {'start':us(a),'duration':us(b)-us(a)}
def pcm(path,ff,start=0,duration=None):
 require(path.is_file() and not str(path).startswith(('\\\\','//')), 'Local audio file missing: '+str(path))
 args=[ff,'-nostdin','-v','error','-i',str(path),'-map','0:a:0','-vn','-ss',str(start/1e6),'-t',str(duration/1e6 if duration is not None else 31),'-ac','1','-ar','48000','-f','s16le','-']
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=90)
 a=array.array('h');a.frombytes(p.stdout)
 if sys.byteorder!='little':a.byteswap()
 require(4800<=len(a)<=RATE*30 and max(map(abs,a),default=0)>100,'Invalid/silent TTS audio: '+path.name)
 if duration is not None:require(abs(len(a)-round(duration*RATE/1e6))<=960,'TTS source duration mismatch: '+path.name)
 return a

VERSION='UVT V1.6 R4.1'
TOL_US=20000

def basename(raw): return str(raw).replace('\\','/').rsplit('/',1)[-1]
def task_name(name,plan):
 # Exact full request ID; only known UVT naming conventions, not substring matches.
 rid=plan['requestId'];return bool(re.fullmatch(r'OMM Daily '+re.escape(rid)+r'-(?:v15r[0-9]+|v16r[0-9]+|r41)-[0-9a-fA-F]{8}',str(name)))

def draft_file(source):
 src=source/'draft_content.json' if source.is_dir() else source
 require(src.name=='draft_content.json' and src.is_file(),'Saved draft_content.json not found: '+str(src)+' (not MP4).')
 return src

def narration_track(d,expected):
 texts={m['id']:json.loads(m['content'])['text'] for m in d['materials']['texts']}
 matches=[]
 for trk in d['tracks']:
  if trk['type']!='text':continue
  segs=sorted(trk['segments'],key=lambda x:x['target_timerange']['start'])
  if [texts.get(x['material_id']) for x in segs]==expected:matches.append(segs)
 require(len(matches)==1,'Expected one uniquely matching six-segment narration text track; text changed or ambiguous.')
 return matches[0]

def identify(d,original,plan):
 text=original['tracks'][-1]['segments'];orig_text={m['id']:json.loads(m['content'])['text'] for m in original['materials']['texts']}
 require(len(text)==6,'Expected six original narration segments')
 same=d['id']==original['id']
 if not same:
  require(d.get('name')!=original.get('name') and task_name(d.get('name'),plan),'Project ID differs; exact UVT request ID/version name required for cross-version recovery.')
 live=narration_track(d,[orig_text[t['material_id']] for t in text])
 if same:require([t['material_id'] for t in live]==[t['material_id'] for t in text],'Original narration text IDs changed; use six individual TTS files instead.')
 return live, 'EXACT_PROJECT_ID' if same else 'EXACT_REQUEST_AND_NARRATION'

def decode_clip(path,ff,sr,target,speed,report,probe=None):
 require(path.is_file() and not str(path).startswith(('\\\\','//')),'Local audio file missing: '+str(path))
 require(isinstance(speed,(int,float)) and math.isfinite(speed) and .25<=speed<=4,'Unsupported TTS speed')
 for name,r in [('source',sr),('target',target)]:
  require(isinstance(r,dict) and all(type(r.get(k)) is int for k in ('start','duration')) and r['start']>=0 and r['duration']>0,'Invalid '+name+' timerange')
 report.update(sourceUs=sr,originalTargetUs=target,speed=speed,warnings=[])
 ffprobe=probe or resolve_tool('ffprobe')
 q=subprocess.run([ffprobe,'-v','error','-select_streams','a:0','-show_entries','stream=duration:format=duration','-of','json',str(path)],capture_output=True,check=True,timeout=30)
 md=json.loads(q.stdout);streams=md.get('streams',[]);require(streams,'No audio stream: '+path.name)
 def duration(v):
  try:
   x=float(v);return round(x*1e6) if math.isfinite(x) and x>=0 else None
  except (TypeError,ValueError):return None
 report['probeDurationUs']=duration(streams[0].get('duration')) or duration(md.get('format',{}).get('duration'))
 args=[ff,'-nostdin','-v','error','-i',str(path),'-map','0:a:0','-vn','-t','121','-ac','1','-ar',str(RATE),'-f','s16le','-']
 r=subprocess.run(args,capture_output=True,check=True,timeout=90);a=array.array('h');a.frombytes(r.stdout)
 if sys.byteorder!='little':a.byteswap()
 require(0<len(a)<=RATE*120,'Empty or oversized source audio: '+path.name)
 actual=round(len(a)*1e6/RATE);report['decodedDurationUs']=actual
 start=round(sr['start']*RATE/1e6);requested=round(sr['duration']*RATE/1e6)
 require(start<len(a),'TTS source starts beyond EOF: '+path.name)
 # A declared endpoint past EOF is stale metadata; use available real samples, never invent speech.
 end=min(len(a),start+requested);clip=a[start:end]
 if start+requested>len(a):report['warnings'].append('SOURCE_END_CLAMPED_TO_REAL_EOF')
 elif start or end<len(a):report['warnings'].append('SOURCE_TRIM_PRESERVED')
 actual_clip=round(len(clip)*1e6/RATE);report['effectiveSourceUs']={'start':round(start*1e6/RATE),'duration':actual_clip};report['sourceDeltaUs']=actual_clip-sr['duration']
 expected=round(sr['duration']/speed);report['declaredTargetDeltaUs']=target['duration']-expected
 # Target may reflect stale source duration or actual playable duration. Otherwise editing is ambiguous.
 require(min(abs(target['duration']-expected),abs(target['duration']-actual_clip/speed))<=TOL_US,'Inconsistent source/target/speed: '+path.name)
 if abs(report['sourceDeltaUs'])>TOL_US:report['warnings'].append('DECLARED_DURATION_DIFFERS_FROM_DECODED_AUDIO')
 if speed!=1:
  factors=[];v=speed
  while v>2:factors.append(2);v/=2
  while v<.5:factors.append(.5);v/=.5
  factors.append(v);flt=','.join('atempo='+str(x) for x in factors)
  data=array.array('h',clip)
  if sys.byteorder!='little':data.byteswap()
  r=subprocess.run([ff,'-nostdin','-v','error','-f','s16le','-ar',str(RATE),'-ac','1','-i','-','-af',flt,'-f','s16le','-'],input=data.tobytes(),capture_output=True,check=True,timeout=90)
  clip=array.array('h');clip.frombytes(r.stdout)
  if sys.byteorder!='little':clip.byteswap()
  report['warnings'].append('EXPLICIT_CONSTANT_SPEED_RENDERED')
 require(4800<=len(clip)<=RATE*30 and max(map(abs,clip),default=0)>100,'Invalid/silent TTS audio: '+path.name)
 report['outputDurationUs']=round(len(clip)*1e6/RATE);report['outputTargetDeltaUs']=report['outputDurationUs']-target['duration'];return clip

def load_draft(base,original,plan,source,ff,report=None,probe=None):
 report={} if report is None else report;report.update(path=str(source),status='FAIL',scenes=[])
 src=draft_file(source);d=read(src);text,identity=identify(d,original,plan);report.update(path=str(src),identity=identity,projectId=d['id'])
 old_audio={m['id'] for m in original['materials']['audios']};old_names={basename(m['path']) for m in original['materials']['audios']}
 live={m['id']:m for m in d['materials']['audios']};candidates=[];unknown=[]
 links={k for t in text for k in (t['id'],t['material_id'])}
 for track in d['tracks']:
  if track['type']!='audio':continue
  for seg in track['segments']:
   m=live.get(seg['material_id']);require(m is not None,'Unknown audio material')
   raw=m.get('path','');name=basename(raw)
   if m['id'] in old_audio or name in old_names:continue
   # Cross-version recovery must not count arbitrary audio as TTS.
   if m.get('text_id') in links or '/textreading/' in ('/'+raw.replace('\\','/').lower()):candidates.append((seg,m))
   else:unknown.append(name)
 report.update(candidateCount=len(candidates),unrecognizedAudio=unknown)
 result=[];used=set();errors=[]
 for s,t in zip(plan['scenes'][:6],text):
  info={'sceneId':s['id'],'mode':'CAPCUT_DRAFT','status':'FAIL'};report['scenes'].append(info)
  try:
   linked=[(i,x) for i,x in enumerate(candidates) if x[1].get('text_id') in (t['material_id'],t['id'])]
   matches=linked or [(i,x) for i,x in enumerate(candidates) if abs(x[0]['target_timerange']['start']-t['target_timerange']['start'])<=500000 and not x[1].get('text_id')]
   require(len(matches)==1 and matches[0][0] not in used,'Ambiguous/missing TTS for scene '+str(s['id'])+'; use six-file mode.')
   i,(seg,m)=matches[0];used.add(i);sr=seg.get('source_timerange');target=seg.get('target_timerange');raw=m.get('path','');info.update(match='text_id' if linked else 'scene_start',rawPath=raw,sourceUs=sr,originalTargetUs=target)
   require(not seg.get('reverse',False) and not seg.get('common_keyframes'),'Unsupported reverse/keyframed TTS clip')
   p=resolve_audio(raw,src.parent);info.update(source=p.name,resolvedPath=str(p),sha256=digest(p));clip=decode_clip(p,ff,sr,target,seg.get('speed',1),info,probe);info['status']='PASS_WITH_WARNING' if info['warnings'] else 'PASS';result.append((clip,info))
  except Exception as e:info['error']=str(e);errors.append('Scene '+str(s['id'])+': '+str(e))
 if len(candidates)!=6 or len(used)!=6:errors.append('Expected exactly six uniquely matched TTS clips; found '+str(len(candidates)))
 if unknown:errors.append('Unrecognized additional audio: '+', '.join(unknown))
 report['errors']=errors;require(not errors,'TTS preflight failed | '+' | '.join(errors));report['status']='PASS_WITH_WARNING' if any(x['status']=='PASS_WITH_WARNING' for x in report['scenes']) else 'PASS';return result

def discover(root,original,plan):
 if not root.is_dir():return []
 paths=[]
 for p in sorted(root.iterdir()):
  if not p.is_dir() or p.is_symlink():continue
  src=p/'draft_content.json'
  if not src.is_file():continue
  try:
   d=read(src)
   if d.get('id')==original['id'] or task_name(d.get('name'),plan):paths.append(src)
  except (OSError,ValueError,KeyError,TypeError):continue
 return paths

def timing(plan,visual,voices,estimated):
 require([s['kind'] for s in plan['scenes']]==KINDS and len(voices)==6,'R4 stable seven-scene plan required')
 rows=[]; phases=[];cursor=0;oldcursor=0
 floors=[99,96,90,90,150,120]; tails=[12,30,12,12,90,18];lead=5
 for i,s in enumerate(plan['scenes']):
  old=[v for v in visual if v['id']==s['id']];n=s['endFrame']-s['startFrame'];require(old and old[0]['startFrame']==oldcursor==s['startFrame'] and old[-1]['endFrame']==s['endFrame'],'Visual scene mismatch')
  require(all(x['endFrame']>x['startFrame'] and (j==0 or x['startFrame']==old[j-1]['endFrame']) for j,x in enumerate(old)),'Visual timeline gap')
  oldcursor=s['endFrame'];
  if i==6: total=90;bounds=[0,90];require(len(old)==1 and n==90,'Outro must be fixed 3 seconds')
  else:
   voiceframes=math.ceil(len(voices[i][0])/SPF);reading=math.ceil(estimated[i].get('readingFloorSeconds',0)*30)+(90 if i==4 else 0)
   total=max(floors[i],lead+voiceframes+tails[i],reading,len(old)+tails[i]);
   if i==0 and old[0]['filename']=='focus_hold.jpg':
    require(len(old)==47 and old[0]['endFrame']-old[0]['startFrame']==30 and all(v['endFrame']-v['startFrame']==1 for v in old[1:46]),'Unexpected focus phases');bounds=[0,30]+list(range(31,76))+[total]
   else:
    fixedend=3 if i==4 else 0;fixedstart=3 if i==5 and len(old)>=4 and all(x['endFrame']-x['startFrame']==3 for x in old[:3]) else 0
    if fixedend:require(len(old)>=4 and all(x['endFrame']-x['startFrame']==30 for x in old[-3:]),'Quiz countdown not 3x30 frames')
    m=len(old);a=fixedstart;b=m-fixedend;os=old[a]['startFrame']-s['startFrame'];oe=old[b-1]['endFrame']-s['startFrame'];ns=9 if fixedstart else 0;ne=total-90 if fixedend else total
    bounds=[0]+([3,6,9] if fixedstart else [])
    # Reveal timing scaled against measured speech duration (not word alignment).
    oldspeech=max(1,n-(90 if i==4 else 30 if i==1 else 12)); newspeech=lead+voiceframes
    for j in range(a+1,b):
     rel=old[j]['startFrame']-s['startFrame'];f=round(rel*newspeech/oldspeech);bounds.append(max(bounds[-1]+1,min(f,ne-(b-j))))
    bounds.append(ne)
    if fixedend:bounds.extend([ne+30,ne+60,ne+90])
   require(len(bounds)==len(old)+1 and all(x<y for x,y in zip(bounds,bounds[1:])),'Not enough frames for reveal phases')
  row=copy.deepcopy(s);row.update(oldStartFrame=s['startFrame'],oldEndFrame=s['endFrame'],startFrame=cursor,endFrame=cursor+total)
  if i<6:row.update(voiceStartFrame=cursor+lead,voiceEndFrame=cursor+lead+voiceframes,voiceSamples=len(voices[i][0]),source=voices[i][1]);require(row['voiceEndFrame']<=row['endFrame']-tails[i],'TTS exceeds reserved hold')
  rows.append(row)
  for v,a,b in zip(old,bounds,bounds[1:]):phases.append(dict(v,startFrame=cursor+a,endFrame=cursor+b))
  cursor+=total
 require(oldcursor==plan['durationFrames'] and len(phases)==len(visual) and cursor<=2700,'Timeline length invalid or exceeds 90s')
 return rows,phases

def wav(path,a):
 a=array.array('h',a)
 if sys.byteorder!='little':a.byteswap()
 with wave.open(str(path),'wb') as w:w.setparams((1,2,RATE,0,'NONE','not compressed'));w.writeframes(a.tobytes())
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def music(rows):
 # Same R4 original 100 BPM chord bed, now ducking according to measured clip windows.
 chords=[[48,55,59,64],[45,52,55,60],[41,48,52,57],[43,50,55,59]];beat=.6;tau=2*math.pi;freq=lambda m:440*2**((m-69)/12)
 loop=array.array('f')
 for i in range(round(16*beat*RATE)):
  t=i/RATE;bar=min(3,int(t/(4*beat)));local=t-bar*4*beat;ch=chords[bar];e=smooth(local/.25)*smooth((4*beat-local)/.35);x=0
  for m in ch:
   a=tau*freq(m)*local;x+=(math.sin(a)+.09*math.sin(2*a))*.065*e
  step=int(t/beat*2);pt=t-step*beat/2;pm=ch[[2,3,1,3,2,1,3,2][step%8]]+12;a=tau*freq(pm)*pt;x+=(math.sin(a)+.16*math.sin(a*2))*.12*smooth(pt/.012)*math.exp(-pt*13)*smooth((beat/2-pt)/.04);loop.append(x)
 n=rows[-1]['endFrame'];env=[];prev=0
 for s in rows:
  for f in range(s['startFrame'],s['endFrame']):
   g=.48 if s['kind']=='outro' else .39 if s['kind']=='quiz' and f>=s['endFrame']-90 else .12 if s.get('voiceStartFrame',n)<=f<s.get('voiceEndFrame',0) else .24
   prev+=(g-prev)*.15;env.append(prev*smooth(f/12)*smooth((n-1-f)/36))
 env.append(0);return array.array('h',(round(32767*loop[i%len(loop)]*(env[i//SPF]+(env[i//SPF+1]-env[i//SPF])*(i%SPF)/SPF)) for i in range(n*SPF)))

def build(base,out,voices):
 verify(base);require(not read(base/'export_mode.json').get('editable') and not (base/'sync_timeline.json').exists(),'Original stable unsynced package required');require(not out.exists() and base.resolve() not in out.resolve().parents,'New output folder outside original required')
 d0=read(base/'Draft/draft_content.json');plan=read(base/'timeline_plan.json');visual=read(base/'visual_timeline.json')['scenes'];est=read(base/'estimated_timeline.json')['scenes'];rows,phases=timing(plan,visual,voices,est)
 require(len(d0['tracks'][0]['segments'])==len(visual) and d0['tracks'][-1]['type']=='text' and len(d0['tracks'][-1]['segments'])==6,'Original visual/text tracks inconsistent')
 mats={m['id']:m for m in d0['materials']['videos']};
 for v,seg in zip(visual,d0['tracks'][0]['segments']):require(seg['target_timerange']==tr(v['startFrame'],v['endFrame']) and Path(mats[seg['material_id']]['path']).name==v['filename'] and not seg.get('common_keyframes'),'Original visual segment mismatch')
 for s,seg in zip(plan['scenes'][:6],d0['tracks'][-1]['segments']):require(seg['target_timerange']==tr(s['startFrame'],s['endFrame']),'Original narration range mismatch')
 seed=read(base/'audio-seed.json');out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='uvt_r41_',dir=out.parent) as tmp:
  stage=Path(tmp)/'package';manifest=read(base/'manifest.json')
  def ignore(folder,names):
   rel=Path(folder).relative_to(base)
   if rel.parts and rel.parts[0]=='Draft':return [n for n in names if benign_extra(n) and (rel/n).relative_to('Draft').as_posix() not in manifest]
   return shutil.ignore_patterns('preview.mp4','__pycache__','*.log','sync_preflight.json')(folder,names)
  shutil.copytree(base,stage,ignore=ignore)
  # Carry current runtime tools into newly synchronized packages (Draft manifest stays unchanged).
  for name in ('install.py','INSTALL_CAPCUT.cmd','audit_output.py','AUDIT_OUTPUT.cmd','batch_capcut.py','BATCH_CAPCUT.cmd','sync_r41.py','SYNC_R41.cmd','runtime_env.py','tts_paths.py','SETUP_ENV.cmd','README.txt'):
   tool=Path(__file__).resolve().parent/name
   if tool.is_file():shutil.copy2(tool,stage/name)
  dd=stage/'Draft';d=read(dd/'draft_content.json');m=read(dd/'draft_meta_info.json');p=read(dd/'Timelines/project.json');l=read(dd/'timeline_layout.json');old=d['id'];tid=uid();now=time.time_ns()//1000;res=dd/'Resources';duration=us(rows[-1]['endFrame'])
  for v,seg in zip(phases,d['tracks'][0]['segments']):seg['target_timerange']=tr(v['startFrame'],v['endFrame']);seg['source_timerange']={'start':0,'duration':seg['target_timerange']['duration']}
  for s,seg in zip(rows[:6],d['tracks'][-1]['segments']):seg['target_timerange']=tr(s['startFrame'],s['endFrame'])
  audio={m['id']:m for m in d['materials']['audios']};quiz,answer=rows[4:6]
  for track in d['tracks'][1:-1]:
   require(track['type']=='audio','Unexpected original track')
   for seg in track['segments']:
    mat=audio[seg['material_id']];name=Path(mat['path']).name
    if name=='omm_original_bgm.wav':
     wav(res/name,music(rows));start,end=0,rows[-1]['endFrame']
    elif name==f"cue_{quiz['id']}_0.wav" or name==f"cue_{quiz['id']}_1.wav" or name==f"cue_{quiz['id']}_2.wav":start=quiz['endFrame']-90+int(name[-5])*30;end=start+3
    elif name==f"cue_{answer['id']}_answer.wav":start=answer['startFrame'];end=start+9
    else:raise ValueError('Unexpected original audio '+name)
    seg['target_timerange']=tr(start,end);seg['source_timerange']={'start':0,'duration':us(end)-us(start)};mat['duration']=us(end)-us(start)
  voice=copy.deepcopy(seed['track']);voice.update(id=uid(),name='R4.1 實際 TTS・已配音',segments=[])
  for s,(a,_) in zip(rows,voices):
   # Pad only to frame boundary; preserve complete clip, no speech speed change.
   n=f"r41_voice_{s['id']:02}.wav";f=s['voiceEndFrame']-s['voiceStartFrame'];padded=a+array.array('h',[0])*(f*SPF-len(a));wav(res/n,padded);t=tr(s['voiceStartFrame'],s['voiceEndFrame']);mat=copy.deepcopy(seed['material']);mat.update(id=uid(),name=n,path='__PROJECT_ROOT__/Resources/'+n,duration=t['duration']);d['materials']['audios'].append(mat);seg=copy.deepcopy(seed['segment']);seg.update(id=uid(),material_id=mat['id'],target_timerange=t,source_timerange={'start':0,'duration':t['duration']},volume=1.,last_nonzero_volume=1.,extra_material_refs=[],common_keyframes=[])
   for k,ref in seed['extras']:
    x=copy.deepcopy(ref);x['id']=uid();d['materials'][k].append(x);seg['extra_material_refs'].append(x['id'])
   voice['segments'].append(seg)
  d['tracks'].insert(-1,voice);title='OMM Daily '+plan['requestId'][:60]+'-r41-'+uid()[:8].lower();d.update(id=tid,name=title,duration=duration,create_time=now,update_time=now);m.update(draft_id=uid(),draft_name=title,tm_duration=duration,tm_draft_create=now,tm_draft_modified=now,draft_timeline_materials_size_=sum(x.stat().st_size for x in res.iterdir() if x.is_file()));p.update(id=tid,main_timeline_id=tid,create_time=now,update_time=now);p['timelines'][0].update(id=tid,create_time=now,update_time=now);l['dockItems'][0]['timelineIds']=[tid];shutil.rmtree(dd/'Timelines'/old);(dd/'Timelines'/tid).mkdir();put(dd/'draft_content.json',d);put(dd/'Timelines'/tid/'draft_content.json',d);put(dd/'draft_meta_info.json',m);put(dd/'Timelines/project.json',p);put(dd/'timeline_layout.json',l)
  synced=copy.deepcopy(plan);synced['scenes']=[{**s,'startFrame':r['startFrame'],'endFrame':r['endFrame']} for s,r in zip(plan['scenes'],rows)];synced['durationFrames']=rows[-1]['endFrame'];put(stage/'timeline_plan.json',synced);put(stage/'visual_timeline.json',{'scenes':phases});report={'version':VERSION,'originalDurationFrames':plan['durationFrames'],'durationFrames':synced['durationFrames'],'scenes':rows,'limitations':'Actual TTS clip duration; proportional reveal only, not word-level ASR. Original text retained, do not regenerate TTS.'};put(stage/'sync_timeline.json',report)
  q=read(stage/'quality_report.json');q.update(durationFrames=synced['durationFrames'],status='STRUCTURAL_PASS_R41',reveal={'status':'MEASURED_CLIP_DURATION_PROPORTIONAL_REVEAL'},bgm={'status':'REGENERATED' if any(Path(a['path']).name=='omm_original_bgm.wav' for a in d['materials']['audios']) else 'DISABLED','ducking':'Actual TTS clip windows'});q['focusMotion']['settleFrames']=rows[0]['endFrame']-rows[0]['startFrame']-75 if q.get('focusMotion',{}).get('status')=='FOCUS_RENDERED' else None;q['cues']['events']=[dict(startFrame=quiz['endFrame']-90+i*30,endFrame=quiz['endFrame']-90+i*30+3,filename=f"cue_{quiz['id']}_{i}.wav") for i in range(3)]+[dict(startFrame=answer['startFrame'],endFrame=answer['startFrame']+9,filename=f"cue_{answer['id']}_answer.wav")];put(stage/'quality_report.json',q)
  def stamp(f):
   ms=round(f*1000/30);h,ms=divmod(ms,3600000);mi,ms=divmod(ms,60000);se,ms=divmod(ms,1000);return f'{h:02}:{mi:02}:{se:02},{ms:03}'
  (stage/'subtitles.srt').write_text('\n\n'.join(f"{s['id']}\n{stamp(s['voiceStartFrame'])} --> {stamp(s['voiceEndFrame'])}\n{s['narration']}" for s in rows[:6]),encoding='utf8');put(stage/'manifest.json',{f.relative_to(dd).as_posix():digest(f) for f in dd.rglob('*') if f.is_file()});verify(stage);(stage/'R41_SYNCED.txt').write_text('TTS is already included. Do not generate TTS again. Close CapCut then INSTALL_CAPCUT.cmd. Review scene timing and audio before exporting.\n',encoding='utf8');stage.rename(out)
 return report

def main():
 p=argparse.ArgumentParser();p.add_argument('--draft',type=Path);p.add_argument('--voices',type=Path,nargs=6);p.add_argument('--out',type=Path);p.add_argument('--ffmpeg',default='ffmpeg');p.add_argument('--ffprobe',default='ffprobe');p.add_argument('--project-root',type=Path);p.add_argument('--preflight-only',action='store_true');a=p.parse_args()
 report={'version':VERSION,'status':'FAIL','projects':[]};rp=BASE/'sync_preflight.json'
 try:
  require(not (a.draft and a.voices),'Choose one input mode');ff=resolve_tool('ffmpeg',a.ffmpeg);probe=resolve_tool('ffprobe',a.ffprobe);verify(BASE);plan=read(BASE/'timeline_plan.json');d=read(BASE/'Draft/draft_content.json');report['requestId']=plan['requestId']
  if a.voices:voices=[(pcm(f,ff),{'mode':'USER_ORDERED_FILES','source':f.name,'sha256':digest(f)}) for f in a.voices]
  elif a.draft:
   info={};report['projects'].append(info);voices=load_draft(BASE,d,plan,a.draft,ff,info,probe)
  else:
   root=a.project_root or Path(os.environ.get('LOCALAPPDATA',''))/'CapCut/User Data/Projects/com.lveditor.draft';default=root/d['name'];print('Expected original project:',default);print('Searching project root:',root)
   ready=[]
   for src in discover(root,d,plan):
    info={};report['projects'].append(info)
    try:
     v=load_draft(BASE,d,plan,src,ff,info,probe);ready.append((src,v,info));print('[READY]',src.parent.name,info['status'])
    except Exception as e:info['error']=str(e);print('[NOT READY]',src.parent.name,str(e))
   if len(ready)==1:print('Using unique verified project:',ready[0][0]);voices=ready[0][1];report['selected']=str(ready[0][0])
   elif ready:
    for i,(src,_,info) in enumerate(ready,1):print(f'[{i}] {src.parent.name} ({info["identity"]})')
    raw=input('Select verified project number (no default): ').strip();require(raw.isdigit() and 1<=int(raw)<=len(ready),'No verified project selected');src,voices,_=ready[int(raw)-1];report['selected']=str(src)
   else:
    raw=input('No ready project. Enter saved project folder or draft_content.json (not MP4): ').strip().strip('"');require(raw,'No ready TTS project. See sync_preflight.json; save TTS or specify --project-root / --draft.');info={};report['projects'].append(info);voices=load_draft(BASE,d,plan,Path(raw),ff,info,probe)
  rows,_=timing(plan,read(BASE/'visual_timeline.json')['scenes'],voices,read(BASE/'estimated_timeline.json')['scenes']);report.update(status='PREFLIGHT_PASS',durationFrames=rows[-1]['endFrame'],scenes=[r.get('source') for r in rows[:6]])
  for info in report['scenes']:
   if info and info.get('warnings'):print('WARNING:',info.get('source'),', '.join(info['warnings']))
  if a.preflight_only:print('R44_PREFLIGHT_PASS');return 0
  out=a.out or BASE.with_name(BASE.name+'-r44-'+uuid.uuid4().hex[:8]);r=build(BASE,out,voices);report.update(status='SYNC_PACKAGE_CREATED',output=str(out));print('R44_SYNC_PACKAGE_CREATED:',out);print('Duration:',r['originalDurationFrames']/30,'->',r['durationFrames']/30,'seconds');return 0
 except Exception as e:report.update(status='FAIL',error=str(e));print('ERROR:',e,file=sys.stderr);return 1
 finally:
  try:put(rp,report);print('Diagnostic:',rp)
  except OSError as e:print('Cannot write diagnostic:',e,file=sys.stderr)
if __name__=='__main__':sys.exit(main())

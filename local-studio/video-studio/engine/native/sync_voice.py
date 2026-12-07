"""UVT V1.4: retime a stable six-scene draft using a voice-only CapCut export.
Never edits the source package, installed projects, or CapCut registry.
"""
import argparse, array, copy, json, math, os, re, shutil, subprocess, sys, tempfile, time, uuid, wave
from pathlib import Path
from runtime_env import resolve_tool
from install import BASE, verify, read, put, digest
RATE=48000; FPS=30; SPF=RATE//FPS; HOP=480

def uid():return str(uuid.uuid4()).upper()
def us(f):return round(f*1000000/FPS)
def db_level(samples):
 return 10*math.log10(max(1e-12,sum(x*x for x in samples)/max(1,len(samples))/32768**2))
def decode(path,ffmpeg,expected):
 # Bound decoder output to original duration + half second. Reject longer/shorter inputs.
 proc=subprocess.run([ffmpeg,'-nostdin','-v','error','-i',str(path),'-map','0:a:0','-vn','-ac','1','-ar',str(RATE),'-t',str(expected+.5),'-f','s16le','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
 a=array.array('h');a.frombytes(proc.stdout)
 if sys.byteorder!='little':a.byteswap()
 if abs(len(a)-round(expected*RATE))>RATE*.12:raise ValueError('Audio length does not match the original work package. Export the unchanged original timeline.')
 return a

def retime(samples,scenes,threshold=-35):
 if not -55<=threshold<=-20:raise ValueError('threshold out of bounds')
 if len(scenes)!=6 or [s['kind'] for s in scenes]!=['hook','demonstrate','explain','apply','quiz','answer']:raise ValueError('Only daily English six-scene template supported')
 out=[];cursor=0;original=0
 for s in scenes:
  lo,hi=s['startFrame']*SPF,s['endFrame']*SPF
  if lo!=original or hi<=lo:raise ValueError('Original scene ranges invalid')
  original=hi;part=samples[lo:hi];levels=[db_level(part[i:i+HOP]) for i in range(0,len(part),HOP)]
  active=[i for i,v in enumerate(levels) if v>=threshold]
  if len(active)<10:raise ValueError(f"Scene {s['id']}: no reliable voice detected. Check audio, do not auto-cut.")
  # Refuse cuts close to an original boundary: could be a spill or truncated speech.
  if active[0]<8 or active[-1]>=len(levels)-8:raise ValueError(f"Scene {s['id']}: sound touches a scene boundary; adjust original voice clips and export again.")
  # Preserve all audio between first and last active windows, with 60 ms guard each side.
  first=max(0,(active[0]-6)*HOP);last=min(len(part),(active[-1]+7)*HOP)
  voice=part[first:last];lead=round(.15*RATE);tail=round((3 if s['kind']=='quiz' else 1.2 if s['kind']=='demonstrate' else .65 if s['kind']=='answer' else .4)*RATE)
  min_frames={'hook':90,'demonstrate':120,'explain':90,'apply':90,'quiz':150,'answer':120}[s['kind']]
  frames=max(min_frames,math.ceil((lead+len(voice)+tail)/SPF));length=frames*SPF
  padded=array.array('h',[0])*lead+voice+array.array('h',[0])*(length-lead-len(voice))
  info={'id':s['id'],'kind':s['kind'],'oldStartFrame':s['startFrame'],'oldEndFrame':s['endFrame'],'startFrame':cursor,'endFrame':cursor+frames,'sourceStartSeconds':round((lo+first)/RATE,3),'sourceEndSeconds':round((lo+last)/RATE,3),'voiceStartSeconds':round(cursor/FPS+lead/RATE,3),'voiceEndSeconds':round(cursor/FPS+(lead+len(voice))/RATE,3),'durationSeconds':round(frames/FPS,3),'narration':s['narration']}
  out.append((info,padded));cursor+=frames
 return out

def wav_write(path,samples):
 a=array.array('h',samples)
 if sys.byteorder!='little':a.byteswap()
 with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(a.tobytes())
def stamp(sec):
 ms=round(sec*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
def build(base,out,rows,source_name,threshold,source_hash=None):
 verify(base);base=base.resolve();out=out.resolve()
 if out.exists() or out==base or base in out.parents:raise ValueError('Use a new output folder outside source package; no overwrite.')
 if read(base/'export_mode.json').get('editable') or (base/'sync_timeline.json').exists():raise ValueError('Use an original stable visual work package, not a synced/editable draft.')
 d0=read(base/'Draft/draft_content.json');p=read(base/('timeline_plan.json' if (base/'timeline_plan.json').is_file() else 'video_plan.json'))
 if [t['type'] for t in d0['tracks']]!=['video','text'] or len(d0['tracks'][1]['segments'])!=6:raise ValueError('Original stable draft with six narration clips required')
 if len(rows)!=len(p['scenes']):raise ValueError('Scene count mismatch')
 if d0['duration']!=us(p['durationFrames']) or len(d0['tracks'][0]['segments'])!=len(p['scenes']):raise ValueError('Timeline metadata mismatch')
 for scene,v,t in zip(p['scenes'],d0['tracks'][0]['segments'],d0['tracks'][1]['segments']):
  expected={'start':us(scene['startFrame']),'duration':us(scene['endFrame'])-us(scene['startFrame'])}
  if v['target_timerange']!=expected or t['target_timerange']!=expected:raise ValueError('Timeline metadata mismatch')
 seed=read(base/'audio-seed.json');out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='uvt_sync_',dir=out.parent) as tmp:
  stage=Path(tmp)/'package';shutil.copytree(base/'Draft',stage/'Draft');draftdir=stage/'Draft'
  for n in ['video_plan.json','timeline_plan.json','estimated_timeline.json','request.json','youtube.txt','narration.txt','install.py','INSTALL_CAPCUT.cmd','export_mode.json','render_preview.py','RENDER_MP4.cmd']:
   if (base/n).is_file():shutil.copy2(base/n,stage/n)
  d=read(draftdir/'draft_content.json');m=read(draftdir/'draft_meta_info.json');proj=read(draftdir/'Timelines/project.json');layout=read(draftdir/'timeline_layout.json');old=d['id'];tid=uid();now=time.time_ns()//1000
  title='OMM Daily '+p['requestId'][:66]+'-sync-'+uuid.uuid4().hex[:8]
  if not re.fullmatch(r'OMM Daily [a-z0-9][a-z0-9_-]{0,79}',title):raise ValueError('Invalid project title')
  track=copy.deepcopy(seed['track']);track.update(id=uid(),name='同步旁白音軌',segments=[]);d['materials']['audios']=[]
  for (info,audio),vseg,tseg in zip(rows,d['tracks'][0]['segments'],d['tracks'][1]['segments']):
   start=us(info['startFrame']);dur=us(info['endFrame'])-start;n=f"voice_{info['id']:02}.wav";wav_write(draftdir/'Resources'/n,audio)
   tseg['target_timerange']={'start':start,'duration':dur};vseg['source_timerange']={'start':0,'duration':dur};vseg['target_timerange']={'start':start,'duration':dur}
   for k in vseg.get('common_keyframes',[]):
    for j,kf in enumerate(k['keyframe_list']):kf['time_offset']=0 if j==0 else dur-33333
   mat=copy.deepcopy(seed['material']);mat.update(id=uid(),name=n,duration=dur,path='__PROJECT_ROOT__/Resources/'+n);d['materials']['audios'].append(mat)
   seg=copy.deepcopy(seed['segment']);seg.update(id=uid(),material_id=mat['id'],source_timerange={'start':0,'duration':dur},target_timerange={'start':start,'duration':dur},volume=1.,last_nonzero_volume=1.,track_render_index=2,extra_material_refs=[])
   for key,ref in seed['extras']:
    ref=copy.deepcopy(ref);ref['id']=uid();d['materials'][key].append(ref);seg['extra_material_refs'].append(ref['id'])
   track['segments'].append(seg)
  d['tracks'].append(track);duration=us(rows[-1][0]['endFrame']);d.update(id=tid,name=title,duration=duration,create_time=now,update_time=now)
  m.update(draft_id=uid(),draft_name=title,tm_duration=duration,tm_draft_create=now,tm_draft_modified=now,draft_timeline_materials_size_=sum(x.stat().st_size for x in (draftdir/'Resources').iterdir() if x.is_file()))
  proj.update(id=tid,main_timeline_id=tid,create_time=now,update_time=now);proj['timelines'][0].update(id=tid,create_time=now,update_time=now);layout['dockItems'][0]['timelineIds']=[tid]
  shutil.rmtree(draftdir/'Timelines'/old);(draftdir/'Timelines'/tid).mkdir();put(draftdir/'draft_content.json',d);put(draftdir/'Timelines'/tid/'draft_content.json',d);put(draftdir/'draft_meta_info.json',m);put(draftdir/'Timelines/project.json',proj);put(draftdir/'timeline_layout.json',layout)
  report={'version':'UVT V1.4','sourceFile':source_name,'sourceDraftSHA256':digest(base/'Draft/draft_content.json'),'sourceMediaSHA256':source_hash,'thresholdDbFS':threshold,'originalDurationSeconds':p['durationFrames']/FPS,'durationSeconds':rows[-1][0]['endFrame']/FPS,'scenes':[r for r,_ in rows],'limitations':'Energy-based alignment only; no ASR, no word-level sync, no proof of same content. Voice-only input required.'};put(stage/'sync_timeline.json',report)
  (stage/'subtitles.srt').write_text('\n\n'.join(f"{i}\n{stamp(r['voiceStartSeconds'])} --> {stamp(r['voiceEndSeconds'])}\n{r['narration']}" for i,(r,_) in enumerate(rows,1))+'\n',encoding='utf8')
  put(stage/'manifest.json',{f.relative_to(draftdir).as_posix():digest(f) for f in draftdir.rglob('*') if f.is_file()});(stage/'README.txt').write_text('UVT V1.4 synced draft. Close CapCut and run INSTALL_CAPCUT.cmd. Audio is already included; narration text is retained. Mute or remove old audio before generating replacement TTS. Review pronunciation, scene boundaries, and captions. Original video_plan.json retained; actual timings in sync_timeline.json. SRT is scene-level, not word-level.\n',encoding='utf8')
  verify(stage);stage.rename(out)
 return report

def main():
 p=argparse.ArgumentParser();p.add_argument('media',nargs='?',type=Path);p.add_argument('--out',type=Path);p.add_argument('--ffmpeg',default='ffmpeg');p.add_argument('--threshold',type=float,default=-35);a=p.parse_args()
 try:
  if not a.media:
   raw=input('Voice-only CapCut export MP4/WAV (drag file here): ').strip().strip('"');a.media=Path(raw)
  if not a.media.is_file():raise ValueError('Input media not found')
  ff=resolve_tool('ffmpeg',a.ffmpeg)
  if not ff:raise ValueError('ffmpeg not found. Install separately or specify --ffmpeg path.')
  verify(BASE);plan=read(BASE/('timeline_plan.json' if (BASE/'timeline_plan.json').is_file() else 'video_plan.json'));samples=decode(a.media,ff,plan['durationFrames']/FPS);rows=retime(samples,plan['scenes'],a.threshold)
  out=a.out or BASE.with_name(BASE.name+'-synced-'+uuid.uuid4().hex[:8]);r=build(BASE,out,rows,a.media.name,a.threshold,digest(a.media));print(json.dumps(r,ensure_ascii=False,indent=2));print('SYNC_PACKAGE_CREATED:',out);return 0
 except Exception as e:print('ERROR:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

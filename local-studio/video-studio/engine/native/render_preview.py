"""Optional H.264 preview. Uses existing local ffmpeg, no downloads."""
import json, shutil, subprocess, tempfile, sys, wave
from pathlib import Path
from runtime_env import resolve_tool
from install import verify, BASE

def main():
 verify(BASE)
 ff=resolve_tool('ffmpeg');
 if not ff: raise RuntimeError('ffmpeg not on PATH; CapCut installation does not require ffmpeg.')
 out=BASE/'preview.mp4'
 if out.exists(): raise RuntimeError('preview.mp4 already exists; no overwrite.')
 mode=BASE/'export_mode.json';editable=mode.is_file() and json.loads(mode.read_text(encoding='utf8')).get('editable',False); media=BASE/('Preview' if editable else 'Draft/Resources'); synced=(BASE/'sync_timeline.json').is_file() and not (BASE/'R41_SYNCED.txt').is_file(); frames=json.loads((BASE/('sync_timeline.json' if synced else ('timeline_plan.json' if (BASE/'timeline_plan.json').is_file() else 'video_plan.json'))).read_text(encoding='utf8'))['scenes']
 draft=json.loads((BASE/'Draft/draft_content.json').read_text(encoding='utf8')); segments=draft['tracks'][0]['segments']; visual=BASE/'visual_timeline.json'; visual_frames=json.loads(visual.read_text(encoding='utf8'))['scenes'] if visual.is_file() and not editable else frames
 with tempfile.TemporaryDirectory(dir=BASE) as temp:
  tmp=Path(temp); files=[]
  for i,s in enumerate(visual_frames):
   n=s['endFrame']-s['startFrame'];name=s.get('filename',f"scene_{s['id']:02d}.png");f=tmp/f"{i:03d}.mp4";files.append(f)
   # Read actual draft keyframes; no voice is implied.
   k=next((k for k in segments[i].get('common_keyframes',[]) if k.get('property_type')=='KFTypeScaleX'),None); zoom=float(k['keyframe_list'][-1]['values'][0]) if k else 1.0
   vf=f"scale=2160:3840,zoompan=z='1+{zoom-1}*on/{max(1,n-1)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s=1080x1920:fps=30,format=yuv420p"
   if editable:vf=f'zoompan=z=1:d={n}:s=1080x1920:fps=30,format=yuv420p'
   subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-i',str(media/name)]+['-an']+['-vf',vf,'-frames:v',str(n),'-c:v','libx264','-preset','fast','-crf','19','-threads','2',str(f)],check=True)
  (tmp/'list.txt').write_text(''.join(f"file '{f.name}'\n" for f in files),encoding='utf8');subprocess.run([ff,'-hide_banner','-loglevel','error','-n','-f','concat','-safe','1','-i',str(tmp/'list.txt'),'-c','copy',str(tmp/'preview.mp4')],check=True)
  if synced:
   with wave.open(str(tmp/'voice.wav'),'wb') as w:
    w.setparams((1,2,48000,0,'NONE','not compressed'))
    for s in frames:
     with wave.open(str(media/f"voice_{s['id']:02d}.wav"),'rb') as r:w.writeframes(r.readframes(r.getnframes()))
   subprocess.run([ff,'-v','error','-n','-i',str(tmp/'preview.mp4'),'-i',str(tmp/'voice.wav'),'-c:v','copy','-c:a','aac','-b:a','128k',str(tmp/'mux.mp4')],check=True);(tmp/'mux.mp4').rename(out)
  elif draft['materials']['audios']:
   import array
   from math import floor
   pcm=array.array('h',[0])*(visual_frames[-1]['endFrame']*1600)
   materials={m['id']:m for m in draft['materials']['audios']}
   for track in draft['tracks']:
    if track['type']!='audio':continue
    for seg in track['segments']:
     m=materials[seg['material_id']]; offset=round(seg['target_timerange']['start']*48000/1000000)
     with wave.open(str(BASE/'Draft/Resources'/Path(m['path']).name),'rb') as r:
      a=array.array('h',r.readframes(r.getnframes()))
     for i,x in enumerate(a):
      if offset+i<len(pcm):pcm[offset+i]=max(-32768,min(32767,pcm[offset+i]+round(x*seg.get('volume',1))))
   with wave.open(str(tmp/'cues.wav'),'wb') as w:w.setparams((1,2,48000,0,'NONE','not compressed'));w.writeframes(pcm.tobytes())
   subprocess.run([ff,'-v','error','-n','-i',str(tmp/'preview.mp4'),'-i',str(tmp/'cues.wav'),'-c:v','copy','-c:a','aac','-b:a','128k',str(tmp/'mux.mp4')],check=True);(tmp/'mux.mp4').rename(out)
  else:(tmp/'preview.mp4').rename(out)
 print('PREVIEW_CREATED:',out)
if __name__=='__main__':
 try:main()
 except Exception as e:print('ERROR:',e);sys.exit(1)

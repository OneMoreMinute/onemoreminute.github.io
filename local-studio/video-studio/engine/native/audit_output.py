"""R4.3 read-only MP4 technical quality audit; not speech/visual semantics."""
import argparse,json,re,shutil,subprocess,sys
from pathlib import Path
from fractions import Fraction
from runtime_env import resolve_tool

def run(args):
 return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=180,text=True,encoding='utf8',errors='replace')
def duration_seconds(path):
 fp=resolve_tool('ffprobe');return float(run([fp,'-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(path)]).stdout.strip())
def audit(path,expected=None,profile="formal"):
 if profile not in ('formal','sample'):raise ValueError('Unknown audit profile')
 ff=resolve_tool('ffmpeg');fp=resolve_tool('ffprobe')
 if not path.is_file():raise RuntimeError('MP4 file not found: '+str(path))
 obj=json.loads(run([fp,'-v','error','-show_streams','-show_format','-of','json',str(path)]).stdout)
 v=next((s for s in obj['streams'] if s['codec_type']=='video'),None);a=next((s for s in obj['streams'] if s['codec_type']=='audio'),None)
 if not v:raise RuntimeError('No video stream')
 duration=float(obj['format']['duration']);fps=float(Fraction(v.get('avg_frame_rate','0/1')));dims=[v['width'],v['height']];checks={};metrics={'durationSeconds':duration,'resolution':dims,'fps':fps,'videoCodec':v['codec_name'],'audioCodec':a['codec_name'] if a else None}
 def check(key,ok,detail):checks[key]={'status':'PASS' if ok else 'FAIL','detail':detail}
 if profile=='formal':
  check('resolution',dims==[2160,3840],'Formal target 2160x3840 (portrait 4K); does not prove native detail')
  check('fps',abs(fps-60)<.01,'Formal target 60 fps (average); does not prove unique frames')
  check('video_codec',v['codec_name']=='h264','Formal target H.264')
  check('container',path.suffix.lower()=='.mp4' and 'mp4' in obj['format'].get('format_name','').split(','),'Formal target MP4')
 else:
  for key in ('resolution','fps','video_codec','container'):checks[key]={'status':'NOT_ASSESSED','detail':'Transfer sample; not a formal publishing audit'}
 check('audio_present',a is not None,'Audio stream required')
 if expected is not None:check('duration',abs(duration-expected)<=.1,'Expected %.3f s; tolerance 0.1 s'%expected)
 if a:
  data=run([ff,'-hide_banner','-nostats','-i',str(path),'-map','0:a:0','-af','ebur128=peak=true','-vn','-f','null','-']).stderr.rsplit('Summary:',1)[-1]
  for name,pat in [('integratedLUFS',r'\bI:\s*(-?[\d.]+) LUFS'),('loudnessRangeLU',r'\bLRA:\s*(-?[\d.]+) LU'),('truePeakDBTP',r'\bPeak:\s*(-?[\d.]+) dBFS')]:
   m=re.search(pat,data);metrics[name]=float(m.group(1)) if m else None
  peak=metrics['truePeakDBTP'];loud=metrics['integratedLUFS'];check('peak',peak is not None and peak<=-1,'Internal target <= -1 dBTP');check('loudness',loud is not None and -20<=loud<=-12,'Internal review target -20 to -12 LUFS (not platform standard)')
 return {'version':'UVT V1.6 R5','file':path.name,'profile':profile,'status':('SAMPLE_ONLY' if profile=='sample' and all(c['status']!='FAIL' for c in checks.values()) else 'TECHNICAL_PASS' if all(c['status']=='PASS' for c in checks.values()) else 'REVIEW_REQUIRED'),'metrics':metrics,'checks':checks,'notVerified':['TTS alignment','BGM-to-voice balance','countdown semantics','text legibility','CapCut playback']}
def main():
 p=argparse.ArgumentParser();p.add_argument('mp4',nargs='?',type=Path);p.add_argument('--timeline',type=Path);p.add_argument('--out',type=Path);p.add_argument('--profile',choices=['formal','sample'],default='formal');args=p.parse_args()
 try:
  f=args.mp4 or Path(input('MP4 file path: ').strip().strip('"'));expected=None
  if args.timeline:expected=json.loads(args.timeline.read_text(encoding='utf-8-sig'))['durationFrames']/30
  r=audit(f,expected,args.profile);s=json.dumps(r,ensure_ascii=False,indent=2);print(s)
  if args.out:
   with args.out.open('x',encoding='utf8') as w:w.write(s+'\n')
  return 0 if r['status'] in ('TECHNICAL_PASS','SAMPLE_ONLY') else 2
 except Exception as e:print('ERROR:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

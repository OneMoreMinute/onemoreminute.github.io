import sys, pathlib, unittest, array, math, copy, json, shutil, tempfile, subprocess
here=pathlib.Path(__file__).resolve().parent; tmp=tempfile.TemporaryDirectory(prefix='uvt_r41_test_');root=pathlib.Path(tmp.name);sys.path.insert(0,str(here.parent.parent/'engine/native'));subprocess.run(['node',str(here/'fixture.cjs'),str(root)],check=True)
import sync_r41 as S
from install import read,put,verify,digest
B=root/'fixture-true'; C=root/'fixture-false'; P=read(B/'timeline_plan.json');V=read(B/'visual_timeline.json')['scenes']; E=read(B/'estimated_timeline.json')['scenes']; D=read(B/'Draft/draft_content.json')
lengths=[2,6,3,2,5,4]; voices=[(array.array('h',(int(1200*math.sin(i/15)) for i in range(n*48000))),{'mode':'SYNTHETIC_TEST'}) for n in lengths]
class Tests(unittest.TestCase):
 def test_timing(self):
  r,v=S.timing(P,V,voices,E);self.assertEqual(r[-1]['endFrame']-r[-1]['startFrame'],90);self.assertGreaterEqual(r[4]['endFrame']-r[4]['voiceEndFrame'],90);self.assertEqual([x['endFrame']-x['startFrame'] for x in v if x['id']==5][-3:],[30]*3);self.assertEqual([x['endFrame']-x['startFrame'] for x in v if x['id']==1][:46],[30]+[1]*45);self.assertEqual(r[1]['voiceEndFrame']-r[1]['voiceStartFrame'],180);self.assertGreater(r[1]['endFrame']-r[1]['startFrame'],P['scenes'][1]['endFrame']-P['scenes'][1]['startFrame']);self.assertTrue(all(x['endFrame']==y['startFrame'] for x,y in zip(v,v[1:])))
 def test_build_bgm(self):
  out=root/'synced-true';shutil.rmtree(out,ignore_errors=True);before=digest(B/'Draft/draft_content.json');report=S.build(B,out,voices);verify(out);self.assertEqual(digest(B/'Draft/draft_content.json'),before);d=read(out/'Draft/draft_content.json');self.assertEqual([t['type'] for t in d['tracks']],['video','audio','audio','audio','text']);self.assertEqual(d['duration'],S.us(report['durationFrames']));self.assertEqual(read(out/'video_plan.json'),read(B/'video_plan.json'));self.assertEqual(len(d['tracks'][-2]['segments']),6)
 def test_build_no_bgm(self):
  out=root/'synced-false';shutil.rmtree(out,ignore_errors=True);S.build(C,out,voices);verify(out);self.assertEqual([t['type'] for t in read(out/'Draft/draft_content.json')['tracks']],['video','audio','audio','text'])
 def test_extract_and_reject(self):
  source=root/'live';source.mkdir(exist_ok=True);d=copy.deepcopy(D);track={'type':'audio','segments':[]};d['tracks'].append(track)
  for i,(a,_) in enumerate(voices):
   f=source/'textReading'/f'v{i}.wav';f.parent.mkdir(exist_ok=True);S.wav(f,a);mid=S.uid();dur=lengths[i]*1000000;d['materials']['audios'].append({'id':mid,'path':'##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##/textReading/'+f.name,'text_id':D['tracks'][-1]['segments'][i]['material_id']});track['segments'].append({'material_id':mid,'source_timerange':{'start':0,'duration':dur},'target_timerange':{'start':S.us(P['scenes'][i]['startFrame']),'duration':dur},'speed':1})
  f=source/'draft_content.json';put(f,d);x=S.load_draft(B,D,P,source,'ffmpeg');self.assertEqual([len(a) for a,_ in x],[len(a) for a,_ in voices]);self.assertTrue(all(m['match']=='text_id' for _,m in x));d['id']='OTHER';put(f,d);self.assertRaises(ValueError,S.load_draft,B,D,P,source,'ffmpeg');d['id']=D['id'];track['segments'].append(copy.deepcopy(track['segments'][0]));put(f,d);self.assertRaises(ValueError,S.load_draft,B,D,P,source,'ffmpeg')
 def test_wrong_visual(self):
  v=copy.deepcopy(V);v[1]['startFrame']+=1;self.assertRaises(ValueError,S.timing,P,v,voices,E)
 def test_mixed_mp4_not_draft(self):
  self.assertRaises(ValueError,S.load_draft,B,D,P,root/'mixed.mp4','ffmpeg')
if __name__=='__main__':unittest.main(verbosity=2)

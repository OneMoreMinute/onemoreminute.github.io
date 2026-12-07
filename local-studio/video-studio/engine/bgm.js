/* R4: original deterministic instrumental bed, PCM 48kHz mono. No samples/network. */
(function(root){'use strict';
const RATE=48000, FPS=30, BPM=100, TAU=2*Math.PI, BEAT=60/BPM;
// Original soft chord progression; sparse offbeat plucks, no drums or vocals.
const chords=[[48,55,59,64],[45,52,55,60],[41,48,52,57],[43,50,55,59]];
const freq=m=>440*Math.pow(2,(m-69)/12);
const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);};
function gain(scene,frame){if(scene.brandOutro)return .48;if(scene.kind==='demonstrate')return .16;if(scene.kind==='quiz'&&frame>=scene.endFrame-90)return .39;return .24;}
function envelope(plan){const n=plan.durationFrames;if(!Number.isInteger(n)||n<=0||n>2700)throw Error('背景音樂時長無效');const values=new Float32Array(n);for(const s of plan.scenes){for(let f=s.startFrame;f<s.endFrame;f++)values[f]=gain(s,f);}const result=new Float32Array(n);let prev=0;for(let f=0;f<n;f++){prev+=(values[f]-prev)*.15;result[f]=prev*smooth(f/12)*smooth((n-1-f)/36);}return result;}
function wav(plan){const env=envelope(plan),n=env.length*1600,b=new ArrayBuffer(44+2*n),v=new DataView(b);const str=(o,s)=>[...s].forEach((x,i)=>v.setUint8(o+i,x.charCodeAt(0)));str(0,'RIFF');v.setUint32(4,36+2*n,true);str(8,'WAVE');str(12,'fmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,RATE,true);v.setUint32(28,2*RATE,true);v.setUint16(32,2,true);v.setUint16(34,16,true);str(36,'data');v.setUint32(40,2*n,true);
 // Precompute a seamless 16-beat bed. Note envelopes are zero at phrase boundaries.
 const loopN=Math.round(16*BEAT*RATE),loop=new Float32Array(loopN);for(let i=0;i<loopN;i++){const t=i/RATE,beat=t/BEAT,bar=Math.floor(beat/4),local=t-bar*4*BEAT,ch=chords[bar];const padEnv=smooth(local/.25)*smooth((4*BEAT-local)/.35);let x=0;for(const m of ch){const a=TAU*freq(m)*local;x+=(Math.sin(a)+.09*Math.sin(2*a))*.065*padEnv;}const step=Math.floor(beat*2),pt=t-step*BEAT/2,pm=ch[[2,3,1,3,2,1,3,2][step%8]]+12;const a=TAU*freq(pm)*pt;const pe=smooth(pt/.012)*Math.exp(-pt*13)*smooth((BEAT/2-pt)/.04);x+=(Math.sin(a)+.16*Math.sin(a*2))*.12*pe;loop[i]=x;}
 for(let i=0;i<n;i++){const f=i/1600,j=Math.floor(f),g=env[j]+((env[j+1]??0)-env[j])*(f-j);v.setInt16(44+2*i,Math.round(32767*loop[i%loopN]*g),true);}return new Uint8Array(b);}
const api={wav,envelope,BPM,filename:'omm_original_bgm.wav'};if(typeof module==='object'&&module.exports)module.exports=api;else root.UVTBgm=api;})(globalThis);

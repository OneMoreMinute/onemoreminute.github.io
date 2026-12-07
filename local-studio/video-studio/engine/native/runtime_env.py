"""Local dependency discovery. No implicit downloads or global PATH changes."""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent

def config_path():
    return Path(os.environ.get('LOCALAPPDATA') or Path.home()) / 'UVT' / 'runtime.json'

def configured_dir():
    try: return Path(json.loads(config_path().read_text(encoding='utf8'))['ffmpegBin'])
    except (OSError, ValueError, KeyError, TypeError): return None

def candidates(name):
    exe = name + ('.exe' if os.name == 'nt' else '')
    if os.environ.get('UVT_FFMPEG_DIR'): yield Path(os.environ['UVT_FFMPEG_DIR']) / exe
    cfg = configured_dir()
    if cfg: yield cfg / exe
    for folder in (BASE/'bin', BASE/'ffmpeg'/'bin', BASE): yield folder/exe
    hit = shutil.which(name)
    if hit: yield Path(hit)
    if os.name == 'nt':
        local = Path(os.environ.get('LOCALAPPDATA') or Path.home())
        for folder in (local/'Microsoft/WinGet/Links', Path.home()/'scoop/shims', Path('C:/ffmpeg/bin'), Path(os.environ.get('ProgramData','C:/ProgramData'))/'chocolatey/bin'):
            yield folder/exe
        packages = local/'Microsoft/WinGet/Packages'
        if packages.is_dir():
            for package in sorted(packages.glob('Gyan.FFmpeg*')):
                yield from sorted(package.glob('*/bin/'+exe))
                yield package/'bin'/exe

def resolve_tool(name, override=None):
    if override and override != name:
        p = shutil.which(override) or override
        if Path(p).is_file(): return str(Path(p).resolve())
        raise RuntimeError('Explicit tool not found: '+str(override))
    for p in candidates(name):
        if p.is_file(): return str(p.resolve())
    raise RuntimeError(name+' not found. Run SETUP_ENV.cmd or set UVT_FFMPEG_DIR to its bin folder.')

def diagnose():
    report={'python':sys.executable,'pythonVersion':sys.version.split()[0],'tools':{}}
    for name in ('ffmpeg','ffprobe'):
        try:
            p=resolve_tool(name);r=subprocess.run([p,'-version'],capture_output=True,text=True,encoding='utf8',errors='replace',timeout=10,check=True)
            report['tools'][name]={'status':'PASS','path':p,'version':r.stdout.splitlines()[0]}
        except Exception as e: report['tools'][name]={'status':'FAIL','error':str(e)}
    return report

def main():
    p=argparse.ArgumentParser();p.add_argument('--bin',type=Path);p.add_argument('--install',action='store_true');a=p.parse_args()
    try:
        if a.install:
            if os.name!='nt': raise RuntimeError('WinGet installation is Windows-only')
            w=shutil.which('winget');
            if not w: raise RuntimeError('WinGet not found. Install FFmpeg separately, then use --bin.')
            subprocess.run([w,'install','--id','Gyan.FFmpeg','-e'],check=True)
        if a.bin:
            folder=a.bin.resolve();exe='.exe' if os.name=='nt' else ''
            for name in ('ffmpeg','ffprobe'):
                subprocess.run([str(folder/(name+exe)),'-version'],capture_output=True,check=True,timeout=10)
            f=config_path();f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps({'ffmpegBin':str(folder)},ensure_ascii=False,indent=2),encoding='utf8')
        report=diagnose();print(json.dumps(report,ensure_ascii=False,indent=2))
        f=config_path().with_name('runtime_diagnostic.json');f.parent.mkdir(parents=True,exist_ok=True);f.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        return 0 if all(t['status']=='PASS' for t in report['tools'].values()) else 1
    except Exception as e: print('ERROR:',e,file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())

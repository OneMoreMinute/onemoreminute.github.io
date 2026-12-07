"""Resolve local CapCut project placeholders; no global basename search."""
import re
from pathlib import Path, PureWindowsPath
TOKEN=re.compile(r'##_draftpath_placeholder_[0-9a-fA-F-]+_##',re.I)

def resolve_audio(raw,root):
    root=Path(root).resolve(); raw=str(raw).strip(); s=raw.replace('\\','/')
    if not s or '://' in s or s.startswith('//') or '..' in s.split('/'):
        raise ValueError('Unsafe/nonlocal TTS path: '+raw)
    # CapCut may store the token alone or after a stale absolute project prefix.
    matches=list(TOKEN.finditer(s))
    if matches:
        if len(matches)!=1 or (matches[0].start()>0 and s[matches[0].start()-1]!='/') or not s[matches[0].end():].startswith('/'):
            raise ValueError('Unsupported CapCut path placeholder: '+raw)
        rel=s[matches[0].end()+1:];p=root/rel; scoped=True
    elif s.startswith('__PROJECT_ROOT__/'):
        p=root/s[len('__PROJECT_ROOT__/'):];scoped=True
    elif Path(s).is_absolute() or PureWindowsPath(s).is_absolute():
        p=Path(s);scoped=False
    else:
        if ':' in s or '##_draftpath' in s: raise ValueError('Unsupported TTS path: '+raw)
        p=root/s;scoped=True
    if scoped and root not in p.resolve().parents: raise ValueError('TTS path escapes project: '+raw)
    if p.is_file(): return p.resolve()
    name=PureWindowsPath(s).name
    if not name or Path(name).suffix.lower() not in ('.wav','.mp3','.m4a','.aac','.flac','.ogg'): raise ValueError('Unsupported TTS filename: '+raw)
    hits=[]
    for q in root.rglob('*'):
        if q.name.casefold()==name.casefold() and q.is_file() and not q.is_symlink() and root in q.resolve().parents: hits.append(q.resolve())
    hits=sorted(set(hits))
    if len(hits)==1:return hits[0]
    if hits:raise ValueError('Ambiguous local TTS file: '+raw+'; candidates: '+ '; '.join(str(q) for q in hits))
    raise ValueError('Local audio file missing: '+raw+'; resolved: '+str(p)+'; searched project: '+str(root))

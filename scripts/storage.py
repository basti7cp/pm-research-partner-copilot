"""Atomic JSON storage and byte identities; no implicit overwrites."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

def read_json(path: Path) -> dict:
    def pairs(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError("Duplicate JSON key: "+k)
            out[k]=v
        return out
    value=json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs)
    if not isinstance(value,dict):raise ValueError("JSON root must be an object")
    return value

def write_json_atomic(path: Path, value: dict, *, overwrite: bool=False) -> None:
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+"\n"
    fd,tmp=tempfile.mkstemp(prefix="."+path.name+".",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            f.write(payload);f.flush();os.fsync(f.fileno())
        if overwrite:os.replace(tmp,path)
        else:os.link(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def sha256_file(path: Path) -> str:
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    return h.hexdigest()


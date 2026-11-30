"""Immutable rounds and byte-bound receipts."""
from datetime import datetime,timezone
from pathlib import Path
import re
from storage import read_json,write_json_atomic,sha256_file
from contracts import Problem

def round_paths(run_dir,round_id):
    if not re.fullmatch(r"round-\d{3,}",round_id):raise ValueError("Round ID must match round-001")
    base=Path(run_dir)/"snapshots"
    return base/(round_id+".json"),base/(round_id+".receipt.json")

def freeze_round(run_dir:Path,research:dict,*,round_id:str)->dict:
    snapshot,receipt=round_paths(run_dir,round_id)
    if snapshot.exists() or receipt.exists():raise FileExistsError("E_ROUND_EXISTS: "+round_id)
    run=read_json(Path(run_dir)/"run.json")
    write_json_atomic(snapshot,research)
    rec={"schema_version":"1.0","round_id":round_id,"run_id":run["run_id"],
         "created_at":datetime.now(timezone.utc).isoformat(),"research_sha256":sha256_file(snapshot),
         "run_sha256":sha256_file(Path(run_dir)/"run.json")}
    write_json_atomic(receipt,rec)
    return rec

def verify_round(run_dir:Path,*,round_id:str)->list[Problem]:
    snapshot,receipt=round_paths(run_dir,round_id)
    if not snapshot.exists() or not receipt.exists():return [Problem("E_SNAPSHOT_HASH",round_id,"Incomplete snapshot/receipt pair")]
    rec=read_json(receipt);errors=[]
    if rec.get("round_id")!=round_id or rec.get("research_sha256")!=sha256_file(snapshot):
        errors.append(Problem("E_SNAPSHOT_HASH",str(snapshot),"Snapshot identity mismatch"))
    run=read_json(Path(run_dir)/"run.json")
    if rec.get("run_sha256")!=sha256_file(Path(run_dir)/"run.json") or rec.get("run_id")!=run.get("run_id"):
        errors.append(Problem("E_SNAPSHOT_HASH","run.json","Frozen Auftrag changed"))
    return errors


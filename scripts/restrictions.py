"""Operational controls for the local pipeline. Trust configuration is operator-owned."""
import re
import subprocess
from pathlib import Path

from storage import sha256_file

ROOT = Path(__file__).resolve().parents[1]
TRUST_FILE = Path("/etc/pm-research-partner/allowed_signers")
CAPABILITIES = ("web", "pdf_visual", "python", "write")


def capability_record(context):
    supplied = context.get("capabilities", {})
    if not isinstance(supplied, dict) or supplied.keys() - set(CAPABILITIES):
        raise ValueError("Invalid execution_context.capabilities")
    result = {}
    for key in CAPABILITIES:
        row = supplied.get(key, {"state": "unchecked", "basis": "not recorded"})
        if (not isinstance(row, dict) or row.get("state") not in ("available", "unavailable", "unchecked")
                or not isinstance(row.get("basis"), str) or not row["basis"].strip()):
            raise ValueError("Invalid capability state/basis: " + key)
        result[key] = row
    return result


def check_run_path(directory, run_id):
    if not isinstance(run_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", run_id):
        raise ValueError("E_RUN_PATH: invalid run_id")
    expected = ROOT / "data" / "runs" / run_id
    if directory.absolute() != expected or directory.resolve() != expected:
        raise ValueError("E_RUN_PATH: expected " + str(expected))


def check_artifact_paths(directory, round_id=None):
    names = ["run.json", "request.json", "init.receipt.json", "research.json", "import_report.json",
             "reviews", "snapshots", "output"]
    if round_id:
        if not re.fullmatch(r"round-\d{3,}", round_id):
            raise ValueError("Invalid round ID")
        names.extend(["snapshots/" + round_id + suffix for suffix in (".json", ".receipt.json")])
        names.extend(["reviews/" + round_id + suffix for suffix in (".json", ".sig")])
        names.append("output/" + round_id)
    for name in names:
        path = directory / name
        if path.is_symlink() or path.resolve() != directory.resolve() / name:
            raise ValueError("E_RUN_PATH: redirected artifact: " + name)


def review_attested(run, directory, round_id, review, review_hash):
    """Verify an SSH signature with a trust file provisioned outside the research workspace."""
    signer = review.get("reviewer_identity")
    researcher = run["execution_context"].get("researcher_identity")
    signature = directory / "reviews" / (round_id + ".sig")
    kind = review.get("review_kind")
    if (kind not in ("human", "independent_ai") or not researcher or not isinstance(signer, str)
            or not signer.strip() or signer.strip().casefold() == researcher.strip().casefold()
            or not signature.is_file() or not review_hash):
        return False
    trusted_path = TRUST_FILE
    if not trusted_path.is_absolute() or trusted_path.resolve().is_relative_to(ROOT) or not trusted_path.is_file():
        return False
    message = f"{sha256_file(directory / 'run.json')} {round_id} {review_hash}\n"
    try:
        result = subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(trusted_path),
                                 "-I", kind + "/" + signer, "-n", "pm-research-review", "-s", str(signature)],
                                input=message.encode(), capture_output=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0

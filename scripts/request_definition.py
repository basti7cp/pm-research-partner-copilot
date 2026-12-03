"""Resolve a structured research request against the active project registers."""
from pathlib import Path

from restrictions import capability_record
from contracts import validate_contract
from import_legacy import initial_research
from storage import read_json, sha256_file

ROOT = Path(__file__).resolve().parents[1]
ROUTING = "prompts/routing.json"
REQUIRED = {"run_id", "route_id", "run_kind", "current_as_of", "review_policy",
            "execution_context", "read_paths"}
OPTIONAL = {"scope", "language", "baseline_id", "baseline_as_of"}


def project_file(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Expected repository-relative file path")
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or value != path.relative_to(ROOT).as_posix():
        raise ValueError("Expected canonical repository-relative path: " + value)
    return path


def file_ref(path):
    return {"path": path, "sha256": sha256_file(project_file(path))}


def resolve_request(request_path, created_at, *, restrictions=True):
    request_hash = sha256_file(request_path)
    request = read_json(request_path)
    if sha256_file(request_path) != request_hash:
        raise ValueError("Request changed during preflight")
    missing = REQUIRED - request.keys()
    unknown = request.keys() - REQUIRED - OPTIONAL
    if missing or unknown:
        raise ValueError(f"Request fields: missing={sorted(missing)}, unknown={sorted(unknown)}")

    context = request["execution_context"]
    if not isinstance(context, dict) or not isinstance(context.get("surface"), str) or not context["surface"].strip():
        raise ValueError("execution_context.surface must name the actual execution environment")

    routing = read_json(project_file(ROUTING))
    routes = [r for r in routing["routes"] if r["route_id"] == request["route_id"]]
    if len(routes) != 1:
        raise ValueError("Choose exactly one registered route_id")
    route = routes[0]
    catalog_path = routing["catalog_path"]
    registry_path = routing["baseline_registry_path"]
    catalog = read_json(project_file(catalog_path))
    registry = read_json(project_file(registry_path))
    matches = [b for b in registry["baselines"] if b["route_id"] == route["baseline_channel"]
               and all(b[key] == request[field] for field, key in
                       (("baseline_id", "baseline_id"), ("baseline_as_of", "as_of")) if field in request)]
    if len(matches) != 1:
        raise ValueError("Baseline missing, ambiguous or inconsistent with the requested route/date")
    baseline = matches[0]
    if sha256_file(project_file(baseline["original_path"])) != baseline["original_sha256"]:
        raise ValueError("E_ORIGINAL_HASH: baseline bytes differ from register")

    required_paths = {".github/copilot-instructions.md", routing["system_path"], ROUTING,
                      route["master_path"], catalog_path, registry_path, routing["knowledge_index_path"],
                      "docs/data-contract.md", "docs/implementation-notes.md", "docs/workflow.md",
                      "docs/copilot-operation.md"}
    paths = request["read_paths"]
    if not isinstance(paths, list) or not all(isinstance(p, str) for p in paths):
        raise ValueError("read_paths must list the files actually read")
    if len(set(paths)) != len(paths) or required_paths - set(paths):
        raise ValueError(f"Duplicate read paths or missing files: {sorted(required_paths - set(paths))}")
    other_masters = {r["master_path"] for r in routing["routes"] if r != route}
    if other_masters.intersection(paths):
        raise ValueError("Only the chosen route's master may be active")

    defaults = {"company_ids": list(catalog["companies"]), "principle_ids": list(catalog["principles"]),
                "technology_ids": route["default_technology_ids"]}
    supplied = request.get("scope", {})
    if not isinstance(supplied, dict) or supplied.keys() - defaults.keys():
        raise ValueError("Unknown scope dimension or invalid scope object")
    scope = defaults | supplied
    for field, values in scope.items():
        if not isinstance(values, list) or not values or not all(isinstance(v, str) for v in values):
            raise ValueError("Expected nonempty ID list: scope." + field)
    if set(scope["technology_ids"]) - set(route["allowed_technology_ids"]):
        raise ValueError("Technologies outside route")
    origins = {k: "request" for k in REQUIRED - {"read_paths"}}
    origins.update({k: "request" if k in request else registry_path
                    for k in ("baseline_id", "baseline_as_of")})
    origins["language"] = "request" if "language" in request else ROUTING
    for field in scope:
        origins["scope." + field] = ("request" if field in supplied else
                                     ROUTING if field == "technology_ids" else catalog_path)
    run = {k: request[k] for k in REQUIRED - {"read_paths"}}
    run.update(schema_version="1.0", rule_version=routing["rule_version"], created_at=created_at,
               language=request.get("language", routing["default_language"]), scope=scope,
               baseline_id=baseline["baseline_id"], baseline_as_of=baseline["as_of"],
               baseline_sha256=baseline["original_sha256"], catalog_ref=file_ref(catalog_path),
               instruction_refs=[file_ref(p) for p in paths],
               request_ref={"path": "request.json", "sha256": request_hash}, parameter_sources=origins)
    if restrictions:
        identity = context.get("researcher_identity")
        if identity is not None and (not isinstance(identity, str) or not identity.strip()):
            raise ValueError("Invalid researcher_identity")
        run["restrictions_version"] = 1
        run["execution_context"] = {**context, "capabilities": capability_record(context)}
    errors = validate_contract(run, initial_research(run, catalog), catalog)
    if errors:
        raise ValueError("; ".join(f"{e.path}: {e.message}" for e in errors))
    return run

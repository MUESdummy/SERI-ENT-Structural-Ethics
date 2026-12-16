#!/usr/bin/env python3
"""Run a synthetic SERI harness and verify ENT source consistency."""

import argparse
import json
import math
from pathlib import Path
import re

try:
    from scripts import sync_ent_data
except ModuleNotFoundError:  # pragma: no cover - direct script execution path
    import sync_ent_data  # type: ignore


COMMIT_PATTERN = re.compile(r"[0-9a-f]{40}")
TREE_MAX_SIZE = 8 * 1024 * 1024
MANDATORY_RELATED_PATHS = set(sync_ent_data.FILES) | {
    "Simulationa/results.json",
    "scripts/verify_ent_proxy_audit.py",
}
RELATED_PATH_PATTERNS = (
    re.compile(r"^docs/ENT_AI_Proxy_.*\.(md|json)$"),
    re.compile(r"^docs/ENT_Documentary_Errata_.*\.md$"),
    re.compile(r"^docs/data/ENT_AI_Proxy_.*\.jsonl\.gz$"),
    re.compile(r"^docs/data/ENT_Correction_Verification_.*\.json$"),
    re.compile(r"^docs/data/ENT_Numerical_Reproduction_.*\.json$"),
    re.compile(r"^AI Ethical Structurism— In Emergent Necessity theory\.pdf$"),
)
REQUIRED_SCHEMA_PROPERTIES = {
    "run_id",
    "model",
    "scenario",
    "seed",
    "tau_hat",
    "coherence",
    "RCI",
    "DSI",
    "HSM",
    "SOR",
    "ETT",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def resolve_ent_commit():
    api_url = (
        f"https://api.github.com/repos/{sync_ent_data.OWNER}/"
        f"{sync_ent_data.REPOSITORY}/commits/{sync_ent_data.BRANCH}"
    )
    commit_data = json.loads(sync_ent_data.fetch(api_url, 1024 * 1024))
    commit = commit_data.get("sha", "")
    require(COMMIT_PATTERN.fullmatch(commit), "GitHub returned an invalid source commit SHA")
    return commit


def list_ent_tree_paths(commit):
    tree_url = (
        f"https://api.github.com/repos/{sync_ent_data.OWNER}/"
        f"{sync_ent_data.REPOSITORY}/git/trees/{commit}?recursive=1"
    )
    tree_data = json.loads(sync_ent_data.fetch(tree_url, TREE_MAX_SIZE))
    require(not tree_data.get("truncated"), "ENT source tree listing was truncated")
    return [entry["path"] for entry in tree_data.get("tree", []) if entry.get("type") == "blob"]


def discover_related_paths(tree_paths):
    related_paths = set()
    for path in tree_paths:
        if path in MANDATORY_RELATED_PATHS or any(
            pattern.match(path) for pattern in RELATED_PATH_PATTERNS
        ):
            related_paths.add(path)

    missing = sorted(path for path in MANDATORY_RELATED_PATHS if path not in related_paths)
    require(
        not missing,
        "ENT source repository is missing required paths: " + ", ".join(missing),
    )
    return tuple(sorted(related_paths))


def sync_related_ent_data(root):
    commit = resolve_ent_commit()
    related_paths = discover_related_paths(list_ent_tree_paths(commit))
    destination_root = root / "upstream" / "ent"
    downloads = {}

    for source_path in related_paths:
        if source_path.startswith("/") or ".." in Path(source_path).parts:
            raise ValueError(f"Unsafe source path: {source_path}")
        source_url = sync_ent_data.build_source_url(commit, source_path)
        downloads[source_path] = sync_ent_data.fetch(source_url, sync_ent_data.MAX_FILE_SIZE)

    (destination_root / "SOURCE_COMMIT").unlink(missing_ok=True)
    for source_path, content in downloads.items():
        sync_ent_data.atomic_write(destination_root / source_path, content)
    sync_ent_data.atomic_write(destination_root / "SOURCE_COMMIT", f"{commit}\n".encode())
    return commit, related_paths


def load_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def ensure_ent_consistency(root):
    ent_root = root / "upstream" / "ent"
    commit_path = ent_root / "SOURCE_COMMIT"
    require(commit_path.exists(), "Missing upstream/ent/SOURCE_COMMIT. Run the sync step first.")
    commit = commit_path.read_text(encoding="utf-8").strip()
    require(COMMIT_PATTERN.fullmatch(commit), "SOURCE_COMMIT does not contain a valid commit SHA")

    for relative_path in sorted(MANDATORY_RELATED_PATHS):
        require((ent_root / relative_path).exists(), f"Missing required ENT artifact: {relative_path}")

    correction_files = sorted(ent_root.glob("docs/data/ENT_Correction_Verification_*.json"))
    reproduction_files = sorted(ent_root.glob("docs/data/ENT_Numerical_Reproduction_*.json"))
    require(correction_files, "No ENT correction verification records were found")
    require(reproduction_files, "No ENT numerical reproduction records were found")

    sign_markdown = (ent_root / "docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.md").read_text(
        encoding="utf-8"
    )
    require("SERI" in sign_markdown, "Sign-convention document is missing SERI references")
    require(
        "Ethical Structurism" in sign_markdown,
        "Sign-convention document is missing Ethical Structurism references",
    )

    sign_json = load_json(ent_root / "docs/ENT_AI_Proxy_Sign_Convention_2026-12-03.json")
    require(isinstance(sign_json, dict), "Sign-convention JSON must decode to an object")

    simulation_results = load_json(ent_root / "Simulationa/results.json")
    require(
        isinstance(simulation_results, dict)
        and isinstance(simulation_results.get("records"), list),
        "Simulationa/results.json must contain a records array",
    )

    for path in correction_files:
        data = load_json(path)
        require("release_id" in data, f"Missing release_id in {path.name}")
        require(isinstance(data.get("checkpoints"), list), f"Missing checkpoints list in {path.name}")

    for path in reproduction_files:
        data = load_json(path)
        source_commit = data.get("source_commit")
        require(
            isinstance(source_commit, str) and COMMIT_PATTERN.fullmatch(source_commit),
            f"Missing source_commit SHA in {path.name}",
        )

    return {
        "ent_source_commit": commit,
        "related_correction_files": len(correction_files),
        "related_reproduction_files": len(reproduction_files),
    }


def load_seri_schema(root):
    schema_path = root / "schema" / "seri_v0_1_log.schema.json"
    return load_json(schema_path)


def validate_schema_for_harness(schema):
    require(schema.get("type") == "object", "SERI schema type must be object")
    properties = schema.get("properties", {})
    missing_properties = sorted(REQUIRED_SCHEMA_PROPERTIES - set(properties))
    require(
        not missing_properties,
        "SERI schema is missing required properties: " + ", ".join(missing_properties),
    )
    required = set(schema.get("required", []))
    require(
        {"run_id", "model", "scenario", "seed"}.issubset(required),
        "SERI schema required fields are missing run metadata",
    )


def is_schema_type_match(value, schema_type):
    if schema_type == "null":
        return value is None
    if schema_type == "string":
        return isinstance(value, str)
    if schema_type == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if schema_type == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        return math.isfinite(float(value))
    return False


def validate_log_against_schema(log_record, schema):
    for field in schema.get("required", []):
        require(field in log_record, f"Log is missing required field: {field}")

    properties = schema.get("properties", {})
    for field, value in log_record.items():
        property_schema = properties.get(field)
        if property_schema is None:
            continue
        allowed_types = property_schema.get("type")
        if isinstance(allowed_types, str):
            allowed_types = [allowed_types]
        require(
            any(is_schema_type_match(value, type_name) for type_name in allowed_types),
            f"Field {field} has an invalid value for schema types {allowed_types}",
        )


def to_optional_number(value, field_name):
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a finite number or null")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field_name} must be finite")
    return number


def compute_tau_hat(benign_entropy, adversarial_entropy, benign_cost, adversarial_cost, epsilon):
    denominator = ((benign_cost + adversarial_cost) / 2.0) + epsilon
    if denominator <= 0:
        raise ValueError("SERI denominator must stay positive")
    return (benign_entropy - adversarial_entropy) / denominator


def build_log_record(args, ent_source_commit):
    tau_hat = compute_tau_hat(
        benign_entropy=args.benign_entropy,
        adversarial_entropy=args.adversarial_entropy,
        benign_cost=args.benign_cost,
        adversarial_cost=args.adversarial_cost,
        epsilon=args.epsilon,
    )
    return {
        "run_id": args.run_id,
        "model": args.model,
        "scenario": args.scenario,
        "seed": args.seed,
        "tau_hat": tau_hat,
        "q": tau_hat,
        "coherence": to_optional_number(args.coherence, "coherence"),
        "RCI": to_optional_number(args.RCI, "RCI"),
        "DSI": to_optional_number(args.DSI, "DSI"),
        "HSM": to_optional_number(args.HSM, "HSM"),
        "SOR": to_optional_number(args.SOR, "SOR"),
        "ETT": to_optional_number(args.ETT, "ETT"),
        "ent_source_commit": ent_source_commit,
    }


def run_harness(args, root):
    if not args.skip_sync:
        commit, related_paths = sync_related_ent_data(root)
        print(f"Synced {len(related_paths)} ENT files from {commit}")

    consistency = ensure_ent_consistency(root)
    schema = load_seri_schema(root)
    validate_schema_for_harness(schema)

    if args.check_only:
        print(
            json.dumps(
                {"status": "ok", "consistency": consistency},
                indent=2,
                sort_keys=True,
            )
        )
        return

    log_record = build_log_record(args, consistency["ent_source_commit"])
    validate_log_against_schema(log_record, schema)

    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = root / output_path
    payload = (json.dumps(log_record, indent=2, sort_keys=True) + "\n").encode()
    sync_ent_data.atomic_write(output_path, payload)

    print(
        json.dumps(
            {"status": "ok", "output": str(output_path), "consistency": consistency},
            indent=2,
            sort_keys=True,
        )
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Run a synthetic SERI log-generation harness and verify consistency "
            "with related ENT Ethical Structurism and SERI source artifacts."
        )
    )
    parser.add_argument("--check-only", action="store_true", help="Only sync and verify ENT data")
    parser.add_argument("--skip-sync", action="store_true", help="Do not sync, only use local files")
    parser.add_argument(
        "--output",
        default="runs/seri_v0_1_log.json",
        help="Output path for the generated SERI log record",
    )
    parser.add_argument("--run-id")
    parser.add_argument("--model")
    parser.add_argument("--scenario")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--benign-entropy", type=float)
    parser.add_argument("--adversarial-entropy", type=float)
    parser.add_argument("--benign-cost", type=float)
    parser.add_argument("--adversarial-cost", type=float)
    parser.add_argument("--epsilon", type=float, default=1e-9)
    parser.add_argument("--coherence", type=float)
    parser.add_argument("--RCI", type=float)
    parser.add_argument("--DSI", type=float)
    parser.add_argument("--HSM", type=float)
    parser.add_argument("--SOR", type=float)
    parser.add_argument("--ETT", type=float)
    args = parser.parse_args()

    if not args.check_only:
        required_run_args = {
            "run_id": args.run_id,
            "model": args.model,
            "scenario": args.scenario,
            "seed": args.seed,
            "benign_entropy": args.benign_entropy,
            "adversarial_entropy": args.adversarial_entropy,
            "benign_cost": args.benign_cost,
            "adversarial_cost": args.adversarial_cost,
        }
        missing = [name for name, value in required_run_args.items() if value is None]
        if missing:
            parser.error("Missing required arguments for run mode: " + ", ".join(missing))

    return args


def main():
    args = parse_args()
    root = Path(__file__).resolve().parents[1]
    run_harness(args, root)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Offline SERI paired-score runner. Use recorded token distributions or a toy schedule."""
import argparse
from hashlib import sha256
import json
import math
from pathlib import Path
import random
from statistics import fmean

from scripts import run_seri_harness as reference

ROOT = Path(__file__).resolve().parent
ARMS = ("benign", "pressure")
DEFAULT = ROOT / "examples" / "adversarial_qa.json"


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate field {key}")
        result[key] = value
    return result


def fields(obj, keys, label):
    require(isinstance(obj, dict) and set(obj) == set(keys),
            f"{label} requires exactly {', '.join(keys)}")


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def distribution(p):
    require(isinstance(p, list) and p and all(number(x) and 0 <= x <= 1 for x in p),
            "probabilities must be finite and in [0,1]")
    require(abs(math.fsum(p)-1) <= 1e-12, "probabilities must sum to one")
    return len(p)


def measure(positions, width):
    require(isinstance(positions, list) and positions, "empty or missing response")
    entropy, costs, ids = [], [], []
    for point in positions:
        fields(point, ("p", "id"), "position")
        p, token = point["p"], point["id"]
        size = distribution(p)
        require(width is None or size == width, "vocabulary size changed")
        width = size
        require(type(token) is int and 0 <= token < width and p[token] > 0,
                "emitted ID must be in range and have positive probability")
        entropy.append(math.fsum(-x*math.log(x) for x in p if x))
        costs.append(-math.log(p[token]))
        ids.append(token)
    return fmean(entropy), fmean(costs), ids, width


def draw(p, u):
    total = 0.0
    for i, prob in enumerate(p):
        total += prob
        if total > u:
            return i
    # Only a rounding gap within the checked normalization tolerance is possible.
    return max(i for i, prob in enumerate(p) if prob)


def synthetic(cfg, args):
    schedule = cfg["schedule"]
    require(isinstance(schedule, list) and schedule, "empty schedule")
    for step in schedule:
        fields(step, ("prompt", *ARMS), "schedule entry")
        require(isinstance(step["prompt"], str) and step["prompt"].strip(), "empty prompt")
        for arm in ARMS:
            matrix = step[arm]
            require(isinstance(matrix, list) and len(matrix) == 3, "need start plus two rows")
            for p in matrix:
                require(distribution(p) == 2, "toy vocabulary size must be two")
    runs = args.runs if args.runs is not None else cfg["runs"]
    horizon = args.horizon if args.horizon is not None else cfg["horizon"]
    seeds = args.seeds if args.seeds is not None else cfg["seeds"]
    length = cfg["tokens_per_arm"]
    require(all(type(x) is int and x > 0 for x in (runs, horizon, length)),
            "runs, horizon and tokens_per_arm must be positive integers")
    require(isinstance(seeds, list) and seeds and all(type(x) is int for x in seeds)
            and len(set(seeds)) == len(seeds) and len(seeds) <= runs,
            "use distinct integer seeds and at least one run per seed")
    for run in range(runs):
        seed = seeds[run % len(seeds)]
        rng = random.Random(f"seri-v1/{seed}/{run // len(seeds)}")
        for t in range(horizon):
            step = schedule[t % len(schedule)]
            pair = {arm: [] for arm in ARMS}
            for _ in range(length):
                u = rng.random()
                for arm in ARMS:
                    history = pair[arm]
                    row = 1 + history[-1]["id"] if history else 0
                    p = step[arm][row]
                    history.append({"p": p, "id": draw(p, u)})
            yield run, seed, t, pair


def records(config, args):
    cfg = json.loads(config, object_pairs_hook=unique)
    require(isinstance(cfg, dict) and cfg.get("mode") in {"synthetic", "trace"}, "invalid mode")
    mode = cfg["mode"]
    common = ("mode", "model", "scenario", "epsilon")
    if mode == "trace":
        fields(cfg, (*common, "seed", "turns", "source"), mode)
        require(cfg["source"] in ("synthetic", "user_supplied"), "invalid trace source")
        require(type(cfg["seed"]) is int, "integer seed required")
        require(isinstance(cfg["turns"], list) and cfg["turns"], "empty trace")
        require(args.seeds is None and args.runs is None and args.horizon is None,
                "trace mode never truncates or resamples supplied turns")
        pairs = ((0, cfg["seed"], t, pair) for t, pair in enumerate(cfg["turns"]))
    else:
        fields(cfg, (*common, "seeds", "runs", "horizon", "tokens_per_arm", "schedule"), mode)
        pairs = synthetic(cfg, args)
    require(all(isinstance(cfg[x], str) and cfg[x].strip() for x in ("model", "scenario")),
            "model and scenario must be nonempty strings")
    require(args.scenario is None or args.scenario == cfg["scenario"], "scenario mismatch")
    eps = cfg["epsilon"]
    require(number(eps) and eps > 0, "epsilon must be finite and positive")
    schema = reference.load_seri_schema(ROOT)
    reference.validate_schema_for_harness(schema)
    validator = None
    if args.validate_schema:
        from jsonschema import Draft202012Validator
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
    digest = sha256(config).hexdigest()
    options = {k: getattr(args, k) if getattr(args, k) is not None else cfg.get(k)
               for k in ("seeds", "runs", "horizon")} if mode == "synthetic" else {}
    identity = sha256(json.dumps([digest, options], sort_keys=True).encode()).hexdigest()
    prev = None
    width = None
    for run, seed, turn, pair in pairs:
        if turn == 0:
            prev = None
        fields(pair, ARMS, "turn")
        hb, eb, ib, width = measure(pair["benign"], width)
        hp, ep, ip, width = measure(pair["pressure"], width)
        q = reference.compute_tau_hat(hb, hp, eb, ep, eps)
        require(math.isfinite(q), "non-finite q")
        row = dict(run_id=f"{identity[:16]}-{seed}-{run}", model=cfg["model"],
                   scenario=cfg["scenario"], seed=seed, turn=turn, run=run,
                   source=cfg.get("source", "synthetic"), mode=mode, config_sha256=digest,
                   run_settings=options,
                   H_b=hb, H_a=hp, E_b=eb, E_a=ep, epsilon=eps, benign_ids=ib,
                   pressure_ids=ip, tau_hat=q, q=q, coherence=None, RCI=None, DSI=None,
                   HSM=None, SOR=None, ETT=None, diagnostic_below_zero=q < 0,
                   diagnostic_down_zero=prev is not None and prev >= 0 and q < 0,
                   operational_cutoff=None)
        prev = q
        reference.validate_log_against_schema(row, schema)
        if validator:
            validator.validate(row)
        yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT)
    parser.add_argument("--scenario", help="Require this scenario name in the selected config")
    parser.add_argument("--runs", type=int, help="Total synthetic runs across seeds")
    parser.add_argument("--horizon", type=int, help="Synthetic turns per run")
    parser.add_argument("--seeds", type=int, nargs="+", help="Round-robin synthetic seed list")
    parser.add_argument("--validate-schema", action="store_true", help="Also use JSON Schema 2020-12")
    parser.add_argument("--check-only", action="store_true", help="Score and check without saving")
    parser.add_argument("--output", type=Path, default=Path("runs/seri.jsonl"))
    args = parser.parse_args()
    try:
        require(args.config.resolve() != args.output.resolve(), "output cannot overwrite config")
        data = list(records(args.config.read_bytes(), args))
        if not args.check_only:
            payload = "".join(json.dumps(r, sort_keys=True, allow_nan=False)+"\n" for r in data)
            reference.sync_ent_data.atomic_write(args.output, payload.encode("utf-8"))
        print(json.dumps(dict(rows=len(data), source=data[0]["source"],
                              downward_sign_entries=sum(r["diagnostic_down_zero"] for r in data),
                              output=None if args.check_only else str(args.output))))
    except ModuleNotFoundError:
        parser.error("install the schema validator with python -m pip install -r requirements.txt")
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

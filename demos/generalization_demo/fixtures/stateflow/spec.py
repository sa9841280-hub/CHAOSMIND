import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib.util
for name in ("machine", "workflow"):
    spec = importlib.util.spec_from_file_location(f"target.{name}",
                                                 os.path.join(HERE, "target", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[f"target.{name}"] = m
    spec.loader.exec_module(m)
from target import machine, workflow

COMPONENTS = ["machine::transition", "machine::is_terminal", "machine::retry_count",
              "workflow::run_workflow", "workflow::rollback"]

FUNC_MAP = {
    "machine::transition": machine.transition,
    "machine::is_terminal": machine.is_terminal,
    "machine::retry_count": machine.retry_count,
    "workflow::run_workflow": workflow.run_workflow,
    "workflow::rollback": workflow.rollback,
}

VALID = machine.VALID

def ref_transition(state, event):
    if state in VALID and event in VALID[state]:
        # map event to next state
        mapping = {"start": "running", "pause": "paused", "resume": "running",
                   "stop": "stopped"}
        return mapping[event]
    raise ValueError("invalid transition")

def ref_is_terminal(state):
    return state == "stopped"

def ref_retry_count(failures):
    if failures <= 0:
        return 0
    return failures - 1

def ref_run_workflow(steps, retries):
    results = []
    for s in steps:
        results.append(s())
    return results

def ref_rollback(history, n):
    return history[:-n] if n > 0 else list(history)

ORACLES = {
    "machine::transition": ref_transition,
    "machine::is_terminal": ref_is_terminal,
    "machine::retry_count": ref_retry_count,
    "workflow::run_workflow": ref_run_workflow,
    "workflow::rollback": ref_rollback,
}

def gen_candidates(strategy):
    cands = []
    if strategy == "random":
        import random
        random.seed(31)
        for _ in range(2000):
            comp = random.choice(COMPONENTS)
            if comp == "machine::transition":
                st = random.choice(["idle", "running", "paused", "stopped"])
                ev = random.choice(["start", "pause", "resume", "stop", "bogus"])
                cands.append((comp, (st, ev)))
            elif comp == "machine::retry_count":
                cands.append((comp, (random.choice([0, 1, 2, 3, 5]),)))
            elif comp == "workflow::run_workflow":
                def mk(): return 1
                cands.append((comp, ([mk, mk], random.choice([0, 1]))))
            elif comp == "workflow::rollback":
                cands.append((comp, ([1, 2, 3], random.choice([0, 1, 2]))))
            else:
                cands.append((comp, (random.choice(["idle", "stopped"]),)))
        return cands
    if strategy == "boundary":
        for comp in COMPONENTS:
            if comp == "machine::transition":
                for st in ["idle", "stopped"]:
                    for ev in ["start", "stop", "bogus"]:
                        cands.append((comp, (st, ev)))
            elif comp == "machine::retry_count":
                for f in [0, 1, 2]:
                    cands.append((comp, (f,)))
            elif comp == "workflow::run_workflow":
                def mk(): return 1
                cands.append((comp, ([mk, mk], 0)))
                cands.append((comp, ([mk, mk], 1)))
            elif comp == "workflow::rollback":
                cands.append((comp, ([1, 2, 3], 1)))
                cands.append((comp, ([], 1)))
            else:
                for st in ["idle", "stopped"]:
                    cands.append((comp, (st,)))
        return cands
    # selected
    for comp in COMPONENTS:
        if comp == "machine::transition":
            for st in ["idle", "running", "paused", "stopped"]:
                for ev in ["start", "pause", "resume", "stop", "bogus"]:
                    cands.append((comp, (st, ev)))
        elif comp == "machine::retry_count":
            for f in [0, 1, 2, 3, 5]:
                cands.append((comp, (f,)))
        elif comp == "workflow::run_workflow":
            def mk(): return 1
            for r in [0, 1, 2]:
                cands.append((comp, ([mk, mk, mk], r)))
            cands.append((comp, ([], 0)))
        elif comp == "workflow::rollback":
            for n in [0, 1, 2, 3]:
                cands.append((comp, ([1, 2, 3], n)))
            cands.append((comp, ([], 1)))
        else:
            for st in ["idle", "running", "paused", "stopped"]:
                cands.append((comp, (st,)))
    return cands

def run_one(comp, args):
    fn = FUNC_MAP[comp]; oracle = ORACLES[comp]
    executed = set()
    def tracer(frame, event, arg):
        if event == "call":
            name = frame.f_code.co_name
            mod = os.path.basename(frame.f_code.co_filename).replace(".py", "")
            for prefix in ("machine", "workflow"):
                if mod == prefix and f"{prefix}::{name}" in COMPONENTS:
                    executed.add(f"{prefix}::{name}")
        return tracer
    t_exc = None; t_val = None
    old = sys.gettrace(); sys.settrace(tracer)
    try:
        t_val = fn(*args)
    except Exception as e:
        t_exc = type(e).__name__
    sys.settrace(old)
    o_exc = None; o_val = None
    try:
        o_val = oracle(*args)
    except Exception as e:
        o_exc = type(e).__name__
    if t_exc != o_exc:
        return "fail", f"exc mismatch: target={t_exc} oracle={o_exc}", executed
    if t_exc is None:
        try:
            if t_val != o_val:
                return "fail", f"val mismatch: target={t_val} oracle={o_val}", executed
        except Exception:
            return "fail", f"val mismatch: target={t_val} oracle={o_val}", executed
    return "pass", "ok", executed

def load_tests():
    import importlib.util
    spec = importlib.util.spec_from_file_location("target.tests", os.path.join(HERE, "target", "tests.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

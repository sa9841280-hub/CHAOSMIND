import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import importlib.util
for name in ("mathops", "pipeline"):
    spec = importlib.util.spec_from_file_location(f"target.{name}",
                                                 os.path.join(HERE, "target", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    sys.modules[f"target.{name}"] = m
    spec.loader.exec_module(m)
from target import mathops, pipeline

COMPONENTS = ["mathops::clamp", "mathops::lerp", "mathops::normalize",
              "mathops::safe_sqrt", "mathops::round_to", "pipeline::run_pipeline"]

FUNC_MAP = {
    "mathops::clamp": mathops.clamp,
    "mathops::lerp": mathops.lerp,
    "mathops::normalize": mathops.normalize,
    "mathops::safe_sqrt": mathops.safe_sqrt,
    "mathops::round_to": mathops.round_to,
    "pipeline::run_pipeline": pipeline.run_pipeline,
}

def ref_clamp(x, lo, hi):
    if x < lo: return lo
    if x > hi: return hi
    return x
def ref_lerp(a, b, t): return a + (b - a) * t
def ref_normalize(values):
    s = sum(values)
    if s == 0:
        raise ZeroDivisionError("sum is zero")
    return [v / s for v in values]
def ref_safe_sqrt(x):
    if x < 0:
        raise ValueError("negative")
    return x ** 0.5
def ref_round_to(x, n): return round(x, n)
def ref_run_pipeline(values):
    c = [ref_clamp(v, 0, 10) for v in values]
    n = ref_normalize(c)
    return [ref_safe_sqrt(v) for v in n]

ORACLES = {
    "mathops::clamp": ref_clamp,
    "mathops::lerp": ref_lerp,
    "mathops::normalize": ref_normalize,
    "mathops::safe_sqrt": ref_safe_sqrt,
    "mathops::round_to": ref_round_to,
    "pipeline::run_pipeline": ref_run_pipeline,
}

NUMS = [-5, -1, 0, 1, 5, 10]
LISTS = [[], [0, 0], [1, 2, 3], [-1, 0, 1], [0, 10], [5, 5, 5]]

def gen_candidates(strategy):
    cands = []
    if strategy == "random":
        import random
        random.seed(11)
        for _ in range(2000):
            comp = random.choice(COMPONENTS)
            if comp in ("mathops::normalize", "pipeline::run_pipeline"):
                lst = random.choice(LISTS + [[random.randint(-5,5) for _ in range(random.randint(0,5))]])
                cands.append((comp, (lst,)))
            elif comp == "mathops::clamp":
                cands.append((comp, (random.choice(NUMS), random.choice([0,1]), random.choice([5,10]))))
            elif comp == "mathops::round_to":
                cands.append((comp, (random.choice(NUMS), random.choice([0,1,2]))))
            else:
                a = random.choice(NUMS); b = random.choice(NUMS)
                if comp == "mathops::lerp":
                    cands.append((comp, (a, b, random.choice([0.0,0.5,1.0]))))
                else:
                    cands.append((comp, (a,)))
        return cands
    if strategy == "boundary":
        small = [-1, 0, 1]
        for comp in COMPONENTS:
            if comp in ("mathops::normalize", "pipeline::run_pipeline"):
                for lst in [[], [0], [0,0], [1,2]]:
                    cands.append((comp, (lst,)))
            elif comp == "mathops::clamp":
                for x in small:
                    for lo in [0]:
                        for hi in [0,1]:
                            cands.append((comp, (x, lo, hi)))
            elif comp == "mathops::round_to":
                for x in small:
                    for n in [0, 1]:
                        cands.append((comp, (x, n)))
            elif comp == "mathops::lerp":
                for a in small:
                    for t in [0.0, 1.0]:
                        cands.append((comp, (a, a+1, t)))
            else:
                for x in small:
                    cands.append((comp, (x,)))
        return cands
    # selected: boundary-value over NUMS
    for comp in COMPONENTS:
        if comp in ("mathops::normalize", "pipeline::run_pipeline"):
            for lst in LISTS:
                cands.append((comp, (list(lst),)))
        elif comp == "mathops::clamp":
            for x in NUMS:
                for lo in [0]:
                    for hi in [0, 5, 10]:
                        cands.append((comp, (x, lo, hi)))
        elif comp == "mathops::round_to":
            for x in NUMS:
                for n in [0, 1, 2]:
                    cands.append((comp, (float(x), n)))
        elif comp == "mathops::lerp":
            for a in NUMS:
                for b in NUMS:
                    for t in [0.0, 0.5, 1.0]:
                        cands.append((comp, (a, b, t)))
        else:
            for x in NUMS:
                cands.append((comp, (x,)))
    return cands

def run_one(comp, args):
    fn = FUNC_MAP[comp]; oracle = ORACLES[comp]
    executed = set()
    def tracer(frame, event, arg):
        if event == "call":
            name = frame.f_code.co_name
            mod = os.path.basename(frame.f_code.co_filename).replace(".py", "")
            # map file->module prefix
            if mod == "mathops" and f"mathops::{name}" in COMPONENTS:
                executed.add(f"mathops::{name}")
            if mod == "pipeline" and f"pipeline::{name}" in COMPONENTS:
                executed.add(f"pipeline::{name}")
        return tracer
    t_exc=None; t_val=None
    old=__import__("sys").gettrace(); __import__("sys").settrace(tracer)
    try:
        t_val = fn(*args)
    except Exception as e:
        t_exc = type(e).__name__
    __import__("sys").settrace(old)
    o_exc=None; o_val=None
    try:
        o_val = oracle(*args)
    except Exception as e:
        o_exc = type(e).__name__
    if t_exc != o_exc:
        return "fail", f"exc mismatch: target={t_exc} oracle={o_exc}", executed
    if t_exc is None:
        try:
            if t_val != o_val and abs(t_val-o_val)>1e-9:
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

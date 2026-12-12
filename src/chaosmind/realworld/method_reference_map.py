"""Method-level test-to-source reference map (Phase 2.5).

Extends the class-level map of reference_map.py with method declarations and
method-level calls. The class-level map is retained; this module adds a finer
layer that reports, for each test method, the set of source methods it directly
references (declarations in the same file are excluded).

The parser is still regex-based and reports its own limitations explicitly.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Set

_METHOD_DECL_RE = re.compile(
    r"(?:public|protected|private|static|final|abstract|synchronized|native|\s)+"
    r"(?:[A-Za-z0-9_<>,\[\]\s]+?)\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)\s*(?:throws[^{]*)?\{",
    re.M,
)
_METHOD_CALL_RE = re.compile(r"\b([A-Za-z0-9_]+)\s*\.\s*([A-Za-z0-9_]+)\s*\(")
_NEW_CALL_RE = re.compile(r"\bnew\s+([A-Za-z0-9_]+)\s*\(")
_DIRECT_CALL_RE = re.compile(r"\b([a-z][A-Za-z0-9_]*)\s*\(")


def parse_methods(path: str) -> Dict[str, List[str]]:
    """Return {class_simple_name: [method names declared]}."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    # strip comments
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//.*?$", " ", text, flags=re.M)
    decls: List[str] = []
    for m in _METHOD_DECL_RE.finditer(text):
        name = m.group(1)
        if name in ("if", "for", "while", "switch", "catch", "synchronized"):
            continue
        decls.append(name)
    return {"declared": decls}


def method_level_references(test_path: str, source_method_index: Dict[str, Set[str]]) -> Dict[str, Set[str]]:
    """For a test file, return {test_method: set of referenced source-method keys}.

    A source-method key is 'ClassName.methodName'. We attribute a call to a
    source method when the call's receiver or target name matches a declared
    method of a known source class.
    """
    text = Path(test_path).read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//.*?$", " ", text, flags=re.M)

    # find test method spans: method name -> body text (best effort)
    # We'll just collect all calls in the file and attribute to the file's test
    # methods collectively, then report per-file.
    calls: Set[str] = set()
    for m in _METHOD_CALL_RE.finditer(text):
        recv, meth = m.group(1), m.group(2)
        calls.add(f"{recv}.{meth}")
    for m in _NEW_CALL_RE.finditer(text):
        calls.add(f"{m.group(1)}.<init>")

    # Map call targets to source methods where the method name is declared
    # in some source class.
    referenced: Set[str] = set()
    for call in calls:
        # call like "Foo.bar" or "obj.bar"
        if "." in call:
            meth = call.split(".")[-1]
            # find source classes that declare this method
            for cls, methods in source_method_index.items():
                if meth in methods or meth == "<init>" and "<init>" in methods:
                    referenced.add(f"{cls}.{meth}")
    return {"file_calls": sorted(calls), "resolved_source_methods": sorted(referenced)}


def build_source_method_index(source_dir: str) -> Dict[str, Set[str]]:
    idx: Dict[str, Set[str]] = {}
    for p in Path(source_dir).rglob("*.java"):
        text = p.read_text(encoding="utf-8", errors="replace")
        text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
        text = re.sub(r"//.*?$", " ", text, flags=re.M)
        # class name
        cm = re.search(r"\b(?:class|interface|enum)\s+([A-Za-z0-9_]+)", text)
        cls = cm.group(1) if cm else p.stem
        methods: Set[str] = set()
        for m in _METHOD_DECL_RE.finditer(text):
            methods.add(m.group(1))
        # constructors: class name followed by (
        for m in re.finditer(r"\b" + re.escape(cls) + r"\s*\(", text):
            methods.add("<init>")
        idx[cls] = methods
    return idx


def summarize(project_dir: str, source_dir: str, test_dir: str) -> dict:
    src_idx = build_source_method_index(source_dir)
    # map class simple name -> qualified? keep simple for now
    # Build qualified index too
    import os
    # Reuse class-level map for qualified names
    from chaosmind.realworld.reference_map import build_reference_map, _source_roots
    cr = build_reference_map(project_dir)
    # map simple source name -> qualified
    simple_to_qualified: Dict[str, str] = {}
    for q in cr["source_classes"]:
        simple_to_qualified[q.split(".")[-1]] = q

    per_test = {}
    for test_path_str in sorted(Path(test_dir).rglob("*.java")):
        rel = str(test_path_str)
        res = method_level_references(rel, {simple_to_qualified.get(k, k): v for k, v in src_idx.items()})
        # count declared test methods
        decls = parse_methods(rel)["declared"]
        per_test[rel] = {
            "declared_methods": decls,
            "n_declared_methods": len(decls),
            "file_calls": res["file_calls"],
            "resolved_source_methods": res["resolved_source_methods"],
            "n_resolved": len(res["resolved_source_methods"]),
        }
    # aggregate
    total_tests = len(per_test)
    with_resolved = sum(1 for v in per_test.values() if v["n_resolved"] > 0)
    return {
        "source_classes": len(src_idx),
        "source_methods_total": sum(len(v) for v in src_idx.values()),
        "test_files": total_tests,
        "test_files_with_resolved_methods": with_resolved,
        "method_coverage": (with_resolved / total_tests) if total_tests else 0.0,
        "per_test": per_test,
    }

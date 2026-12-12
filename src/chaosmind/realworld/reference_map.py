"""Static test-to-source reference map for Defects4J projects.

The map is built only from source text: imports, package declarations, type
names, inheritance, nested classes and reflection calls. It never reads a bug
patch or a modified-class list, so it can be computed for evaluation bugs as
well as development bugs without leaking ground truth. Ground truth is only
used later, when measuring the map on development bugs.

The parser is deliberately lightweight (regular expressions). It is good enough
for the Java 1.4/5 code in Defects4J Lang and Time; it is not a full Java
front end and its limitations are reported explicitly.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Set, Tuple

# A simple type name: capitalized identifier, optionally with nested $ or generics stripped.
_TYPE_TOKEN = re.compile(r"\b([A-Z][A-Za-z0-9_]*)\b")

_PACKAGE_RE = re.compile(r"^\s*package\s+([A-Za-z0-9_.]+)\s*;", re.M)
_IMPORT_RE = re.compile(r"^\s*import\s+(static\s+)?([A-Za-z0-9_.]+|\*)\s*;", re.M)
_CLASS_RE = re.compile(
    r"(?:public|protected|private|abstract|final|static|\s)*\b(?:class|interface|enum)\s+([A-Za-z0-9_]+)"
    r"(?:\s*<[^>]*>)?\s*(?:extends\s+([A-Za-z0-9_.]+))?\s*(?:implements\s+([^{]*))?",
    re.M,
)
_WILDCARD_IMPORT_RE = re.compile(r"^\s*import\s+([A-Za-z0-9_.]+)\.\*\s*;", re.M)


@dataclass
class JavaUnit:
    path: str
    package: str
    simple_name: str
    qualified_name: str
    imports: List[str] = field(default_factory=list)
    wildcard_imports: List[str] = field(default_factory=list)
    static_imports: List[str] = field(default_factory=list)
    superclass: str = ""
    interfaces: List[str] = field(default_factory=list)
    referenced_types: Set[str] = field(default_factory=set)
    uses_reflection: bool = False
    is_test: bool = False


def _strip_comments(text: str) -> str:
    # Remove /* */ and // comments. Good enough for these codebases.
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//.*?$", " ", text, flags=re.M)
    return text


def parse_java(path: str) -> JavaUnit:
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    text = _strip_comments(raw)
    package = ""
    m = _PACKAGE_RE.search(text)
    if m:
        package = m.group(1)
    imports: List[str] = []
    wildcard: List[str] = []
    static_imp: List[str] = []
    for m in _IMPORT_RE.finditer(text):
        static = bool(m.group(1))
        name = m.group(2)
        if name.endswith(".*") or name == "*":
            # name already like pkg.* ; handle both
            if name == "*":
                pass
            wildcard.append(name)
        elif static:
            static_imp.append(name)
        else:
            imports.append(name)
    # class declaration
    cm = _CLASS_RE.search(text)
    simple = cm.group(1) if cm else Path(path).stem
    superclass = cm.group(2) or "" if cm else ""
    interfaces_raw = cm.group(3) or "" if cm else ""
    interfaces = [x.strip() for x in interfaces_raw.split(",") if x.strip()]
    # referenced types: all capitalized tokens, excluding the class itself and common JDK types we keep anyway
    refs = set(_TYPE_TOKEN.findall(text))
    refs.discard(simple)
    # reflection detection
    reflection = bool(re.search(r"Class\.forName|getDeclaredMethod|getMethod\s*\(|getDeclaredField|\.getClass\(\)", text))
    qualified = (package + "." + simple) if package else simple
    return JavaUnit(
        path=path,
        package=package,
        simple_name=simple,
        qualified_name=qualified,
        imports=imports,
        wildcard_imports=wildcard,
        static_imports=static_imp,
        superclass=superclass,
        interfaces=interfaces,
        referenced_types=refs,
        uses_reflection=reflection,
    )


def _source_roots(project_dir: str) -> Tuple[str, str]:
    root = Path(project_dir)
    # Defects4J Lang uses src/java and src/test; Time uses src/main/java and src/test/java
    candidates_src = ["src/java", "src/main/java", "source"]
    candidates_test = ["src/test", "src/test/java", "tests"]
    src_dir = None
    test_dir = None
    for c in candidates_src:
        p = root / c
        if p.is_dir():
            src_dir = str(p)
            break
    for c in candidates_test:
        p = root / c
        if p.is_dir():
            test_dir = str(p)
            break
    if src_dir is None:
        # fallback: any directory containing .java named src*
        for p in root.rglob("*.java"):
            if "test" not in str(p).lower():
                src_dir = str(p.parent)
                break
    if test_dir is None:
        for p in root.rglob("*.java"):
            if "test" in str(p).lower():
                test_dir = str(p.parent)
                break
    return src_dir or str(root), test_dir or str(root)


def _collect_java(directory: str) -> List[str]:
    out = []
    for p in Path(directory).rglob("*.java"):
        out.append(str(p))
    return sorted(out)


def _simple_from_qualified(name: str) -> str:
    return name.split(".")[-1]


def build_reference_map(project_dir: str) -> dict:
    src_dir, test_dir = _source_roots(project_dir)
    src_files = _collect_java(src_dir)
    test_files = _collect_java(test_dir)

    src_units: Dict[str, JavaUnit] = {}  # qualified -> unit
    src_by_simple: Dict[str, List[str]] = {}  # simple name -> [qualified]
    for f in src_files:
        u = parse_java(f)
        src_units[u.qualified_name] = u
        src_by_simple.setdefault(u.simple_name, []).append(u.qualified_name)

    test_units: List[JavaUnit] = [parse_java(f) for f in test_files]

    # index source classes by package for same-package resolution
    src_by_package: Dict[str, List[str]] = {}
    for q, u in src_units.items():
        src_by_package.setdefault(u.package, []).append(q)

    # map each test unit to candidate source qualified names
    mapping: Dict[str, dict] = {}
    for tu in test_units:
        candidates: Set[str] = set()
        ambiguous_refs: List[str] = []
        # 1. name-based: strip Test prefix/suffix
        base = tu.simple_name
        for strip in ("Test", "Tests"):
            if base.startswith(strip):
                base = base[len(strip):]
            if base.endswith(strip):
                base = base[: -len(strip)] if base != strip else base
        if base and base != tu.simple_name:
            for q in src_by_simple.get(base, []):
                candidates.add(q)
        # also handle FooTest -> Foo already covered; BarTest -> Bar
        # 2. single imports that resolve to a source class
        for imp in tu.imports:
            if imp in src_units:
                candidates.add(imp)
            else:
                # maybe simple name import? qualified usually
                simple = _simple_from_qualified(imp)
                if simple in src_by_simple and len(src_by_simple[simple]) == 1:
                    candidates.add(src_by_simple[simple][0])
                elif simple in src_by_simple and len(src_by_simple[simple]) > 1:
                    ambiguous_refs.append(imp)
        # 3. wildcard imports: resolve referenced type names against those packages
        for w in tu.wildcard_imports:
            pkg = w[:-2] if w.endswith(".*") else w
            # find source classes in that package whose simple name is referenced
            for q, su in src_units.items():
                if su.package == pkg and su.simple_name in tu.referenced_types:
                    candidates.add(q)
        # 4. same package: source classes in same package whose simple name referenced
        for q, su in src_units.items():
            if su.package == tu.package and su.package and su.simple_name in tu.referenced_types:
                candidates.add(q)
        # 5. superclass / interfaces if source
        for name in [tu.superclass] + tu.interfaces:
            if not name:
                continue
            simple = _simple_from_qualified(name)
            if name in src_units:
                candidates.add(name)
            elif simple in src_by_simple:
                if len(src_by_simple[simple]) == 1:
                    candidates.add(src_by_simple[simple][0])
                else:
                    ambiguous_refs.append(name)
        # 6. referenced types that are source classes (by simple name), if unambiguous
        for rt in tu.referenced_types:
            if rt in src_by_simple:
                qs = src_by_simple[rt]
                if len(qs) == 1:
                    candidates.add(qs[0])
                else:
                    ambiguous_refs.append(rt)

        # ambiguity: candidate that could map to multiple source classes with same simple name
        # (already tracked in ambiguous_refs)
        mapped = len(candidates) > 0
        mapping[tu.qualified_name] = {
            "test_class": tu.qualified_name,
            "simple": tu.simple_name,
            "package": tu.package,
            "candidates": sorted(candidates),
            "candidate_count": len(candidates),
            "ambiguous_refs": sorted(set(ambiguous_refs)),
            "uses_reflection": tu.uses_reflection,
            "mapped": mapped,
            "unmapped": not mapped,
        }

    # coverage stats
    total_tests = len(test_units)
    mapped_tests = sum(1 for v in mapping.values() if v["mapped"])
    unmapped_tests = [k for k, v in mapping.items() if v["unmapped"]]
    ambiguous = [k for k, v in mapping.items() if v["ambiguous_refs"]]

    return {
        "project_dir": project_dir,
        "source_root": src_dir,
        "test_root": test_dir,
        "n_source_classes": len(src_units),
        "n_test_classes": len(test_units),
        "mapped_tests": mapped_tests,
        "unmapped_tests": unmapped_tests,
        "ambiguous_tests": ambiguous,
        "mapping_coverage": (mapped_tests / total_tests) if total_tests else 0.0,
        "source_classes": sorted(src_units.keys()),
        "tests": mapping,
    }


def write_report(result: dict, out_path: str) -> None:
    lines = []
    lines.append("# Reference map report")
    lines.append("")
    lines.append(f"- Source classes: {result['n_source_classes']}")
    lines.append(f"- Test classes: {result['n_test_classes']}")
    lines.append(f"- Mapped tests: {result['mapped_tests']}")
    lines.append(f"- Unmapped tests: {len(result['unmapped_tests'])}")
    lines.append(f"- Tests with ambiguous refs: {len(result['ambiguous_tests'])}")
    lines.append(f"- Coverage: {result['mapping_coverage']:.3f}")
    lines.append("")
    lines.append("## Unmapped tests")
    for t in result["unmapped_tests"]:
        lines.append(f"- {t}")
    lines.append("")
    lines.append("## Ambiguous tests")
    for t in result["ambiguous_tests"]:
        lines.append(f"- {t}: {result['tests'][t]['ambiguous_refs']}")
    lines.append("")
    Path(out_path).write_text("\n".join(lines), encoding="utf-8")

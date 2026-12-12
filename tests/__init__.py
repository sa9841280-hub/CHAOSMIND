"""Test package.

The ``src`` layout means the package is not importable without an install or a
path entry. Adding the path here keeps ``python -m unittest discover -s tests -t .``
working on a clean checkout with no virtual environment.
"""

from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

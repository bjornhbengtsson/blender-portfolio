import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(LIBRARY), str(LIBRARY / "demo")]

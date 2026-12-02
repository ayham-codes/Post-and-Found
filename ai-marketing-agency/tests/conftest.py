import os, sys, tempfile
from pathlib import Path
os.environ["MARKETMIND_DB"] = str(Path(tempfile.mkdtemp()) / "test.db")
os.environ["MARKETMIND_DISABLE_LLM"] = "1"   # tests must be deterministic and offline
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

"""Restore the exact archived CSVs from the lossless gzip files."""
import gzip
import shutil
from pathlib import Path

for name in ("history.csv", "snapshot.csv"):
    target = Path(name)
    if not target.exists():
        with gzip.open(name + ".gz", "rb") as source, target.open("wb") as destination:
            shutil.copyfileobj(source, destination)
        print(f"Restored {name}")

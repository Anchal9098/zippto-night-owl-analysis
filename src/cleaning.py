import json
from pathlib import Path
import pandas as pd

raw = Path("data/raw")
print((raw / "README.md").read_text(encoding="utf-8"))
print((raw / "questions.md").read_text(encoding="utf-8"))
print(json.dumps(json.loads((raw / "cost_sheet.json").read_text(encoding="utf-8")), indent=2))
print(pd.read_csv(raw / "cost_rider_by_hour.csv").to_string(index=False))
print(pd.read_csv(raw / "stores.csv").to_string(index=False))
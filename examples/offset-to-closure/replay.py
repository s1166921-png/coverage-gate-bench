"""Four fictional traces demonstrate why an end candidate does not close a job."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from offset_coverage import evaluate_offset_trace

roster = dict(group="G1",snapshot="S1",ids=["A","B","C"])

def page(offset,rows):
    return dict(group="G1",snapshot="S1",offset=offset,total=3,rows=rows)

first = page(0,[["A","done"],["B","done"]])
cases = {
    "exact-done": [first,page(2,[["C","done"]])],
    "wrong-id": [first,page(2,[["X","done"]])],
    "open-child": [first,page(2,[["C","open"]])],
    "duplicate": [first,page(2,[["A","done"]])],
}

if __name__ == "__main__":
    for name,pages in cases.items():
        print(json.dumps(evaluate_offset_trace(
              dict(id=name,roster=roster,pages=pages,max_pages=3))))

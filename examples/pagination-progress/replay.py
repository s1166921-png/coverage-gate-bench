"""Offline demonstration: page cap alone vs page cap plus progress gate."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pagination_progress import check_page


# Each dictionary is a fictional provider: offset -> (reported total, IDs).
# A repeated request to the same offset receives the same response.
CASES = {
    "normal": {0: (5, ["A", "B"]), 2: (5, ["C", "D"]), 4: (5, ["E"])},
    "duplicate_page": {0: (5, ["A", "B"]), 2: (5, ["A", "B"]), 4: (5, ["E"])},
    "empty_page": {0: (5, ["A", "B"]), 2: (5, [])},
    "total_changed": {0: (5, ["A", "B"]), 2: (6, ["C", "D"]), 4: (6, ["E", "F"])},
}
BUDGET = 3


def cap_only(source):
    # Deliberately simple bounded baseline: count rows, including duplicates.
    offsets = []
    offset = 0
    for _ in range(BUDGET):
        offsets.append(offset)
        total, rows = source[offset]
        offset += len(rows)
        if offset >= total:
            return {"offsets": offsets, "state": "reported_total_reached"}
    return {"offsets": offsets, "state": "page_budget_exhausted"}


def guarded(source):
    offsets = []
    offset, seen, total_anchor = 0, (), None
    for read in range(BUDGET):
        offsets.append(offset)
        total, rows = source[offset]
        result = check_page(offset, seen, rows, total, total_anchor,
                            pages_remaining=BUDGET - read - 1)
        if result["state"] != "continue":
            return {"offsets": offsets, "state": result["state"],
                    "reason": result["reason"]}
        offset, seen, total_anchor = result["next_offset"], result["seen_ids"], result["total"]
    raise AssertionError("Guard must stop by the last allowed read")


if __name__ == "__main__":
    for case, source in CASES.items():
        print(json.dumps({"case": case, "cap_only": cap_only(source),
                          "guard": guarded(source)}))

#!/usr/bin/env python3
import json
import math
from fractions import Fraction
from pathlib import Path
import sys


def read(path):
    return json.loads(Path(path).read_text())


def differences(left, right, left_gain="gain", right_gain="gain"):
    fields = [("value", "value"), ("br_value", "br_value"), (left_gain, right_gain),
              ("nashconv", "nashconv")]
    return {key: max(abs(a - b) for a, b in zip(as_list(left[key]), as_list(right[other]), strict=True))
            for key, other in fields}


def as_list(value):
    return value if isinstance(value, list) else [value]


def compare(reference, generated, checked, saved_check=None):
    expected = read(reference)
    actual = read(generated)
    if actual != expected:
        raise SystemExit(f"{generated} differs from {reference}")
    result = read(checked)
    weight = float(Fraction(expected["root_weight"]).limit_denominator(60))
    weighted = {key: [x * weight for x in result[key]] for key in ("value", "br_value", "gain")}
    weighted["nashconv"] = result["nashconv"] * weight
    errors = differences(weighted, expected, right_gain="br_gain")
    print("weighted max absolute differences", json.dumps(errors))
    print("conditional max absolute differences including certificate rounding",
          json.dumps({key: error / weight for key, error in errors.items()}))
    if not all(error <= 1e-7 for error in errors.values()):
        raise SystemExit("weighted certificate mismatch")
    if saved_check:
        errors = differences(result, read(saved_check))
        print("max absolute differences from the saved independent check", json.dumps(errors))
        if not all(error <= 1e-7 for error in errors.values()):
            raise SystemExit("saved independent check mismatch")


def capacity(required, minimum=1024):
    return max(minimum, 1 << math.ceil(math.log2(required)))


def memory(deck, root):
    lines, *rows_by_seat = map(int, sys.stdin.read().split())
    cards = int(deck[1:])
    available_cards = cards - 1
    deals = math.prod(math.comb(available_cards - 2 * seat, 2) for seat in range(3))
    deal_bytes = 7 * capacity(deals, 1 << 16)
    profile_bytes = 56 * capacity(1.7 * lines + 16)
    br_slots = capacity(max(rows_by_seat) / 0.7, 1 << 20)
    br_bytes = 72 * (br_slots + br_slots // 2)  # Old and new maps can coexist during growth.
    estimate = deal_bytes + profile_bytes + br_bytes
    print(f"{deck} root {root}: {lines} CSV lines, {rows_by_seat} choice rows by seat, {deals} deals, "
          f"estimated upper bound {estimate / 2**30:.3f} GiB for the three main arrays")
    if estimate > 4_900_000_000:
        raise SystemExit("checker allocation estimate exceeds budget")
    meminfo = Path("/proc/meminfo").read_text().splitlines()
    available = next(int(row.split()[1]) * 1024 for row in meminfo if row.startswith("MemAvailable:"))
    if available < estimate:
        raise SystemExit("available memory below checker estimate")


def perturb(profile, reach_path, report):
    reach = dict((int(line), float(p)) for line, p in
                 (row.split() for row in Path(reach_path).read_text().splitlines()))
    lines = Path(profile).read_text().splitlines(keepends=True)
    candidates = ((reach.get(i, 0.0), i, row) for i, row in enumerate(lines, 1) if row.startswith("B,0,"))
    weight, i, row = max(candidates, key=lambda entry: (entry[0], -entry[1]))
    if weight <= 0:
        raise SystemExit("no reached seat 1 bid")
    fields = row.rstrip("\n").split(",")
    old = list(map(float, fields[12:15]))
    bid = min(range(3), key=old.__getitem__)
    new = [int(x == bid) for x in range(3)]
    fields[12:15] = map(str, new)
    lines[i - 1] = ",".join(fields) + "\n"
    Path(profile).write_text("".join(lines))
    entry = {"line": i, "upcard_type": int(fields[2]), "hand_types": list(map(int, fields[4:6])),
             "reach": weight, "old_bid_probabilities": old, "new_bid_probabilities": new}
    Path(report).write_text(json.dumps(entry) + "\n")
    print(entry)


def difference(original, perturbed):
    base, changed = read(original), read(perturbed)
    values = [b - a for a, b in zip(base["value"], changed["value"], strict=True)]
    nashconv = changed["nashconv"] - base["nashconv"]
    print(f"one changed bid row: value deltas {values}, NashConv delta {nashconv:.12g}")
    if not abs(values[0]) > 1e-7:
        raise SystemExit("negative control did not change seat 1 value")


if __name__ == "__main__":
    commands = {"compare": compare, "memory": memory, "perturb": perturb, "difference": difference}
    commands[sys.argv[1]](*sys.argv[2:])

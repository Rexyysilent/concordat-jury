"""Restore the MATH500 input table from the pinned public reproduction audit."""

import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen


REVISION = "7d4ba4179288953b3b5c7f333a83a3557de5b3f3"
SOURCE = f"https://raw.githubusercontent.com/clarachen07/limit-of-rlvr-reproduction/{REVISION}/audit/results.json"
SOURCE_SHA256 = "527c5a7dfdb0b411110239b875971ec9be0b434d48a2fba7070081adfb34627e"
TABLE_SHA256 = "59a955070030a9de8b402572c3599510da897de071e832990733a436efe543c1"


def main():
    with urlopen(SOURCE, timeout=60) as response:
        raw = response.read()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("The upstream audit failed its SHA-256 check.")

    models = json.loads(raw)["models"]
    base = models["base"]["per_problem"]
    rl = models["simplerl"]["per_problem"]
    table = io.StringIO(newline="")
    writer = csv.writer(table)
    writer.writerow(["problem_id", "base_correct", "simplerl_correct"])
    for problem_id in sorted(base, key=int):
        writer.writerow([problem_id, base[problem_id]["correct"], rl[problem_id]["correct"]])

    data = table.getvalue().encode("utf-8")
    if hashlib.sha256(data).hexdigest() != TABLE_SHA256:
        raise ValueError("The reconstructed table differs from the research input.")
    output = Path(__file__).with_name("counts.csv")
    output.write_bytes(data)
    print(f"Restored {len(base)} paired questions to {output.name}. SHA-256 {TABLE_SHA256}")


if __name__ == "__main__":
    main()

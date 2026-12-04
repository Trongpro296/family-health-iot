"""Compare fixed PPG methods offline using a local raw JSON export.

No network access, database writes, raw edits, or changes to the running app.
Output defaults to the ignored local data/ directory because it may contain
personal sensor results.
"""
import argparse
from datetime import datetime
import json
from pathlib import Path

from frames import frames
from physiology import analyze
from ppg_reference import compare_reference


def comparison(packets):
    session_ids = {row["data"]["session_id"] for row in packets}
    device_ids = {row["data"]["device_id"] for row in packets}
    if len(session_ids) != 1 or len(device_ids) != 1:
        raise ValueError("Use exactly one device/session per comparison")
    # Normalize exported timestamps without mutating the input records.
    normalized = []
    for packet in packets:
        row = dict(packet)
        if isinstance(row.get("ts"), str):
            row["ts"] = datetime.fromisoformat(row["ts"].replace("Z", "+00:00"))
        normalized.append(row)
    samples, temperatures, info = frames(normalized)
    baseline = analyze(samples, temperatures, {**info, "analysis_mode": "legacy"}, quality_profile="strict")
    reference = compare_reference(samples, info)
    return {"session_id": next(iter(session_ids)), "device_id": next(iter(device_ids)),
            "sample_count": info["count"], "complete": info["complete"],
            "sampling_rate_hz": info["rate"],
            "baseline": {k: v for k, v in baseline.items() if k != "curve"},
            "reference": reference,
            "interpretation": "Method agreement is not ground truth or clinical validation."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Single-session raw JSON export")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).parent / "data/ppg-diagnostics/reference-comparison.json")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("Output must differ from the raw input file")
    packets = json.loads(args.input.read_text(encoding="utf-8-sig"))
    result = comparison(packets)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    # Keep physiological values in the local report, not routine terminal logs.
    print(json.dumps({"report": str(args.output.resolve()), "complete": result["complete"],
                      "baseline_accepted": result["baseline"]["bpm_valid"],
                      "reference_technical_accepted": result["reference"]["technical_accepted"],
                      "reference_reasons": result["reference"]["reasons"],
                      "clinical_validated": False}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()

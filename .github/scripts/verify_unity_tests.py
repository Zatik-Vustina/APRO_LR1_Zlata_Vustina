from pathlib import Path
import argparse
import xml.etree.ElementTree as ET

CASES = {
    "EditMode_PlayerTag_IsCorrect",
    "PlayMode_PlayerTakesDamage_HealthDecreases",
    "PlayMode_Variant3_Die_SetsHealthToZero",
}

def main():
    parser = argparse.ArgumentParser(description="Require passing Unity test evidence before WebGL compilation.")
    parser.add_argument("artifacts", type=Path)
    results = {}
    for path in sorted(parser.parse_args().artifacts.rglob("*.xml")):
        report = ET.parse(path).getroot()
        if report.tag != "test-run":
            continue
        if report.get("result") != "Passed":
            raise SystemExit(f"Unity test run did not pass: {path.name}")
        for case in report.iter("test-case"):
            name = case.get("name")
            if name in CASES:
                if case.get("result") != "Passed":
                    raise SystemExit(f"Unity test did not pass: {name}")
                results[name] = path.name
    missing = CASES.difference(results)
    if missing:
        raise SystemExit("Missing Unity test evidence: " + ", ".join(sorted(missing)))
    for name, filename in sorted(results.items()):
        print(f"{name}: Passed ({filename})")

if __name__ == "__main__":
    main()

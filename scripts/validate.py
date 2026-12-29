#!/usr/bin/env python3
"""Zero-dependency integrity validator for cable-engineering-tables."""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load_json(name: str) -> dict:
    with (DATA / name).open(encoding="utf-8") as f:
        return json.load(f)


def load_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check_awg() -> None:
    j = load_json("awg-to-mm2.json")
    c = load_csv("awg-to-mm2.csv")
    rows = j["rows"]
    assert len(rows) == 44, f"Expected 44 AWG rows (4/0..40), got {len(rows)}"
    assert len(rows) == len(c), "AWG JSON/CSV row mismatch"

    prev_area = float("inf")
    for jr, cr in zip(rows, c):
        assert jr["awg"] == cr["awg"], f"AWG label mismatch: {jr['awg']} vs {cr['awg']}"
        n = jr["gauge_number"]
        d_expected = 0.127 * (92.0 ** ((36 - n) / 39.0))
        area_expected = math.pi * (d_expected ** 2) / 4.0
        assert abs(jr["diameter_mm"] - d_expected) < 0.002, f"AWG {jr['awg']} diameter off"
        assert abs(jr["cross_section_mm2"] - area_expected) < 0.02, f"AWG {jr['awg']} area off"
        assert jr["cross_section_mm2"] < prev_area, f"AWG not monotonically decreasing at {jr['awg']}"
        prev_area = jr["cross_section_mm2"]


def check_iec60228() -> None:
    j = load_json("iec60228-copper-conductors.json")
    c = load_csv("iec60228-copper-conductors.csv")
    rows = j["rows"]
    assert len(rows) == 15, f"Expected 15 IEC 60228 rows, got {len(rows)}"
    assert len(rows) == len(c), "IEC 60228 JSON/CSV row mismatch"

    prev_size = 0.0
    prev_r = float("inf")
    for jr, cr in zip(rows, c):
        sz = float(jr["cross_section_mm2"])
        assert sz == float(cr["cross_section_mm2"]), f"Size mismatch at {sz}"
        assert sz > prev_size, f"IEC 60228 sizes not sorted ascending at {sz}"
        r12 = float(jr["max_dc_resistance_20c_ohm_per_km"]["class_1_2_plain_copper"])
        assert r12 < prev_r, f"IEC 60228 resistance not decreasing at {sz}"
        expected_mass = round(sz * 8.89, 2)
        assert abs(jr["nominal_copper_mass_kg_per_km"] - expected_mass) <= 0.02, f"Mass off at {sz}"
        prev_size = sz
        prev_r = r12


def check_iec61169() -> None:
    j = load_json("iec61169-rf-connector-parts.json")
    c = load_csv("iec61169-rf-connector-parts.csv")
    rows = j["sectional_specifications"]
    assert len(rows) >= 50, f"Expected >=50 IEC 61169 rows, got {len(rows)}"
    assert len(rows) == len(c), "IEC 61169 JSON/CSV row mismatch"
    seen = set()
    for jr, cr in zip(rows, c):
        assert jr["part"] == cr["part"], f"IEC 61169 part mismatch: {jr['part']}"
        assert jr["part"] not in seen, f"Duplicate IEC 61169 part: {jr['part']}"
        seen.add(jr["part"])


def check_waveguides() -> None:
    j = load_json("waveguide-bands-wr.json")
    c = load_csv("waveguide-bands-wr.csv")
    rows = j["rows"]
    assert len(rows) == 18, f"Expected 18 WR rows, got {len(rows)}"
    assert len(rows) == len(c), "Waveguide JSON/CSV row mismatch"

    prev_a = float("inf")
    c_mm_ghz = 299.792458  # speed of light in mm * GHz
    for jr, cr in zip(rows, c):
        assert jr["wr_size"] == cr["wr_size"], f"WR size mismatch: {jr['wr_size']}"
        a = jr["inside_width_mm"]
        b = jr["inside_height_mm"]
        assert a > b > 0, f"Invalid dimensions for {jr['wr_size']}"
        assert a < prev_a, f"Waveguides not descending in size at {jr['wr_size']}"
        fc_expected = c_mm_ghz / (2.0 * a)
        assert abs(jr["te10_cutoff_ghz"] - fc_expected) < 0.08, (
            f"TE10 cutoff mismatch for {jr['wr_size']}: {jr['te10_cutoff_ghz']} vs {fc_expected:.2f}"
        )
        assert jr["recommended_band_ghz"]["min"] > jr["te10_cutoff_ghz"]
        assert jr["recommended_band_ghz"]["max"] > jr["recommended_band_ghz"]["min"]
        prev_a = a


def check_thermocouple() -> None:
    j = load_json("thermocouple-color-codes.json")
    c = load_csv("thermocouple-color-codes.csv")
    rows = j["rows"]
    assert len(rows) == len(c), "Thermocouple JSON/CSV row mismatch"
    standards = {r["standard"] for r in rows}
    assert len(standards) == 7, f"Expected 7 colour standards, got {len(standards)}"
    for jr, cr in zip(rows, c):
        assert jr["standard"] == cr["standard"] and jr["thermocouple_type"] == cr["thermocouple_type"]


def main() -> int:
    checks = [
        ("awg-to-mm2", check_awg),
        ("iec60228-copper-conductors", check_iec60228),
        ("iec61169-rf-connector-parts", check_iec61169),
        ("waveguide-bands-wr", check_waveguides),
        ("thermocouple-color-codes", check_thermocouple),
    ]
    for name, fn in checks:
        fn()
        print(f"OK  {name}")
    print(f"All {len(checks)} datasets passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

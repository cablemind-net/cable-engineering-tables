# cable-engineering-tables

[![Validate Datasets](https://github.com/cablemind-net/cable-engineering-tables/actions/workflows/validate.yml/badge.svg)](https://github.com/cablemind-net/cable-engineering-tables/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Machine-readable JSON and CSV engineering reference datasets for electrical wire, power/control cables, RF/microwave connectors, rectangular waveguides, and thermocouple compensating cables — maintained by [CABLEMIND](https://cablemind.net/).

## Datasets Included

| Dataset (JSON + CSV) | Rows | Scope | Related Online Reference |
|---|---:|---|---|
| `data/awg-to-mm2.{json,csv}` | 44 | **AWG 4/0 to 40 AWG** solid conductor diameter (mm), cross-sectional area (mm²), geometric copper mass (kg/km), and annealed copper 20 °C DC resistance (Ω/km) per ASTM B258 | [AWG to mm² Guide](https://cablemind.net/guides/awg-to-mm2/) |
| `data/iec61169-rf-connector-parts.{json,csv}` | 51 | **IEC 61169** sectional specifications by connector series (SMA, N, TNC, BNC, 2.92 mm, 3.5 mm, SMP, BMA, SSMA, 4.3-10, etc.), impedance, coupling, stated frequency, and latest edition year | [IEC 61169 Directory](https://cablemind.net/standards/iec-61169/) |
| `data/iec60228-copper-conductors.{json,csv}` | 15 | **IEC 60228** nominal cross-sections (1.5–240 mm²) with maximum 20 °C DC resistance for Classes 1/2 and Class 5 (plain & tinned) and nominal geometric copper mass | [LME Copper Calculator](https://cablemind.net/select/#copper) |
| `data/waveguide-bands-wr.{json,csv}` | 18 | **Rectangular waveguides WR-284 to WR-10** with IEC 60153-2 R-number, inside dimensions (mm), TE10 cutoff frequency (GHz), recommended band (GHz), and common band letter | [Waveguide-to-Coax Guide](https://cablemind.net/guides/how-to-choose-waveguide-to-coax-adapters/) |
| `data/thermocouple-color-codes.{json,csv}` | 43 | **7 thermocouple cable colour systems** (IEC 60584-3, ANSI MC96.1, GB/T 4989, JIS C 1610 Class 2, DIN 43714, BS 1843, pre-1993 NF) for types K, J, T, E, N, R/S and B | [Thermocouple Colour Code Guide](https://cablemind.net/guides/thermocouple-compensating-cable-colour-code/) |

## Quick Usage

### Python

```python
import json

with open("data/iec60228-copper-conductors.json", encoding="utf-8") as f:
    table = json.load(f)

row_16 = next(r for r in table["rows"] if r["cross_section_mm2"] == 16)
cores = 3
lme_usd_per_tonne = 12200
copper_floor_usd_per_m = (row_16["nominal_copper_mass_kg_per_km"] * cores / 1000) * (lme_usd_per_tonne / 1000)
print(f"3×16 mm² pure copper floor: USD {copper_floor_usd_per_m:.2f}/m")
```

### JavaScript / Node.js

```js
import { readFileSync } from "node:fs";

const parts = JSON.parse(readFileSync("data/iec61169-rf-connector-parts.json", "utf8"));
const sma = parts.sectional_specifications.find((p) => p.connector_series === "SMA");
console.log(sma); // { part: 'IEC 61169-15', connector_series: 'SMA', ... }
```

## Validation

Every dataset is checked for JSON/CSV parity, numeric monotonicity, and physical formula consistency via a zero-dependency script:

```bash
python3 scripts/validate.py
```

## Sources & Limits

- These files summarize publicly documented engineering reference values and standard catalogue metadata for quick lookup and software tooling.
- They are **not** a substitute for published standards. For formal design, type testing, or procurement contracts, obtain current official editions from the publishing bodies ([IEC Webstore](https://webstore.iec.ch), [ASTM](https://www.astm.org), [ISA/ANSI](https://www.isa.org)).
- Geometric copper mass is calculated as `cross_section_mm2 × 8.89` (kg/km for a single solid conductor at 8.89 g/cm³ copper density); actual cable copper weight varies slightly with stranding lay-up and tinning.
- Corrections are welcome: please open a GitHub issue citing the relevant standard clause and edition year.

## License

MIT. See [LICENSE](LICENSE).

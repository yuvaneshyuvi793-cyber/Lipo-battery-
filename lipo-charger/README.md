# Single-Cell LiPo CC-CV Charger Simulation

> **College Project** — Constant-Current / Constant-Voltage (CC-CV) charger
> for a single-cell Lithium Polymer (LiPo) battery (4.2 V max, 3.0 V cut-off).

---

## Project Structure

```
lipo-charger/
├── README.md               ← You are here
├── arduino/
│   └── cc_cv_charger.ino   ← Arduino firmware (CC-CV state machine)
├── spice/                  ← LTspice / ngspice simulation netlists
├── scripts/                ← Python helper scripts (plotting, data analysis)
└── results/                ← Simulation outputs, plots, screenshots
```

---

## How CC-CV Charging Works

| Phase | Condition | Action |
|-------|-----------|--------|
| **CC** (Constant Current) | V_batt < 4.2 V | Charge at fixed current (e.g. 1 A) |
| **CV** (Constant Voltage) | V_batt ≥ 4.2 V | Hold at 4.2 V; current tapers |
| **Done** | I < 10% of I_max | Charging complete |

```
 Current (A)          Voltage (V)
 ──────────                        4.2 ──────────────────────
   I_max │███████████▓▓▓▓▒▒▒░░                              │
         │           CC → CV transition                      │
         └───────────────────────────────► time (h)
```

---

## Hardware / Simulation Parameters

| Parameter | Value |
|-----------|-------|
| Cell chemistry | LiPo (1S) |
| Max charge voltage | **4.2 V** |
| Charge current (CC) | 1.0 A (1C) |
| Termination current | 50 mA (0.05C) |
| Nominal capacity | 1000 mAh |
| Cut-off voltage | 3.0 V |

---

## Getting Started

### Arduino Firmware
Open `arduino/cc_cv_charger.ino` in the Arduino IDE and upload to your board.

### SPICE Simulation
1. Install [LTspice](https://www.analog.com/en/design-center/design-tools-and-calculators/ltspice-simulator.html) or ngspice.
2. Open the netlist from `spice/`.
3. Run transient simulation and export waveforms to `results/`.

### Python Scripts
```bash
pip install matplotlib numpy pandas
python scripts/<script_name>.py
```

---

## Author
Yuvanesh · College Project · 2026

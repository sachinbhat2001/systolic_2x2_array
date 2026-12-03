# `systolic_2x2_array` — RTL-to-GDSII Flow for a 2x2 INT8 Systolic Array (`sky130A`)

Repository for `systolic_2x2`, a 2x2 output-stationary INT8 systolic array (`rtl/mac_pe.v` and `rtl/systolic_2x2.v`) taken through RTL-to-GDSII physical design on the **SkyWater 130 nm (`sky130A`)** PDK using **LibreLane v2.4.13** in Docker on macOS, with layout and cell inspection in **KLayout**.

Frequency-specific runs, KLayout screenshots, and detailed timing/signoff notes are kept on dedicated benchmark branches so `main` stays a clean overview and index.

---

## Benchmark Branches & Trade-Off Summary

| Branch | Target Clock | Period | Key Timing & Synthesis/PnR Behavior | Branch Assets |
| :--- | :--- | :--- | :--- | :--- |
| `bench/systolic-2x2-50mhz` | **50 MHz** | `20.0 ns` | Baseline timing met; `sky130_fd_sc_hd__mux2_1` present in netlist | Branch `README.md`, `screenshots/`, `pd/runs/RUN_50MHZ/` |
| `bench/systolic-2x2-100mhz` | **100 MHz** | `10.0 ns` | Setup violation (`WNS: -2.70 ns`, `TNS: -21.13 ns`), hold met (`+0.37 ns`), `4,462` instances, `~4.97 mW` power, signoff DRC/LVS/Antenna passed, and cell upsizing/restructuring where `sky130_fd_sc_hd__mux2_1` drops out | Branch `README.md`, `screenshots/`, `pd/runs/RUN_100MHZ/` |

---

## Repository Structure

```text
systolic_2x2_array/
├── README.md                  # Repository overview and branch map (on main)
├── rtl/
│   ├── mac_pe.v               # MAC processing element RTL
│   └── systolic_2x2.v         # Top-level 2x2 systolic array RTL
├── pd/
│   ├── config.json            # Base / 50 MHz LibreLane config
│   ├── config_100mhz.json     # 100 MHz LibreLane config
│   ├── constraints.sdc        # SDC timing constraints
│   └── runs/                  # Branch-specific runs (RUN_50MHZ / RUN_100MHZ)
├── screenshots/               # Branch-specific KLayout PNGs on benchmark branches
└── sandbox/                   # Scratch and experimental work
```

---

## Quickstart & Environment Notes

### Prerequisites
- **Docker Desktop** on macOS with `ghcr.io/librelane/librelane:2.4.13` available locally (avoids local macOS Tcl/Tk environment mismatches).
- **Sky130A PDK** installed under `$HOME/.ciel/sky130A` and mounted into Docker via `PDK_ROOT=/ciel`.
- **KLayout** on macOS with `sky130A` `.lyp` layer properties loaded from `$HOME/.ciel/sky130A/libs.tech/klayout`.

### Reproducing a Frequency Benchmark
Clone the repo and check out the branch for the frequency you want to inspect or reproduce:

```bash
git clone <YOUR_REPO_URL> systolic_2x2_array
cd systolic_2x2_array

# 50 MHz (20.0 ns)
git checkout bench/systolic-2x2-50mhz

# 100 MHz (10.0 ns)
git checkout bench/systolic-2x2-100mhz
```
# `systolic_2x2` RTL-to-GDSII Flow — 100 MHz (`10 ns`) Benchmark (`sky130A`)

End-to-end RTL-to-GDSII physical design benchmark for the `systolic_2x2` systolic array targeting **100 MHz (10 ns clock period)** on the **SkyWater 130 nm (`sky130A`)** PDK using **LibreLane v2.4.13** inside Docker on macOS on branch `bench/systolic-2x2-100mhz`, paired with **KLayout** visual layout and cell inspection.

## Where to Place This File & Your Artifacts

Place this file at the **repository root** as `README.md` on the `bench/systolic-2x2-100mhz` branch, and store your 100 MHz PNG captures in `screenshots/` right at the root so relative image paths resolve cleanly on this branch:

```text
systolic_2x2_array/
├── README.md                                       # Save this file here on bench/systolic-2x2-100mhz
├── screenshots/
│   ├── 01_klayout_full_100mhz.png
│   ├── 01_klayout_full_100MHz_01.png
│   ├── 03_dfxtp_1_cell_100MHz.png
│   ├── 04_inv_2_cell_100MHz.png
│   ├── sky130_fd_sc_hd__ai22oi_2_100MHz.png
│   └── sky130_fd_sc_hd__clkinv_2_100MHz.png
└── pd/
    ├── config_100mhz.json
    └── runs/
        └── RUN_100MHZ/
            ├── docker_op.txt
            └── final/
                ├── gds/systolic_2x2.gds
                ├── nl/systolic_2x2.nl.v
                └── metrics.json
```

## Prerequisites

1. **Docker Desktop** installed and running on macOS with `ghcr.io/librelane/librelane:2.4.13` cached locally (avoids local macOS Tcl/Tk environment mismatches).
2. **Sky130A PDK** installed locally under `$HOME/.ciel/sky130A` and mounted into the Docker container via `PDK_ROOT=/ciel`.
3. **KLayout** installed on macOS with `sky130A` `.lyp` layer properties configured so layers render with named signals (`prBoundary`, `nwell.drawing`, `diff.drawing`, `poly.drawing`, etc.) instead of raw layer numbers.
4. **Git** with access to the `bench/systolic-2x2-100mhz` branch.

## Step-by-Step Execution (Clone to Final GDSII)

### 1. Clone the Repository and Checkout `bench/systolic-2x2-100mhz`

```bash
git clone <YOUR_REPO_URL> systolic_2x2_array
cd systolic_2x2_array
git checkout bench/systolic-2x2-100mhz
```

### 2. Verify Docker Image and Sky130A PDK Availability

```bash
docker images ghcr.io/librelane/librelane:2.4.13
ls -d "$HOME/.ciel/sky130A"
```

### 3. Configure 100 MHz (`10.0 ns`) Clock Constraint

Verify that `pd/config_100mhz.json` sets `"PDK": "sky130A"` and `"CLOCK_PERIOD": 10.0` (10 ns for 100 MHz):

```json
{
  "DESIGN_NAME": "systolic_2x2",
  "PDK": "sky130A",
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 10.0
}
```

### 4. Run the Full RTL-to-GDSII Flow in Docker (`RUN_100MHZ`)

Execute all stages of LibreLane inside `ghcr.io/librelane/librelane:2.4.13` with the repository and `$HOME/.ciel` mounted, saving the full log to `docker_op.txt`:

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd
mkdir -p runs/RUN_100MHZ

docker run --rm \
  -v "$(pwd)/..:/work" \
  -v "$HOME/.ciel:/ciel" \
  -e PDK_ROOT=/ciel \
  -w /work/pd \
  ghcr.io/librelane/librelane:2.4.13 \
  bash -c 'librelane --pdk sky130A --run-tag RUN_100MHZ config_100mhz.json 2>&1 | tee runs/RUN_100MHZ/docker_op.txt'
```

### 5. Verify Metrics, Final GDSII, Netlist & Signoff Checks

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd

ls -lh runs/RUN_100MHZ/final/gds/ runs/RUN_100MHZ/final/nl/
cat runs/RUN_100MHZ/final/metrics.json
grep -iE "error|violation|wns|tns|drc|lvs|antenna" runs/RUN_100MHZ/docker_op.txt | tail -n 30
```

Check multiplexer cells in the 100 MHz netlist (confirming `sky130_fd_sc_hd__mux2_1` is absent after timing-driven upsizing/restructuring):

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd
grep -oE '\b(sky130_fd_sc_hd__mux[a-zA-Z0-9_]+)\b' runs/RUN_100MHZ/final/nl/*.v | sort | uniq -c
```

## KLayout Visualization & Screenshot Workflow

1. **Load Sky130A Layer Properties (`.lyp`):** Load the `sky130A` `.lyp` file from `$HOME/.ciel/sky130A/libs.tech/klayout` so layers display by name. To change a layer color permanently, double-click its color swatch in the **Layers** panel (the small arrow buttons above the panel step visibility/hierarchy rather than cycling colors permanently).
2. **Open the 100 MHz GDS in KLayout:**

```bash
open -a KLayout /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd/runs/RUN_100MHZ/final/gds/systolic_2x2.gds
```

3. **Capture Matching Views:** Select `systolic_2x2` in the left **Cells** panel, set hierarchy levels (`0` to `2` or `*`), press `F2` (Zoom Fit) for full-die framing, and capture leaf/logic cell views into `screenshots/`.

## 100 MHz Benchmark Summary & Design Analysis vs. 50 MHz

| Metric / Observation | 50 MHz (`20.0 ns`) | 100 MHz (`10.0 ns`) | Physical Design Notes |
| :--- | :--- | :--- | :--- |
| Flow Completion | Completed | 78/78 stages passed | DRC, LVS, and Antenna checks passed at 100 MHz |
| Setup Slack (WNS / TNS) | Positive / Met | `-2.70 ns` / `-21.13 ns` | Setup violation when period tightens from `20.0 ns` to `10.0 ns` |
| Hold Slack (WNS) | Met | `+0.37 ns` | Hold timing remains positive at 100 MHz |
| Total Instances | Baseline | `4,462` | Post-PnR cell count at 100 MHz |
| Total Power | Lower baseline | `~4.97 mW` | Higher switching/dynamic power at 100 MHz |
| `sky130_fd_sc_hd__mux2_1` | Present | Absent | Upsized or restructured into stronger/compound cells under timing optimization |

## 100 MHz Visual Layout & Cell Captures

| View | Screenshot | Notes |
| :--- | :--- | :--- |
| Full Layout (1) | ![100 MHz Full Layout](screenshots/01_klayout_full_100mhz.png) | Full `systolic_2x2` floorplan/die view at 100 MHz (`10 ns`) |
| Full Layout (2) | ![100 MHz Full Layout Alt](screenshots/01_klayout_full_100MHz_01.png) | Secondary full-die layout capture at 100 MHz |
| Flip-Flop Cell | ![100 MHz Flip-Flop](screenshots/03_dfxtp_1_cell_100MHz.png) | Sequential flip-flop (`dfxtp_1`) view in `sky130_fd_sc_hd` at 100 MHz |
| Inverter Cell | ![100 MHz Inverter](screenshots/04_inv_2_cell_100MHz.png) | Inverter cell (`inv_2`) view in `sky130_fd_sc_hd` at 100 MHz |
| Compound AOI Cell | ![100 MHz AI22OI_2](screenshots/sky130_fd_sc_hd__ai22oi_2_100MHz.png) | Compound `ai22oi_2` standard cell at 100 MHz |
| Clock Inverter Cell | ![100 MHz CLKINv_2](screenshots/sky130_fd_sc_hd__clkinv_2_100MHz.png) | Clock inverter cell (`clkinv_2`) at 100 MHz |

## Commit & Push Workflow (`bench/systolic-2x2-100mhz`)

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array
git checkout bench/systolic-2x2-100mhz
mkdir -p screenshots
# Place this file at ./README.md and copy your 100 MHz PNGs into screenshots/
git add README.md screenshots/ pd/runs/RUN_100MHZ/
git status
git commit -m "Update 100 MHz README screenshot filenames"
git push -u origin bench/systolic-2x2-100mhz
```
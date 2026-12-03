# `systolic_2x2` RTL-to-GDSII Flow — 50 MHz (`20 ns`) Baseline (`sky130A`)

End-to-end RTL-to-GDSII physical design flow for the `systolic_2x2` systolic array targeting **50 MHz (20 ns clock period)** on the **SkyWater 130 nm (`sky130A`)** PDK using **LibreLane v2.4.13** inside Docker on macOS, paired with **KLayout** visual layout and leaf-cell inspection.

## Where to Place This File & Your Artifacts

Place this file at the **repository root** as `README.md` on your **50 MHz branch**, and keep your 50 MHz PNG captures in `screenshots/` right at the root so all relative image links work directly on GitHub and locally:

```text
systolic_2x2_array/
├── README.md                               # Save this file here on the 50 MHz branch
├── screenshots/
│   ├── 01_klayout_full_50mhz.png
│   ├── 01_klayout_full_50mhz_01.png
│   ├── 03_dfxtp_1_cell.png
│   ├── 04_inv_2_cell.png
│   ├── sky130_fd_sc_hd__clkinv_1.png
│   └── sky130_fd_sc_hd__mux2_1.png
└── pd/
    ├── config.json
    ├── results/
    │   └── 50mhz_final/
    │       ├── gds/systolic_2x2.gds
    │       └── nl/systolic_2x2.nl.v
    └── runs/
        └── RUN_50MHZ/
            ├── docker_op_50mhz.txt
            └── final/
                ├── gds/systolic_2x2.gds
                └── nl/systolic_2x2.nl.v
```

## Prerequisites

1. **Docker Desktop** installed and running on macOS with `ghcr.io/librelane/librelane:2.4.13` cached locally (avoids local macOS Tcl/Tk environment mismatches).
2. **Sky130A PDK** installed locally under `$HOME/.ciel/sky130A` and mounted into the Docker container via `PDK_ROOT=/ciel`.
3. **KLayout** installed on macOS with `sky130A` `.lyp` layer properties configured so layers render with named signals (`prBoundary`, `nwell.drawing`, `diff.drawing`, `poly.drawing`, etc.) instead of raw layer numbers.
4. **Git** configured for your repository and 50 MHz branch.

## Step-by-Step Execution (Clone to Final GDSII)

### 1. Clone the Repository and Checkout the 50 MHz Branch

```bash
git clone <YOUR_REPO_URL> systolic_2x2_array
cd systolic_2x2_array
git checkout <YOUR_50MHZ_BRANCH>
```

### 2. Verify Docker Image and Sky130A PDK Availability

```bash
docker images ghcr.io/librelane/librelane:2.4.13
ls -d "$HOME/.ciel/sky130A"
```

### 3. Verify 50 MHz (`20.0 ns`) Clock Constraint

Confirm that your LibreLane configuration (`pd/config.json`) sets `"PDK": "sky130A"` and `"CLOCK_PERIOD": 20.0` (20 ns for 50 MHz):

```json
{
  "DESIGN_NAME": "systolic_2x2",
  "PDK": "sky130A",
  "CLOCK_PORT": "clk",
  "CLOCK_PERIOD": 20.0
}
```

### 4. Run the Full RTL-to-GDSII Flow in Docker (`RUN_50MHZ`)

Execute LibreLane inside `ghcr.io/librelane/librelane:2.4.13` with the repository and `$HOME/.ciel` mounted, saving the full log to `docker_op_50mhz.txt`:

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd
mkdir -p runs/RUN_50MHZ

docker run --rm \
  -v "$(pwd)/..:/work" \
  -v "$HOME/.ciel:/ciel" \
  -e PDK_ROOT=/ciel \
  -w /work/pd \
  ghcr.io/librelane/librelane:2.4.13 \
  bash -c 'librelane --pdk sky130A --run-tag RUN_50MHZ config.json 2>&1 | tee runs/RUN_50MHZ/docker_op_50mhz.txt'
```

### 5. Verify Final GDSII, Netlist & Signoff Log

Inspect the final GDSII, gate-level netlist, and log for timing, DRC, LVS, and antenna status:

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd

ls -lh runs/RUN_50MHZ/final/gds/ runs/RUN_50MHZ/final/nl/
grep -iE "error|violation|wns|tns|drc|lvs|antenna" runs/RUN_50MHZ/docker_op_50mhz.txt | tail -n 30
```

Check multiplexer cells present in the 50 MHz netlist (including `sky130_fd_sc_hd__mux2_1`):

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd
grep -oE '\b(sky130_fd_sc_hd__mux[a-zA-Z0-9_]+)\b' results/50mhz_final/nl/*.v runs/RUN_50MHZ/final/nl/*.v 2>/dev/null | sort | uniq -c
```

## KLayout Visualization & Screenshot Workflow

1. **Load Sky130A Layer Properties (`.lyp`):** Load the `sky130A` `.lyp` file from `$HOME/.ciel/sky130A/libs.tech/klayout` so layers display with named signals. To change a layer color permanently, double-click its color swatch in the **Layers** panel (the small arrow buttons above the panel step layer visibility/hierarchy rather than cycling colors permanently).
2. **Open the 50 MHz GDS in KLayout:**

```bash
open -a KLayout /Users/sachinbhatgopalakrishna/systolic_2x2_array/pd/runs/RUN_50MHZ/final/gds/systolic_2x2.gds
```

3. **Capture Full-Die and Leaf-Cell Views:** Select `systolic_2x2` in the left **Cells** panel, set hierarchy levels (`0` to `2` or `*`), press `F2` (Zoom Fit) for full-die views, and click individual standard cells in the **Cells** panel to capture leaf-cell views into `screenshots/`.

## 50 MHz Visual Layout & Cell Captures

| View | Screenshot | Notes |
| :--- | :--- | :--- |
| Full Layout (1) | ![50 MHz Full Layout](screenshots/01_klayout_full_50mhz.png) | Full `systolic_2x2` array and boundary at 50 MHz (`20 ns`) |
| Full Layout (2) | ![50 MHz Full Layout Alt](screenshots/01_klayout_full_50mhz_01.png) | Secondary full-die layout view at 50 MHz |
| Flip-Flop Cell | ![50 MHz Flip-Flop](screenshots/03_dfxtp_1_cell.png) | Sequential flip-flop (`dfxtp`) in `sky130_fd_sc_hd` |
| Inverter Cell | ![50 MHz Inverter](screenshots/04_inv_2_cell.png) | Inverter cell (`inv_2`) in `sky130_fd_sc_hd` |
| Clock Inverter | ![50 MHz Clock Inverter](screenshots/sky130_fd_sc_hd__clkinv_1.png) | Clock inverter cell (`clkinv_1`) in `sky130_fd_sc_hd` |
| 2:1 Mux Cell | ![50 MHz Mux2_1](screenshots/sky130_fd_sc_hd__mux2_1.png) | Minimum-drive 2:1 mux (`mux2_1`) present at 50 MHz |

## Commit & Push Workflow (50 MHz Branch)

```bash
cd /Users/sachinbhatgopalakrishna/systolic_2x2_array
git checkout <YOUR_50MHZ_BRANCH>
mkdir -p screenshots
# Place this file at ./README.md and copy your 50 MHz PNGs into screenshots/
git add README.md screenshots/ pd/
git status
git commit -m "Add 50 MHz RTL-to-GDSII README and KLayout screenshots"
git push -u origin <YOUR_50MHZ_BRANCH>
```
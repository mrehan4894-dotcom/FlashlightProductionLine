# LED Flashlight Assembly Line Simulation (SRH Applied Mechatronics)

A 4-stage automated LED flashlight manufacturing line simulation built with Python, Tkinter (HMI), InfluxDB, and Grafana.

## Production Stages
1. **Stage 1 — Aluminum Body Loading:** Loads anodized barrel (`120.0 mm`).
2. **Stage 2 — LED Head & Reflector Threading:** Threads optical head (`2.5 Nm ± 0.3 Nm`).
3. **Stage 3 — Battery Cell Insertion:** Inserts Li-ion cell (`3.7 V ± 0.2 V`).
4. **Stage 4 — Tail-Cap Sealing & Optical QC:** Tests switch and LED current (`450 mA ± 40 mA`).

## Setup & Execution
1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
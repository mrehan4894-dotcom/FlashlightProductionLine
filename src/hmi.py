import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import tkinter as tk
from tkinter import ttk
from src.simulation import ProductionLineModel, STATE_CODES, STAGES
from src.db_logger import InfluxLogger


class FlashlightHMI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("SRH Applied Mechatronics — Flashlight Assembly Line HMI [SIMULATED]")
        self.root.geometry("920x620")
        self.root.configure(bg="#1e242b")

        self.model = ProductionLineModel()
        self.logger = InfluxLogger()

        self._build_ui()
        self._tick()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#14181d", pady=10, padx=15)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="LED FLASHLIGHT PRODUCTION LINE — OPERATOR HMI (SIMULATED DATA)",
            fg="#ffffff",
            bg="#14181d",
            font=("Segoe UI", 13, "bold"),
        ).pack(side=tk.LEFT)

        self.db_badge = tk.Label(
            header,
            text="InfluxDB: CONNECTING...",
            fg="#ffffff",
            bg="#555555",
            font=("Segoe UI", 9, "bold"),
            padx=10,
            pady=4,
        )
        self.db_badge.pack(side=tk.RIGHT)

        self.fault_banner = tk.Label(
            self.root,
            text="SYSTEM NORMAL — READY",
            bg="#264d36",
            fg="#d4f7e2",
            font=("Segoe UI", 11, "bold"),
            pady=8,
        )
        self.fault_banner.pack(fill=tk.X, padx=15, pady=(10, 5))

        ctrl_frame = tk.Frame(self.root, bg="#1e242b", pady=8)
        ctrl_frame.pack(fill=tk.X, padx=15)

        tk.Button(
            ctrl_frame, text="START", bg="#28a745", fg="white", font=("Segoe UI", 10, "bold"),
            width=12, command=self.on_start
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            ctrl_frame, text="STOP", bg="#ffc107", fg="black", font=("Segoe UI", 10, "bold"),
            width=12, command=self.on_stop
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            ctrl_frame, text="RESET", bg="#17a2b8", fg="white", font=("Segoe UI", 10, "bold"),
            width=12, command=self.on_reset
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            ctrl_frame, text="INJECT FAULT", bg="#dc3545", fg="white", font=("Segoe UI", 10, "bold"),
            width=14, command=self.on_inject_fault
        ).pack(side=tk.RIGHT)

        tk.Button(
            ctrl_frame, text="Force Next Reject", bg="#6c757d", fg="white", font=("Segoe UI", 9, "bold"),
            width=16, command=self.on_force_defect
        ).pack(side=tk.RIGHT, padx=8)

        mid_frame = tk.Frame(self.root, bg="#1e242b")
        mid_frame.pack(fill=tk.X, padx=15, pady=8)

        stage_box = tk.LabelFrame(
            mid_frame, text="Assembly Stations (4-Stage Sequence)", bg="#28303a", fg="#ffffff",
            font=("Segoe UI", 10, "bold"), padx=12, pady=10
        )
        stage_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        self.stage_labels = []
        for stage_name in STAGES:
            lbl = tk.Label(
                stage_box, text=f"○  {stage_name}", bg="#28303a", fg="#b0bec5",
                font=("Segoe UI", 10), anchor="w", pady=4
            )
            lbl.pack(fill=tk.X)
            self.stage_labels.append(lbl)

        kpi_box = tk.LabelFrame(
            mid_frame, text="Live Production Counters & Telemetry", bg="#28303a", fg="#ffffff",
            font=("Segoe UI", 10, "bold"), padx=12, pady=10
        )
        kpi_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        self.state_lbl = tk.Label(kpi_box, text="Machine State: IDLE", bg="#28303a", fg="#81d4fa", font=("Segoe UI", 11, "bold"), anchor="w")
        self.state_lbl.pack(fill=tk.X, pady=2)

        self.temp_lbl = tk.Label(kpi_box, text="Station Temp: 24.5 °C", bg="#28303a", fg="#ffffff", font=("Segoe UI", 10), anchor="w")
        self.temp_lbl.pack(fill=tk.X, pady=2)

        self.total_lbl = tk.Label(kpi_box, text="Total Processed: 0", bg="#28303a", fg="#ffffff", font=("Segoe UI", 10), anchor="w")
        self.total_lbl.pack(fill=tk.X, pady=2)

        self.acc_lbl = tk.Label(kpi_box, text="Accepted Units: 0", bg="#28303a", fg="#69f0ae", font=("Segoe UI", 10, "bold"), anchor="w")
        self.acc_lbl.pack(fill=tk.X, pady=2)

        self.rej_lbl = tk.Label(kpi_box, text="Rejected Units: 0", bg="#28303a", fg="#ff8a80", font=("Segoe UI", 10, "bold"), anchor="w")
        self.rej_lbl.pack(fill=tk.X, pady=2)

        log_box = tk.LabelFrame(
            self.root, text="Quality Inspection Log (Pass / Reject Reasons)", bg="#28303a", fg="#ffffff",
            font=("Segoe UI", 10, "bold"), padx=10, pady=8
        )
        log_box.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))

        cols = ("unit", "status", "torque", "voltage", "current", "reason")
        self.tree = ttk.Treeview(log_box, columns=cols, show="headings", height=9)
        self.tree.heading("unit", text="Unit #")
        self.tree.heading("status", text="Result")
        self.tree.heading("torque", text="Torque (Nm)")
        self.tree.heading("voltage", text="Batt (V)")
        self.tree.heading("current", text="LED (mA)")
        self.tree.heading("reason", text="Inspection Detail / Rejection Reason")

        self.tree.column("unit", width=65, anchor="center")
        self.tree.column("status", width=95, anchor="center")
        self.tree.column("torque", width=95, anchor="center")
        self.tree.column("voltage", width=85, anchor="center")
        self.tree.column("current", width=85, anchor="center")
        self.tree.column("reason", width=420, anchor="w")
        self.tree.pack(fill=tk.BOTH, expand=True)

    def on_start(self):
        self.model.start()
        self._refresh_ui()

    def on_stop(self):
        self.model.stop()
        self._refresh_ui()

    def on_reset(self):
        self.model.reset()
        self._refresh_ui()

    def on_inject_fault(self):
        self.model.trigger_fault("FAULT: Actuator Jam at Stage 2 — Press RESET to recover")
        self._refresh_ui()

    def on_force_defect(self):
        self.model.force_next_defect = "TORQUE"

    def _tick(self):
        unit_record = self.model.step()

        self.logger.write_telemetry(
            state=self.model.state,
            state_code=STATE_CODES[self.model.state],
            temp_c=self.model.station_temp_c,
            total=self.model.total_produced,
            accepted=self.model.accepted_count,
            rejected=self.model.rejected_count,
        )

        if unit_record is not None:
            self.logger.write_product_result(
                unit_id=unit_record.unit_id,
                status=unit_record.status,
                reason=unit_record.reason,
                torque_nm=unit_record.torque_nm,
                voltage_v=unit_record.voltage_v,
                current_ma=unit_record.current_ma,
                temp_c=unit_record.temp_c,
            )
            self.tree.insert(
                "",
                0,
                values=(
                    unit_record.unit_id,
                    unit_record.status,
                    f"{unit_record.torque_nm:.2f}",
                    f"{unit_record.voltage_v:.2f}",
                    f"{unit_record.current_ma:.1f}",
                    unit_record.reason,
                ),
            )

        self._refresh_ui()
        self.root.after(800, self._tick)

    def _refresh_ui(self):
        st = self.model.state
        self.state_lbl.config(text=f"Machine State: {st}")
        self.temp_lbl.config(text=f"Station Temp: {self.model.station_temp_c:.2f} °C")
        self.total_lbl.config(text=f"Total Processed: {self.model.total_produced}")
        self.acc_lbl.config(text=f"Accepted Units: {self.model.accepted_count}")
        self.rej_lbl.config(text=f"Rejected Units: {self.model.rejected_count}")

        if st == "FAULT":
            self.fault_banner.config(text=self.model.fault_message, bg="#8b1e24", fg="#ffffff")
        elif st == "RUNNING":
            self.fault_banner.config(text="PRODUCTION ACTIVE — ASSEMBLING UNITS", bg="#1b5e20", fg="#ffffff")
        elif st == "STOPPED":
            self.fault_banner.config(text="LINE PAUSED (STOPPED) — PRESS START TO RESUME", bg="#7f6000", fg="#ffffff")
        else:
            self.fault_banner.config(text="SYSTEM IDLE — PRESS START TO BEGIN", bg="#264d36", fg="#d4f7e2")

        for idx, lbl in enumerate(self.stage_labels):
            if st == "RUNNING" and idx == self.model.current_stage_idx:
                lbl.config(text=f"●  {STAGES[idx]}  [ACTIVE]", fg="#ffd54f", font=("Segoe UI", 10, "bold"))
            else:
                lbl.config(text=f"○  {STAGES[idx]}", fg="#b0bec5", font=("Segoe UI", 10))

        if self.logger.connected:
            self.db_badge.config(
                text=f"InfluxDB: CONNECTED (Writes: {self.logger.write_count})",
                bg="#1e7e34",
            )
        else:
            self.db_badge.config(
                text=f"InfluxDB: OFFLINE (Dropped: {self.logger.dropped_count})",
                bg="#b21f2d",
            )


def main():
    root = tk.Tk()
    app = FlashlightHMI(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (app.logger.close(), root.destroy()))
    root.mainloop()


if __name__ == "__main__":
    main()
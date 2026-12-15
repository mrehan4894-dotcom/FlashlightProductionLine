import random
from dataclasses import dataclass, field
from typing import List, Optional


STATE_CODES = {
    "IDLE": 0,
    "RUNNING": 1,
    "STOPPED": 2,
    "FAULT": 3,
}

STAGES = [
    "Stage 1: Aluminum Body Loading",
    "Stage 2: LED Head & Reflector Threading",
    "Stage 3: Battery Cell Insertion",
    "Stage 4: Tail-Cap Sealing & Optical QC",
]


@dataclass
class UnitRecord:
    unit_id: int
    status: str  # ACCEPTED or REJECTED
    reason: str
    torque_nm: float
    voltage_v: float
    current_ma: float
    temp_c: float


@dataclass
class ProductionLineModel:
    state: str = "IDLE"
    current_stage_idx: int = 0
    total_produced: int = 0
    accepted_count: int = 0
    rejected_count: int = 0
    station_temp_c: float = 24.5
    fault_message: str = ""
    force_next_defect: Optional[str] = None
    recent_units: List[UnitRecord] = field(default_factory=list)

    def start(self) -> bool:
        if self.state in ("IDLE", "STOPPED"):
            self.state = "RUNNING"
            return True
        return False

    def stop(self) -> bool:
        if self.state == "RUNNING":
            self.state = "STOPPED"
            return True
        return False

    def trigger_fault(self, message: str = "FAULT: Conveyor Jam at Stage 2 Threading Actuator"):
        self.state = "FAULT"
        self.fault_message = message

    def reset(self):
        self.state = "IDLE"
        self.current_stage_idx = 0
        self.fault_message = ""
        self.station_temp_c = 24.5

    def step(self) -> Optional[UnitRecord]:
        """Advances the simulated line by one stage tick when RUNNING."""
        if self.state != "RUNNING":
            self.station_temp_c = round(max(22.0, self.station_temp_c - 0.3 + random.uniform(-0.1, 0.1)), 2)
            return None

        self.station_temp_c = round(min(48.0, self.station_temp_c + random.uniform(0.15, 0.45)), 2)

        if self.current_stage_idx == 3:
            record = self._evaluate_unit()
            self.current_stage_idx = 0
            return record

        self.current_stage_idx += 1
        return None

    def _evaluate_unit(self) -> UnitRecord:
        self.total_produced += 1

        torque_nm = round(random.gauss(2.50, 0.11), 2)
        voltage_v = round(random.gauss(3.72, 0.07), 2)
        current_ma = round(random.gauss(450.0, 14.0), 1)

        if self.force_next_defect == "TORQUE":
            torque_nm = 1.85
            self.force_next_defect = None
        elif self.force_next_defect == "VOLTAGE":
            voltage_v = 3.15
            self.force_next_defect = None
        elif self.force_next_defect == "CURRENT":
            current_ma = 525.0
            self.force_next_defect = None

        reasons = []
        if torque_nm < 2.20 or torque_nm > 2.80:
            reasons.append(f"HEAD_TORQUE_OUT_OF_RANGE ({torque_nm} Nm)")
        if voltage_v < 3.50:
            reasons.append(f"LOW_BATTERY_VOLTAGE ({voltage_v} V)")
        if current_ma < 410.0 or current_ma > 490.0:
            reasons.append(f"LED_CURRENT_FAIL ({current_ma} mA)")

        if reasons:
            status = "REJECTED"
            reason_str = "; ".join(reasons)
            self.rejected_count += 1
        else:
            status = "ACCEPTED"
            reason_str = "PASS_ALL_CHECKS"
            self.accepted_count += 1

        record = UnitRecord(
            unit_id=self.total_produced,
            status=status,
            reason=reason_str,
            torque_nm=torque_nm,
            voltage_v=voltage_v,
            current_ma=current_ma,
            temp_c=self.station_temp_c,
        )
        self.recent_units.insert(0, record)
        self.recent_units = self.recent_units[:15]
        return record
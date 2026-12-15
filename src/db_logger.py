from datetime import datetime, timezone
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
from src.config import INFLUXDB_URL, INFLUXDB_TOKEN, INFLUXDB_ORG, INFLUXDB_BUCKET


class InfluxLogger:
    def __init__(self):
        self.connected = False
        self.last_error = ""
        self.write_count = 0
        self.dropped_count = 0
        self.client = InfluxDBClient(
            url=INFLUXDB_URL,
            token=INFLUXDB_TOKEN,
            org=INFLUXDB_ORG,
            timeout=1500,
        )
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)

    def write_telemetry(self, state: str, state_code: int, temp_c: float, total: int, accepted: int, rejected: int):
        point = (
            Point("machine_telemetry")
            .tag("line", "flashlight_assembly_1")
            .tag("source", "simulated")
            .tag("state", state)
            .field("state_code", int(state_code))
            .field("station_temp_c", float(temp_c))
            .field("total_count", int(total))
            .field("accepted_count", int(accepted))
            .field("rejected_count", int(rejected))
            .time(datetime.now(timezone.utc), WritePrecision.NS)
        )
        self._send(point)

    def write_product_result(
        self,
        unit_id: int,
        status: str,
        reason: str,
        torque_nm: float,
        voltage_v: float,
        current_ma: float,
        temp_c: float,
    ):
        point = (
            Point("product_inspection")
            .tag("line", "flashlight_assembly_1")
            .tag("source", "simulated")
            .tag("status", status)
            .tag("rejection_reason", reason)
            .field("unit_id", int(unit_id))
            .field("torque_nm", float(torque_nm))
            .field("battery_voltage_v", float(voltage_v))
            .field("led_current_ma", float(current_ma))
            .field("station_temp_c", float(temp_c))
            .time(datetime.now(timezone.utc), WritePrecision.NS)
        )
        self._send(point)

    def _send(self, point: Point):
        try:
            self.write_api.write(bucket=INFLUXDB_BUCKET, org=INFLUXDB_ORG, record=point)
            self.connected = True
            self.last_error = ""
            self.write_count += 1
        except Exception as exc:
            self.connected = False
            self.dropped_count += 1
            self.last_error = str(exc)[:90]

    def close(self):
        try:
            self.client.close()
        except Exception:
            pass
import os
from dotenv import load_dotenv

load_dotenv()

INFLUXDB_URL = os.getenv("INFLUXDB_URL", "http://localhost:8086")
INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN", "change-me-local-dev-token-12345")
INFLUXDB_ORG = os.getenv("INFLUXDB_ORG", "srh_mechatronics")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "flashlight_line")
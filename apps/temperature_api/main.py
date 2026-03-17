from fastapi import FastAPI, Query
from datetime import datetime, timezone
import random

app = FastAPI()

LOCATIONS = {"1": "Living Room", "2": "Bedroom", "3": "Kitchen"}
SENSOR_IDS = {v: k for k, v in LOCATIONS.items()}


def make_response(location: str, sensor_id: str):
    return {
        "value": round(random.uniform(15.0, 30.0), 1),
        "unit": "°C",
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "location": location,
        "status": "active",
        "sensor_id": sensor_id,
        "sensor_type": "temperature",
        "description": f"Temperature reading for {location}",
    }


@app.get("/temperature")
def get_temperature(location: str = Query("")):
    sensor_id = SENSOR_IDS.get(location, "0")
    return make_response(location, sensor_id)


@app.get("/temperature/{sensor_id}")
def get_temperature_by_id(sensor_id: str):
    location = LOCATIONS.get(sensor_id, "Unknown")
    return make_response(location, sensor_id)

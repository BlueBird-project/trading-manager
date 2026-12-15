from collections import defaultdict
from typing import List, Dict
from zoneinfo import ZoneInfo

import requests
import json
from datetime import datetime


# response = requests.post(f"{HOMEASSISTANT_URL}/api/services/recorder/get_statistics",
#                          headers={"Authorization": f"Bearer {TOKEN}"}, verify=False, json={
#         "statistic_ids": entities,
#         "start_time": start_time,
#         "end_time": end_time,
#         "period": "hour",
#         "types": "mean"
#     }, params={"return_response": True})


def unix_to_ha_datetime(ts: int, tz: ZoneInfo):
    """Convert Unix timestamp to Home Assistant ISO 8601 format."""
    return datetime.fromtimestamp(ts, tz=tz).isoformat(timespec="seconds")


class PilotAPI:
    HOMEASSISTANT_URL = "https://10.119.251.154:8125"
    TOKEN = ""

    def __init__(self):
        from bc5_sc.core import app_settings
        self.HOMEASSISTANT_URL = app_settings.home_assistant_endpoint
        self.TOKEN = app_settings.home_assistant_token
        self.power_entities = app_settings.power_entities
        self.zone_info = app_settings.zone_info()

    def _read_data(self, entities: List[str], ts_from: int, ts_to: int, period: str = "hour",timeout:int=30):
        response = requests.post(
            f"{self.HOMEASSISTANT_URL}/api/services/recorder/get_statistics",
            headers={"Authorization": f"Bearer {self.TOKEN}"},
            verify=False,
            json={
                "statistic_ids": entities,
                "start_time": unix_to_ha_datetime(ts_from, tz=self.zone_info),
                "end_time": unix_to_ha_datetime(ts_to, tz=self.zone_info),
                "period": period,
                "types": ["mean"]
            },
            timeout=timeout,
            params={"return_response": True}
        )
        # response.raise_for_status()

        return response.json()["statistics"]

    def get_power(self, ts_from: int, ts_to: int,period_str="hour",timeout=30)->List[Dict]:
        statistics = self._read_data(entities=self.power_entities, ts_from=int(ts_from / 1000), ts_to=int(ts_to / 1000),period=period_str,timeout=timeout)
        combined = defaultdict(float)
        for entity_id, measurements in statistics.items():
            for measurement in measurements:

                timestamp = int(
                    datetime.fromisoformat(measurement["start"]).astimezone(self.zone_info).timestamp() * 1000)
                # .isoformat(timespec="seconds")

                value = measurement.get("mean")

                if value is not None:
                    combined[timestamp] = combined.get(timestamp, 0.0) + value

        result = [
            {
                "timestamp": timestamp,
                "value": round(value, 8)
            }
            for timestamp, value in sorted(combined.items())
        ]
        return result

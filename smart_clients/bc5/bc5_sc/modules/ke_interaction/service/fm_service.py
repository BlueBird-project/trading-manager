import logging
from typing import List

from ke_client.utils import time_utils
from rdflib import Literal

from bc5_sc.modules.ke_interaction.interactions.fm_model import FMPnt, FMPntQuery, DPConsumptionSplitURI, FMTSSplitURI
from bc5_sc.modules.pilot.api import PilotAPI


def get_power_consumption(ts_query: FMPntQuery):
    accu: List[FMPnt] = []
    ts_uri = ts_query.ts_uri
    parsed_uri = FMTSSplitURI.parse(ts_uri)
    try:
        power_data  = PilotAPI().get_power(ts_from=parsed_uri.ts_from, ts_to=parsed_uri.ts_to, timeout=5)
    except Exception as ex:
        logging.error(f"Error while getting power from home assistant: {ex}")
        # TODO:remove this
        logging.warning("Use sample data")
        from bc5_sc.modules.ke_interaction.service.capacity_market_service import sample_data
        power_data  = sample_data(ts_from=parsed_uri.ts_from, ts_to=parsed_uri.ts_to)
    # power_data = PilotAPI().get_power(ts_from=parsed_uri.ts_from, ts_to=parsed_uri.ts_to, timeout=5)
    if parsed_uri.period_minutes != 60:
        logging.error(f"unsupported time period: {parsed_uri.period_minutes}")
        return []
    for power_row in power_data:
        ts: int = power_row["timestamp"]
        value: float = power_row["value"]

        dp_uri = DPConsumptionSplitURI(ts_start=parsed_uri.ts_to, ts_usage=parsed_uri.ts_usage,
                                       isp_len=parsed_uri.period_minutes)
        accu.append(FMPnt(ts_uri=ts_uri, dp=dp_uri.uri_ref, ts=Literal(time_utils.xsd_from_ts(ts)),
                          dpr=dp_uri.append_ref("/dpr"), value=value))
    return accu

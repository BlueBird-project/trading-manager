import logging
import random
from typing import List, Dict
from rdflib import URIRef

from bc5_sc.modules.ke_interaction.interactions.capacity_market_model import KECapacityNotification, \
    BaselineDateResponse, KEFlexRequest
from bc5_sc.modules.ke_interaction.interactions.fm_model import FMTSSplitURI


def process_demand(bindings: List[KECapacityNotification]):
    from bc5_sc.models.capacity_market import CapacityNotification
    logging.warning("TODO: implement demand processing")
    # from tm.core.db.postgresql import dao_manager
    for b in bindings:
        # from tm.models.capacity_market import CapacityNotification
        notification = CapacityNotification(asset_manager_uri=b.asset_manager, flex_instruction_uri=b.flex_instruction,
                                            flex_request_uri=b.flex_request, flex_profile_uri=b.flex_profile,
                                            power_limit_uri=b.power_limit, ts=b.ts_ms,
                                            max_consumption_uri=b.max_consumption,
                                            max_consumption=b.convert_value(b.max_consumption_value, float)
                                            )
        # db_notification = dao_manager.capacity_notification_api.get_by_ts(
        #     asset_manager_uri=notification.asset_manager_uri, ts=notification.ts)
        # if db_notification is not None:
        #     assert db_notification.max_consumption == notification.max_consumption
        # else:
        #     dao_manager.capacity_notification_api.save(notification=notification)
    return []


flex_request: KEFlexRequest


def handle_request(bindings: List[KEFlexRequest]):
    from bc5_sc.modules.ke_interaction.interactions.capacity_market_interactions import \
        get_reference_profile_required_days, request_for_baseline
    global flex_request
    # TODO: store flex request
    if len(bindings) != 1:
        raise Exception("invalid flex request count")
    flex_request = bindings[0]
    print("get list of dates")
    ref_profile_dates: List[BaselineDateResponse] = get_reference_profile_required_days()
    power_data = get_power_consumption(ref_profile_dates=ref_profile_dates)
    print(f"get baseline (ref profile) {ref_profile_dates}")
    request_for_baseline(power_data=power_data)

    # PilotAPI


def sample_data(ts_from: int, ts_to: int):
    hour_ms = 3600 * 1000
    i = 0
    ts = i * hour_ms + ts_from
    res = []
    while ts < ts_to + hour_ms:
        res.append({"timestamp": ts,
                    "value": random.randrange(400, 1200)})

        i += 1
        ts = i * hour_ms + ts_from
    return res


def get_power_consumption(ref_profile_dates: List[BaselineDateResponse]):
    from bc5_sc.modules.pilot.api import PilotAPI
    power_data: Dict[str, List] = {}
    for ref_p in ref_profile_dates:
        ts_from = ref_p.baseline_from_ts
        ts_to = ref_p.baseline_to_ts
        ts_usage = URIRef("s4ener:Consumption")
        ts_uri = FMTSSplitURI(ts_from=ts_from, ts_to=ts_to, period_minutes=60, ts_usage=ts_usage)
        try:
            power_data[ts_uri.n3()] = PilotAPI().get_power(ts_from=ts_from, ts_to=ts_to,timeout=5)
        except Exception as ex:
            logging.error(f"Error while getting power from home assistant: {ex}")
            # TODO:remove this
            logging.warning("Use sample data")
            power_data[ts_uri.n3()] = sample_data(ts_from=ts_from, ts_to=ts_to)
    return power_data

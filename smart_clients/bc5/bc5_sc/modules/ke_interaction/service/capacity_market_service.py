import logging
import random
from threading import Thread
from typing import List, Dict
from rdflib import URIRef

from bc5_sc.modules.ke_interaction.interactions.capacity_market_model import KECapacityNotification, \
    BaselineDateResponse, KEFlexRequest, KEFlexOffer
from bc5_sc.modules.ke_interaction.interactions.fm_model import FMTSSplitURI


class FlexRequestManager:
    flex_request: KEFlexRequest
    flex_offer: KEFlexOffer

    @classmethod
    def set_request(cls, flex_request: KEFlexRequest):
        print(f"Current request : {flex_request}")
        cls.flex_request = flex_request

    @classmethod
    def set_offer(cls, flex_offer: KEFlexOffer):
        print(f"Current request : {flex_offer}")
        cls.flex_offer = flex_offer

    @classmethod
    def get_request(cls) -> KEFlexRequest:
        if cls.flex_request is None:
            raise ValueError("No requests")
        return cls.flex_request

    @classmethod
    def get_offer(cls) -> KEFlexOffer:
        if cls.flex_offer is None:
            raise ValueError("No offer")
        return cls.flex_offer

    @classmethod
    def instance(cls) -> KEFlexRequest:
        if cls.flex_request is None:
            raise ValueError("No requests")
        return cls.flex_request


def process_demand(bindings: List[KECapacityNotification]):
    from bc5_sc.models.capacity_market import CapacityNotification
    logging.warning("TODO: implement demand processing")
    # from tm.core.db.postgresql import dao_manager
    instructions = {}
    for b in bindings:
        # from tm.models.capacity_market import CapacityNotification
        notification = CapacityNotification(asset_manager_uri=b.asset_manager, flex_instruction_uri=b.flex_instruction,
                                            flex_request_uri=b.flex_request, flex_profile_uri=b.flex_profile,
                                            power_limit_uri=b.power_limit, ts=b.ts_ms,
                                            max_consumption_uri=b.max_consumption,
                                            max_consumption=b.convert_value(b.max_consumption_value, float)
                                            )
        instructions[str(b.flex_instruction)] = b.flex_instruction
        # db_notification = dao_manager.capacity_notification_api.get_by_ts(
        #     asset_manager_uri=notification.asset_manager_uri, ts=notification.ts)
        # if db_notification is not None:
        #     assert db_notification.max_consumption == notification.max_consumption
        # else:
        #     dao_manager.capacity_notification_api.save(notification=notification)\

    def check_all_demands():
        from bc5_sc.modules.ke_interaction.interactions.capacity_market_interactions import ask_flex_demand
        ask_flex_demand(flex_instruction_uris=[*instructions.values()])

    t = Thread(target=check_all_demands)
    t.start()
    return []


def handle_request(bindings: List[KEFlexRequest]):
    from bc5_sc.modules.ke_interaction.interactions.capacity_market_interactions import \
        get_reference_profile_required_days, request_for_baseline
    # TODO: store flex request
    if len(bindings) != 1:
        raise Exception("invalid flex request count")
    flex_request = bindings[0]
    FlexRequestManager.set_request(flex_request=flex_request)
    print("get list of dates")
    ref_profile_dates: List[BaselineDateResponse] = get_reference_profile_required_days()
    power_data = get_power_consumption(ref_profile_dates=ref_profile_dates)
    print(f"get baseline (ref profile) {ref_profile_dates}")
    request_for_baseline(power_data=power_data)

    # PilotAPI


def sample_data(ts_from: int, ts_to: int):
    rng = random.Random(2137)
    hour_ms = 3600 * 1000
    i = 0
    ts = i * hour_ms + ts_from
    res = []
    while ts < ts_to + hour_ms:
        res.append({"timestamp": ts,
                    "value": rng.randrange(400, 1200)})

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
            power_data[str(ts_uri)] = PilotAPI().get_power(ts_from=ts_from, ts_to=ts_to, timeout=5)
        except Exception as ex:
            logging.error(f"Error while getting power from home assistant: {ex}")
            # TODO:remove this
            logging.warning("Use sample data")
            power_data[str(ts_uri)] = sample_data(ts_from=ts_from, ts_to=ts_to)
    return power_data

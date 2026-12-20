import logging
from asyncio import sleep
from threading import Thread
from typing import List, Dict

from ke_client import KIHolder, TargetedBindings, rdf_nil, SplitURIBase
from ke_client.ki_model import KIAskResponse, KIPostResponse
from ke_client.utils import time_utils
from rdflib import URIRef, Literal

from bc5_sc.modules.ke_interaction.interactions.capacity_market_model import BaselineDateRequest, \
    KECapacityNotification, BaselineDateResponse, BaselineRequest, Baseline, KEFlexOffer, KEFlexRequest, \
    KECapacityNotificationQuery
from bc5_sc.modules.ke_interaction.interactions.fm_model import FMTSSplitURI
from bc5_sc.modules.ke_interaction.interactions.ki_models import KETimeIntervalUri

ki = KIHolder()


@ki.ask("baseline-request")
def _get_ref_profile_required_days() -> List[BaselineDateRequest]:
    # http://fm.bluebird.com
    ts_usage = URIRef("s4ener:Consumption")
    ts_from = time_utils.current_timestamp() - 20 * 24 * 3600 * 1000
    ts_to = time_utils.current_timestamp()

    ts_uri = FMTSSplitURI(ts_from=ts_from, ts_to=ts_to, period_minutes=60,
                          ts_usage=ts_usage).uri_ref  # my timeseries uri
    req = BaselineDateRequest(
        asset_manager=URIRef(ki.get_kb_id()), ts_uri=ts_uri,
        baseline_interval_uri=KETimeIntervalUri(ts_from=ts_from, ts_to=ts_to).uri_ref,

        ts_baseline_from=Literal(time_utils.xsd_from_ts(ts_from)),
        ts_baseline_to=Literal(time_utils.xsd_from_ts(ts_to)))
    return [req]


@ki.react("flex-demand")
def _on_notification(ki_id: str, bindings: List[KECapacityNotification]):
    from bc5_sc.modules.ke_interaction.service.capacity_market_service import process_demand
    print(f"On flex demand {bindings}")
    process_demand(bindings=bindings)


@ki.ask("flex-demand")
def _ask_flex_demand(ki_id: str, flex_instruction_uris: List[URIRef]):
    return [KECapacityNotificationQuery(flex_instruction=flex_instruction_uri) for flex_instruction_uri in
            flex_instruction_uris]


@ki.post("baseline")
def _get_baseline(power_data: Dict[str, List[Dict]]) -> List[BaselineRequest]:
    response: List[BaselineRequest] = []
    for ts_uri_str, day_timeseries in power_data.items():
        ts_uri = FMTSSplitURI.parse(uri=ts_uri_str)
        for power_row in day_timeseries:
            ts = power_row["timestamp"]
            value = power_row["value"]

            xsd_ts = Literal(time_utils.xsd_from_ts(ts))
            response.append(BaselineRequest(
                ts_uri=ts_uri.uri_ref, asset_manager=URIRef(ki.get_kb_id()),
                dp=ts_uri.append_ref(f"dp/{ts}"), dpr=ts_uri.append_ref(f"dpr/{ts}"),

                value=Literal(value), ts=xsd_ts))

    return response


@ki.react("baseline-response")
def _on_baseline(ki_id, bindings: List[Baseline], kb_id: str):
    print(f"_on_baseline ")
    # baseline: List[Baseline] = [Baseline(**b) for b in bindings]
    flex_value: float = sum([b.convert_value(b.value_baseline, float) for b in bindings]) / len(bindings) * 0.1

    def _t():
        # we have received baseline , lets send

        send_flexibility(kb_from=kb_id, flex_value=flex_value)

    # TODO: use scheduler
    t = Thread(target=_t)
    t.start()
    return []


@ki.post("flex-offer")
def _send_flexibility(kb_to: str, flex_value: float):
    from bc5_sc.modules.ke_interaction.service.capacity_market_service import FlexRequestManager
    from bc5_sc.modules.ke_interaction.service.tm_service import TradingManager

    print(f"_send_flexibility {flex_value}")
    flex_profile = SplitURIBase.uri_append_ref(URIRef(ki.get_kb_id()), "profile")

    flex_offer_uri = SplitURIBase.uri_append_ref(URIRef(ki.get_kb_id()), "offer")
    flex_request = FlexRequestManager.instance()
    flex_offer = KEFlexOffer(
        market=flex_request.market, flex_request=flex_request.flex_request, asset_manager=URIRef(ki.get_kb_id()),
        flex_profile=flex_profile,
        flex_offer=flex_offer_uri,
        profile_price=rdf_nil, price=Literal(0.0),
        dp=SplitURIBase.uri_append_ref(str(flex_profile), "dp"),
        dpr=SplitURIBase.uri_append_ref(flex_profile, "dpr"),
        ts=Literal(time_utils.xsd_from_ts(ts=time_utils.current_timestamp())),
        value=Literal(flex_value))
    FlexRequestManager.set_offer(flex_offer=flex_offer)
    # TODO: store flex offer
    return TargetedBindings(knowledge_bases=[kb_to, TradingManager.instance().kb_id], bindings=[flex_offer])


@ki.answer("flex-offer")
def _on_flex_offer_request(ki_id, bindings) -> List[KEFlexOffer]:
    from bc5_sc.modules.ke_interaction.service.capacity_market_service import FlexRequestManager

    return [FlexRequestManager.get_offer()]


@ki.react("flex-request")
def on_flex_request(ki_id, bindings: List[KEFlexRequest]):
    # respond with timeseries metadata
    print("on flex request")

    def _handle_request():
        from bc5_sc.modules.ke_interaction.service.capacity_market_service import handle_request
        handle_request(bindings)

    t = Thread(target=_handle_request)
    t.start()
    return []


def request_for_baseline(power_data: Dict[str, List[Dict]]):
    resp: KIPostResponse = _get_baseline(power_data=power_data)
    print(f"baseline response from {[ei.knowledgeBaseId for ei in resp.exchangeInfo]}")
    # todo check if interaction was succesful


def get_reference_profile_required_days() -> List[BaselineDateResponse]:
    resp: KIAskResponse = _get_ref_profile_required_days()
    print(f"baseline response from {[ei.knowledgeBaseId for ei in resp.exchangeInfo]}")
    ref_profile_dates: List[BaselineDateResponse] = [BaselineDateResponse(**b) for b in resp.binding_set]
    return ref_profile_dates


def send_flexibility(kb_from: str, flex_value: float):
    ack = False
    i = 0
    while i < 5 and not ack:
        resp: KIPostResponse = _send_flexibility(kb_to=kb_from, flex_value=flex_value)
        ack = all([ack.status for ack in resp.get_ack()])
        i += 1
        if not ack:
            logging.error(f"Failed to send flexibility to {kb_from} - {resp.exchangeInfo}")
            sleep(30)


def ask_flex_demand(flex_instruction_uris: List[URIRef]):
    resp: KIAskResponse = _ask_flex_demand(flex_instruction_uris=flex_instruction_uris)
    print(f"Flex demand: {[ei for ei in resp.binding_set]}")
    ref_profile_dates: List[KECapacityNotification] = [KECapacityNotification(**b) for b in resp.binding_set]
    logging.info(f"current flex demand {ref_profile_dates}")

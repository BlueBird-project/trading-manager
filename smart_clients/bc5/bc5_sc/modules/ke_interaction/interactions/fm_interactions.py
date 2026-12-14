import random
from typing import List

from ke_client import KIHolder, TargetedBindings, BindingsBase
from ke_client.ki_model import KIPostResponse, KIAskResponse, ExchangeInfoStatus
from ke_client.utils import time_utils
from rdflib import Literal, URIRef

from bc5_sc.modules.ke_interaction.interactions import fm_model
from bc5_sc.modules.ke_interaction.interactions.fm_model import FMTSRequest, FMTSResponse, FMTSSplitURI, FMTSRequest60, \
    FMPntQuery, DPConsumptionSplitURI, FMPnt

fm_ki = KIHolder()


@fm_ki.answer("fm-ts-info-request")
def on_request_ts_info(ki_id, bindings: List[FMTSRequest]):
    # respond with timeseries metadata
    print("on_request_ts_info")
    for request in bindings:
        #      support only one request
        ts_from: int = time_utils.xsd_to_ts(request.ts_date_from.value)
        ts_to = time_utils.xsd_to_ts(request.ts_date_to.value)
        time_create = Literal(time_utils.xsd_now())
        #######
        # Saref data point usage
        ###########
        if request.ts_usage is None:
            ts_usage = URIRef("s4ener:Consumption")
            # ts_usage2 = URIRef("s4ener:Production")
            # ts_uri2 = FMTSSplitURI(ts_from=ts_from, ts_to=ts_to, period_minutes=15, ts_usage=ts_usage2).n3()
            ts_uri = FMTSSplitURI(ts_from=ts_from, ts_to=ts_to, period_minutes=15, ts_usage=ts_usage).n3()

            return [
                FMTSResponse(ts_uri=ts_uri, ts_interval_uri=request.ts_interval_uri, ts_date_from=request.ts_date_from,
                             ts_date_to=request.ts_date_to, time_create=time_create, ts_usage=ts_usage, ).n3(),

            ]  #
        else:
            ts_uri = FMTSSplitURI(ts_from=ts_from, ts_to=ts_to, period_minutes=15, ts_usage=request.ts_usage).n3()

            return [
                FMTSResponse(ts_uri=ts_uri, ts_interval_uri=request.ts_interval_uri, ts_date_from=request.ts_date_from,
                             ts_date_to=request.ts_date_to, time_create=time_create, ts_usage=request.ts_usage, ).n3(),

            ]  #
    return []


@fm_ki.answer("fm-ts-info-request-60")
def on_request_ts_info_60(ki_id, bindings: List[FMTSRequest60]):
    # respond with timeseries metadata
    print("on_request_ts_info")
    for request in bindings:
        #      support only one request
        ts_from: int = time_utils.xsd_to_ts(request.ts_date_from.value)
        ts_to = time_utils.xsd_to_ts(request.ts_date_to.value)
        ts_uri = FMTSSplitURI(ts_from=ts_from, ts_to=ts_to, period_minutes=60, ts_usage=request.ts_usage).n3()
        time_create = Literal(time_utils.xsd_now())
        return [
            FMTSResponse(ts_uri=ts_uri, ts_interval_uri=request.ts_interval_uri, ts_date_from=request.ts_date_from,
                         ts_date_to=request.ts_date_to, time_create=time_create, ts_usage=request.ts_usage, ).n3(),

        ]  #
    return []


@fm_ki.answer("fm-ts")
def on_fm_request(ki_id: str, bindings: List[FMPntQuery]):
    # response with timeseries
    print("received request for flexibility")
    for ts_query in bindings:
        from bc5_sc.modules.ke_interaction.service.fm_service import get_power_consumption
        return get_power_consumption(ts_query)

    return []

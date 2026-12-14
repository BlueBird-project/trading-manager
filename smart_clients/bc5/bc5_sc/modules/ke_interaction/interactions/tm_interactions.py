from typing import List, Optional

from ke_client import KIHolder, TargetedBindings
from ke_client.ki_model import KIAskResponse, ExchangeInfoStatus
from rdflib import URIRef

from bc5_sc.modules.ke_interaction.interactions import tm_model
from bc5_sc.modules.ke_interaction.interactions.tm_model import TMInfoRequest, TMInfo, TOUPriceInfoFiltered, \
    TOUPriceQuery, TOUPriceInfoQueryFiltered, TOUPrice
from bc5_sc.utils import TimeSpan

tm_ki = KIHolder()


@tm_ki.ask("tm-info")
def _ask_tm_info(kb_id: Optional[str] = None):
    if kb_id is None:
        return [tm_model.TMInfoRequest()]
    return TargetedBindings(bindings=[tm_model.TMInfoRequest()], knowledge_bases=[kb_id])


@tm_ki.ask("tou-price")
def _get_tou_price(tou_list: List[TOUPriceInfoFiltered], tm_uri: URIRef):
    ask_bindings = [TOUPriceQuery(tou_uri=tou.tou_uri, tm_uri=tm_uri, ts_type=tou.ts_type) for tou in tou_list]
    # return graph pattern bindings to the knowledge engine interaction wrapper
    print(f"tou-price: query: {tou_list}")
    return ask_bindings


@tm_ki.ask("tou-price-info-filtered")
def _get_price_info(query: TOUPriceInfoQueryFiltered):
    print(f"tou-price-info: query: {query}")
    # return graph pattern bindings to the knowledge engine interaction wrapper
    return [query]


def get_tou_info(ts: TimeSpan, tm_uri: URIRef) -> list[TOUPriceInfoFiltered]:
    """
    get timeseries' metadata
    :param ts:
    :param tm_uri: trading manager uri
    :return:
    """
    q = TOUPriceInfoQueryFiltered.init(ti=ts, tm_uri=tm_uri)
    price_info_bindings: KIAskResponse = _get_price_info(query=q)
    return [TOUPriceInfoFiltered(**b) for b in price_info_bindings.binding_set]


def get_tou_price(tou_uris: List[TOUPriceInfoFiltered], tm_uri: URIRef) -> List[TOUPrice]:
    bindings: KIAskResponse = _get_tou_price(tou_list=tou_uris, tm_uri=tm_uri)
    return [TOUPrice(**b) for b in bindings.binding_set]


def find_tm() -> List[TMInfo]:
    resp: KIAskResponse = _ask_tm_info()

    if len(resp.exchangeInfo) > 1:
        print(
            f"Found {len(resp.exchangeInfo)} TMs: {[str(f"{ei.knowledgeBaseId}:{ei.status}") for ei in resp.exchangeInfo]}")
        for tm_src in resp.exchangeInfo:
            if tm_src.status == ExchangeInfoStatus.SUCCEEDED:
                resp = _ask_tm_info(kb_id=tm_src.knowledgeBaseId)

    if len(resp.exchangeInfo) == 0:
        return []
    kb_id = resp.exchangeInfo[0].knowledgeBaseId

    tm_resp: List[TMInfo] = [TMInfo(**b, kb_id=URIRef(kb_id)) for b in resp.binding_set]
    return tm_resp

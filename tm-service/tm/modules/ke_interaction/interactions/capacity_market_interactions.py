import logging
from threading import Thread
from typing import List

from ke_client import KIHolder
from ke_client.ki_model import KIPostResponse, KIAskResponse

from tm.modules.ke_interaction.interactions.capacity_market_model import KEFlexOffer, KEFlexPriceOffer
from tm.modules.ke_interaction.interactions.capacity_market_notification_model import KECapacityNotification

ki = KIHolder()


@ki.react("flex-demand")
def _on_notification(ki_id: str, bindings: List[KECapacityNotification]):
    print(f"On flex demand {bindings}")
    from tm.core.db.postgresql import dao_manager
    for b in bindings:
        from tm.models.capacity_market import CapacityNotification
        notification = CapacityNotification(asset_manager_uri=b.asset_manager, flex_instruction_uri=b.flex_instruction,
                                            flex_request_uri=b.flex_request, flex_profile_uri=b.flex_profile,
                                            power_limit_uri=b.power_limit, ts=b.ts_ms,
                                            max_consumption_uri=b.max_consumption,
                                            max_consumption=b.convert_value(b.max_consumption_value, float)
                                            )
        db_notification = dao_manager.capacity_notification_api.get_by_ts(
            asset_manager_uri=notification.asset_manager_uri, ts=notification.ts)
        if db_notification is not None:
            if  db_notification.max_consumption != notification.max_consumption:
                logging.error("Max consumption has changed")
                #actually the consumption might change if new notification is related to call hour earlier than the current earliest hour
            # TODO: uncomment
            # assert db_notification.max_consumption == notification.max_consumption
        else:
            dao_manager.capacity_notification_api.save(notification=notification)
    return []


@ki.post("price-offer")
def _post_prices_offers(price_offer: List[KEFlexPriceOffer]) -> List[KEFlexPriceOffer]:
    print(f"post price offer  ")
    # print(f"post price offer {price_offer}")
    return price_offer


@ki.answer("price-offer")
def _on_price_offers(kb_id, bindings: List) -> List[KEFlexPriceOffer]:
    # todo:
    print(f"_on_price_offers: {kb_id} {bindings}")
    return []


@ki.react("flex-offer")
def _on_flex_offer(ki_id, bindings: List[KEFlexOffer]) -> List:
    from tm.modules.ke_interaction.service.capacity_market_service import process_flex_offers
    print(f"todo process offer{bindings}")

    def _t():
        price_offer = process_flex_offers(offers=bindings, kb_id=ki.get_kb_id())
        _post_prices_offers(price_offer=price_offer)

    # todo use job scheduler
    t = Thread(target=_t)
    t.start()
    return []


@ki.ask("flex-offer")
def _ask_flex_offer() -> List:
    return []


# @ki.ask("flex-offer")
# def _ask_flex_offer():
#     return []
#

async def get_flex_offer() -> List[KEFlexOffer]:
    resp: KIAskResponse = _ask_flex_offer()
    return [KEFlexOffer(**b) for b in resp.binding_set]

import random
from collections import defaultdict
from typing import List, Dict

from ke_client import SplitURIBase
from rdflib import URIRef, Literal

from tm.models.capacity_market import CapacityNotification
from tm.models.market import MarketOffer, EnergyMarket
from tm.modules.ke_interaction.interactions.capacity_market_model import KEFlexOffer, KEFlexPriceOffer
from tm.modules.ke_interaction.interactions.dam_model import MarketType


def get_price():
    #     TODO: get price from dt
    return 10.0 + random.random()*10


def process_flex_offers(offers: List[KEFlexOffer], kb_id) -> List[KEFlexPriceOffer]:
    from tm.core.db.postgresql import dao_manager
    grouped_offers: Dict[str, List[KEFlexOffer]] = defaultdict(list)
    prices_offers: List[KEFlexPriceOffer] = []
    for offer in offers:
        grouped_offers[offer.asset_manager].append(offer)
    for asset_uri, offers in grouped_offers.items():
        for offer in offers:
            market = dao_manager.market_api.get_market(market_uri=offer.market.n3())
            if market is None:
                market = EnergyMarket(market_uri=offer.market.n3(), market_name=offer.market.n3(),
                                      market_type=MarketType.CAPACITY.value.name)
                market = dao_manager.market_api.save_market(market=market)
            flex_offer = SplitURIBase.uri_append_ref(URIRef(kb_id), "offer")
            price = get_price()
            d = {**vars(offer), "flex_offer": flex_offer}
            price_offer = KEFlexPriceOffer(
                **d, flex_dp=offer.dp, flex_dpr=offer.dpr, flex_value=offer.value,
                price_dp=SplitURIBase.uri_append_ref(offer.flex_profile, "price_dp"),
                price_dpr=SplitURIBase.uri_append_ref(offer.flex_profile, "price_dpr"),
                price_value=Literal(price)
            )
            prices_offers.append(price_offer)
            price_offer.market.n3()

            dao_manager.offer_dao.add_asset_offer(
                market_offer=MarketOffer.init(market_id=market.market_id, asset_uri=asset_uri, offer=price_offer,
                                              ts=price_offer.ts_ms))
    return prices_offers


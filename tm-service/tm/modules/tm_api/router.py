from typing import List, Optional

from fastapi import APIRouter

from tm.models.market import EnergyMarket, MarketOffer
from tm.models.market_offer import RangeInfo, EnergyMarketOfferDAO, EnergyMarketOffer, \
    EnergyMarketOfferInfoResponse
from tm.utils import TimeSpan

router = APIRouter(prefix="")


@router.get("/market")
async def list_markets() -> List[EnergyMarket]:
    from tm.modules.tm_api import service
    return service.list_markets()


@router.get("/current/offerinfo")
async def get_market_current_offer_info(granularity: Optional[int] = None) -> List[EnergyMarketOfferInfoResponse]:
    from tm.modules.tm_api import service

    return [EnergyMarketOfferInfoResponse.init(em=em) for em in
            service.list_current_offer_info(market_id=None, granularity=granularity)]


@router.get("/current/offer")
async def get_market_current_offer(granularity: Optional[int] = None) -> List[EnergyMarketOffer]:
    from tm.modules.tm_api import service

    return service.list_current_offer(market_id=None, granularity=granularity)


@router.get("/current/assetoffer")
async def get_market_current_offer(asset_uri: Optional[str] = None) -> List[MarketOffer]:
    from tm.modules.tm_api import service

    return service.get_asset_offer(asset_uri=asset_uri)


@router.get("/current/notifications", description="get current ke notifications")
async def get_current_ke_notification():
    from tm.modules.tm_api.service import get_current_notifications
    return get_current_notifications()


@router.get("/market/{market_id}/offerinfo")
async def get_market_offer_info(market_id: int, ts_from: Optional[int] = None, ts_to: Optional[int] = None,
                                granularity: Optional[int] = None) -> List[EnergyMarketOfferInfoResponse]:
    from tm.modules.tm_api import service
    # TODO: test
    if ts_from is None and ts_to is None:
        ts = None
    else:
        ts = TimeSpan(ts_from=ts_from, ts_to=ts_to)
        return [EnergyMarketOfferInfoResponse.init(em=em) for em in
                service.list_offer_info(market_id=market_id, ts=ts, granularity=granularity)]


@router.get("/market/{market_id}/offer")
async def get_market_offer(market_id: int, ts_from: Optional[int] = None, ts_to: Optional[int] = None,
                           granularity: Optional[int] = None) -> List[EnergyMarketOffer]:
    from tm.modules.tm_api import service
    ts = TimeSpan(ts_from=ts_from, ts_to=ts_to)
    return service.list_offer(market_id=market_id, ts=ts, granularity=granularity)


@router.get("/offer/{offer_id}")
async def get_offer(offer_id: int) -> List[EnergyMarketOfferDAO]:
    from tm.modules.tm_api import service
    return service.get_offer(offer_id=offer_id)


@router.get("/range")
async def get_range(min_value: Optional[float] = None, max_value: Optional[float] = None) -> Optional[RangeInfo]:
    from tm.modules.tm_api import service
    return service.get_range(min_value=min_value, max_value=max_value)


@router.post("/range")
async def add_range(min_value: Optional[float] = None, max_value: Optional[float] = None) -> RangeInfo:
    from tm.modules.tm_api import service
    return service.add_range(min_value=min_value, max_value=max_value)

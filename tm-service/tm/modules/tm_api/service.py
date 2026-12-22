from typing import List, Optional
from zoneinfo import ZoneInfo

from tm.models.capacity_market import CapacityNotification
from tm.models.market import EnergyMarket, MarketOffer
from tm.models.market_offer import EnergyMarketOfferInfo, RangeInfo, EnergyMarketOfferDAO, EnergyMarketOffer
from tm.utils import TimeSpan


def list_markets() -> List[EnergyMarket]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.market_api.list_market()


def list_offer_info(market_id, ts: Optional[TimeSpan], granularity: Optional[int] = None,
                    sequence: Optional[str] = None) \
        -> List[EnergyMarketOfferInfo]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.list_offer_info(market_id=market_id, ts=ts, isp_unit=granularity, sequence=sequence)


def list_current_offer_info(market_id: Optional[int], granularity: Optional[int] = None, sequence: Optional[str] = None) \
        -> List[EnergyMarketOfferInfo]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.list_current_offer_info(market_id=market_id, isp_unit=granularity, sequence=sequence)


def list_offer(market_id: int, ts: TimeSpan, granularity: Optional[int] = None) -> List[EnergyMarketOffer]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.list_market_offer(ts=ts, market_id=market_id, isp_unit=granularity)


def get_offer(offer_id: int) -> List[EnergyMarketOfferDAO]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.get_market_offer(offer_id=offer_id)


def list_current_offer(market_id: Optional[int], granularity: Optional[int] = None) -> List[EnergyMarketOffer]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.list_current_market_offer(market_id=market_id, isp_unit=granularity)


def get_asset_offer(asset_uri: Optional[str]) -> List[MarketOffer]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.get_current_asset_offer(asset_uri=asset_uri)


def get_current_notifications() -> List[CapacityNotification]:
    from tm.core.db.postgresql import dao_manager
    from tm.core import app_settings
    return dao_manager.capacity_notification_api.get_recent(tz=app_settings.zone_info())


def get_range(min_value: Optional[float] = None, max_value: Optional[float] = None) -> Optional[RangeInfo]:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.get_range(min_value=min_value, max_value=max_value)


def add_range(min_value: Optional[float] = None, max_value: Optional[float] = None) -> RangeInfo:
    from tm.core.db.postgresql import dao_manager
    return dao_manager.offer_dao.add_range(RangeInfo(min_value=min_value, max_value=max_value))

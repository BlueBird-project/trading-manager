from abc import abstractmethod
from typing import List, Optional

from effi_onto_tools.db.dao import DAO

from tm.models.market import EnergyMarket, LastOfferTS


class MarketAPI(DAO):
    def __init__(self, table_prefix: str):
        super(MarketAPI, self).__init__(table_prefix=table_prefix)

    @abstractmethod
    def save_market(self, market: EnergyMarket) -> EnergyMarket:
        pass
    @abstractmethod
    def update_market(self, market: EnergyMarket) -> EnergyMarket:
        pass

    @abstractmethod
    def list_market(self, ) -> List[EnergyMarket]:
        pass

    @abstractmethod
    def list_subscribed_market(self, ) -> List[EnergyMarket]:
        pass

    @abstractmethod
    def get_market(self, market_uri: str) -> Optional[EnergyMarket]:
        pass

    @abstractmethod
    def get_market_by_id(self, market_id: int) -> Optional[EnergyMarket]:
        pass

    @abstractmethod
    def set_subscribe(self, market_id: int, subscribe: bool) -> bool:
        pass

    @abstractmethod
    def get_offer_last_ts(self, ) -> List[LastOfferTS]:
        pass

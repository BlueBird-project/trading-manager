from dataclasses import dataclass
from typing import Optional, Any

from ke_client.utils import time_utils, to_json
from pydantic import BaseModel
from rdflib import URIRef


class EnergyMarket(BaseModel):
    market_id: Optional[int] = None
    market_uri: str
    market_name: Optional[str] = None
    market_type: Optional[str] = None
    market_description: Optional[str] = None
    market_location: Optional[str] = None
    isp_unit: Optional[int] = None
    isp_len: Optional[int] = None
    update_ts: Optional[int] = None
    subscribe: Optional[bool] = None
    ext: Optional[str] = None


class LastOfferTS(BaseModel):
    market_id: int
    market_uri: str
    subscribe: Optional[int]
    ts: Optional[int]


@dataclass
class MarketOffer:
    market_id: int
    ts: int
    asset_manager_uri: str
    offer: str

    @staticmethod
    def init(market_id: int, asset_uri: URIRef, offer: Any, ts: Optional[int]) -> 'MarketOffer':
        if ts is None:
            ts = time_utils.current_timestamp()
        return MarketOffer(market_id=market_id, asset_manager_uri=asset_uri, ts=ts, offer=to_json(offer))

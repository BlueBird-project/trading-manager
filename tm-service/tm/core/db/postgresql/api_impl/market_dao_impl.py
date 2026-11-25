from typing import List, Optional

from effi_onto_tools.db.postgresql.connection_wrapper import ConnectionWrapper

from tm.core.db.api.market import MarketAPI
from tm.models.market import EnergyMarket, LastOfferTS


class MarketQueries:
    LIST_MARKET = """SELECT "market_id","market_uri", "market_name", "market_type", 
    "market_description", "market_location", "isp_unit", "isp_len","subscribe", "update_ts", "ext"
    FROM "${table_prefix}market_details"    """
    LIST_SUBSCRIBED_MARKET = """SELECT "market_id","market_uri", "market_name", "market_type", 
    "market_description", "market_location", "isp_unit", "isp_len","subscribe", "update_ts", "ext"
    FROM "${table_prefix}market_details"  WHERE "subscribe"   """
    SELECT_MARKET_BY_URI = """SELECT "market_id","market_uri", "market_name", "market_type", 
    "market_description", "market_location", "isp_unit", "isp_len","subscribe", "update_ts", "ext"
    FROM "${table_prefix}market_details" WHERE market_uri = :market_uri   """
    SELECT_MARKET_BY_ID = """SELECT "market_id","market_uri", "market_name", "market_type", 
    "market_description", "market_location", "isp_unit", "isp_len","subscribe", "update_ts", "ext"
    FROM "${table_prefix}market_details" WHERE market_id = :market_id   """

    INSERT_MARKET = """INSERT INTO "${table_prefix}market_details" 
    ("market_uri", "market_name", "market_type", "market_description", "market_location","subscribe",
     "isp_unit", "isp_len", "update_ts", "ext") 
     VALUES (:market_uri,:market_name,:market_type, :market_description, :market_location,:subscribe,
     :isp_unit,:isp_len,extract(epoch from now()) * 1000,:ext)
    ON CONFLICT ("market_uri" ) DO UPDATE
    SET update_ts = extract(epoch from now()) * 1000, market_name=EXCLUDED.market_name , 
     market_type=EXCLUDED.market_type ,  market_description=EXCLUDED.market_description ,
       market_location=EXCLUDED.market_location , isp_unit=EXCLUDED.isp_unit , 
        isp_len=EXCLUDED.isp_len ,  ext=EXCLUDED.ext  
        """
    # ON CONFLICT ("market_uri" ) DO UPDATE
    # SET update_ts = extract(epoch from now()) * 1000, date_str= EXCLUDED.date_str,
    # isp_len= EXCLUDED.isp_len,  cost_mwh= EXCLUDED.cost_mwh
    SET_MARKET_SUBSCRIBE = """UPDATE "${table_prefix}market_details"  set "subscribe" = :subscribe
     WHERE "market_id" = :market_id"""
    SELECT_MAX_DATE = """SELECT md."market_id" ,md."market_uri" ,md."subscribe" , MAX(od."ts") as "ts" 
        FROM  "${table_prefix}market_details" md 
        LEFT JOIN "${table_prefix}offer_details" od on od."market_id" = md.market_id GROUP BY md.market_id
    """


class MarketAPIImpl(MarketAPI):
    def __init__(self, table_prefix: str):
        super(MarketAPI, self).__init__(table_prefix=table_prefix)
        self.queries: MarketQueries = self.build_queries(MarketQueries)

    def save_market(self, market: EnergyMarket) -> EnergyMarket:
        with ConnectionWrapper() as conn:
            inserted_id = conn.insert(q=self.queries.INSERT_MARKET, args=vars(market),
                                      return_id_col="market_id")
            if inserted_id is None:
                raise ValueError(f"Market not saved: {market.__dict__}")
            market.market_id = inserted_id
            return market

    def update_market(self, market: EnergyMarket) -> EnergyMarket:
        with ConnectionWrapper() as conn:
            inserted_id = conn.insert(q=self.queries.INSERT_MARKET, args=vars(market),
                                      return_id_col="market_id")
            if inserted_id is None:
                raise ValueError(f"Market not saved: {market.__dict__}")
            assert market.market_id == inserted_id
            return market

    def list_market(self) -> List[EnergyMarket]:
        with ConnectionWrapper() as conn:
            args = {}
            markets = conn.select(q=self.queries.LIST_MARKET, args=args, obj_type=EnergyMarket)
            return markets

    def list_subscribed_market(self) -> List[EnergyMarket]:
        with ConnectionWrapper() as conn:
            args = {}
            markets = conn.select(q=self.queries.LIST_SUBSCRIBED_MARKET, args=args, obj_type=EnergyMarket)
            return markets

    def get_market(self, market_uri: str) -> Optional[EnergyMarket]:
        with ConnectionWrapper() as conn:
            args = {"market_uri": market_uri}
            market = conn.get(q=self.queries.SELECT_MARKET_BY_URI, args=args, obj_type=EnergyMarket)
            return market

    def get_market_by_id(self, market_id: int) -> Optional[EnergyMarket]:
        with ConnectionWrapper() as conn:
            args = {"market_id": market_id}
            market = conn.get(q=self.queries.SELECT_MARKET_BY_ID, args=args, obj_type=EnergyMarket)
            return market

    def set_subscribe(self, market_id: int, subscribe: bool) -> bool:
        with ConnectionWrapper() as conn:
            return conn.update(self.queries.SET_MARKET_SUBSCRIBE,
                               {'market_id': market_id, "subscribe": subscribe}) == 1

    def get_offer_last_ts(self, ) -> List[LastOfferTS]:
        with ConnectionWrapper() as conn:
            res = conn.select(q=self.queries.SELECT_MAX_DATE, args={}, obj_type=LastOfferTS)
            return res

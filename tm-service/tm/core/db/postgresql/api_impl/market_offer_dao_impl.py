from typing import List, Optional, Dict

from effi_onto_tools.db.postgresql.connection_wrapper import ConnectionWrapper

from tm.core.db.api.market_offer_dao import MarketOfferAPI
from tm.core.db.postgresql.api_impl import QueryObject
from tm.models.market import MarketOffer
from tm.models.market_offer import EnergyMarketOfferInfo, RangeInfo, EnergyMarketOfferDAO, EnergyMarketOffer
from tm.utils import TimeSpan


class MarketOfferQueries:
    # TODO add override option for market offer , real offer > forecast offer
    LIST_OFFER_INFO = """SELECT "offer_id","market_id", "ts", "date_str",
     "offer_uri","range_id","sequence",  "isp_unit", "isp_len", "update_ts", "ext" 
      FROM "${table_prefix}offer_details" 
       WHERE  
         ( coalesce(:ts_from<= ("ts" + "isp_unit"::bigint * 60000 *isp_len::bigint),TRUE) and  coalesce(:ts_to>="ts",TRUE))
        and COALESCE("isp_unit"=:isp_unit,TRUE  )
       AND COALESCE(market_id = :market_id,TRUE)    AND COALESCE(sequence = :sequence,TRUE)
       ORDER BY "market_id","sequence" desc , "ts" asc
        """
    LIST_CURRENT_OFFER_INFO = """SELECT "offer_id","market_id", "ts", "date_str",
     "offer_uri","range_id","sequence",  "isp_unit", "isp_len", "update_ts", "ext" 
      FROM "${table_prefix}offer_details" as offer_details
      JOIN ( 
        SELECT max("ts") as max_ts , offer_details.market_id _m_id , offer_details.sequence _seq
        FROM "${table_prefix}offer_details"   as offer_details
        WHERE COALESCE(:market_id = offer_details.market_id,TRUE) 
        AND ( :sequence is NULL OR  :sequence = offer_details.sequence ) 
        group by offer_details.market_id , offer_details.sequence
      ) _max_t ON _max_t.max_ts = offer_details."ts" and offer_details.market_id = _max_t._m_id 
       and (offer_details.sequence = _max_t._seq or (offer_details.sequence is null and  _max_t._seq is null) )
       WHERE        COALESCE("isp_unit"=:isp_unit,TRUE  ) 
       ORDER BY "market_id","sequence" desc , "ts" asc
        """
    GET_MAX_TS = """SELECT max("ts") as ts FROM "${table_prefix}offer_details"  
      WHERE COALESCE("isp_unit"=:isp_unit,TRUE  ) AND COALESCE(market_id = :market_id,TRUE) 
        AND COALESCE(sequence = :sequence,TRUE)
        """
    SELECT_MARKET_OFFER_INFO_BY_URI = """SELECT "offer_id","market_id", "ts", "date_str",
     "offer_uri","range_id","sequence",  "isp_unit", "isp_len", "update_ts", "ext" 
      FROM "${table_prefix}offer_details"  WHERE offer_uri = :offer_uri   """

    INSERT_MARKET_OFFER_DETAILS = """  INSERT INTO "${table_prefix}offer_details" 
    ("market_id", "ts", "date_str", "offer_uri","range_id","sequence", "isp_unit", "isp_len", "update_ts", "ext")
    VALUES (:market_id, :ts, :date_str, :offer_uri,:range_id,:sequence, :isp_unit, :isp_len,
     extract(epoch from now()) * 1000, NULL)   """
    # TODO: on conflixt
    # ON CONFLICT ("market_uri" ) DO UPDATE
    # SET update_ts = extract(epoch from now()) * 1000, date_str= EXCLUDED.date_str,
    # isp_len= EXCLUDED.isp_len,  cost_mwh= EXCLUDED.cost_mwh
    INSERT_RANGE = """INSERT INTO "${table_prefix}consumption_range" ("min_value", "max_value")
    VALUES (:min_value, :max_value) """
    # TODO: get range depraceted? look at select range
    GET_RANGE = """SELECT "range_id","min_value", "max_value"  FROM "${table_prefix}consumption_range" 
    WHERE ((:min_value is NULL and "min_value" is NULL) or (:min_value=min_value) )
     AND  ((:max_value is NULL and "max_value" is NULL) or (:max_value=max_value) )  """

    SELECT_RANGE = """SELECT "range_id","min_value", "max_value"  FROM "${table_prefix}consumption_range" 
    WHERE ( (:max_value is NULL) or  ( "min_value" is NULL or "min_value" < :max_value) )
     AND  ( (:min_value is NULL) or ( "max_value" is NULL or "max_value" > :min_value) )  """

    GET_MARKET_OFFER_BY_OFFER_ID = """SELECT "offer_id", "isp_start",    "cost_mwh", "ts", "isp_len"
      FROM "${table_prefix}market_offer"  WHERE offer_id = :offer_id
       """
    LIST_MARKET_OFFER = """SELECT offer."offer_id", offer."isp_start", 
      offer."cost_mwh", offer."ts", offer."isp_len", offer_info.range_id,offer_info.sequence
      FROM "${table_prefix}market_offer" offer  
      JOIN "${table_prefix}offer_details"  offer_info  on offer.offer_id = offer_info.offer_id 
      WHERE offer_info.market_id =:market_id 
      AND ( coalesce(:ts_from<=(offer."ts" + offer_info."isp_unit"::bigint * 60000 *offer.isp_len::bigint),TRUE) 
            and  coalesce(:ts_to>=offer."ts",TRUE) )
      and COALESCE(offer_info."isp_unit"=:isp_unit,TRUE )  
       ORDER BY offer_info.market_id , offer_info.sequence desc, offer."ts" asc """
    LIST_CURRENT_MARKET_OFFER = """SELECT offer."offer_id", offer."isp_start", 
      offer."cost_mwh", offer."ts", offer."isp_len", offer_details.range_id,offer_details.sequence
      FROM "${table_prefix}market_offer" offer  
      JOIN "${table_prefix}offer_details"  offer_details  on offer.offer_id = offer_details.offer_id  
      JOIN ( 
        SELECT max("ts") as max_ts , offer_details.market_id _m_id , offer_details.sequence _seq
        FROM "${table_prefix}offer_details"   as offer_details
        WHERE COALESCE(:market_id = offer_details.market_id,TRUE) AND ( :sequence is NULL OR  :sequence = offer_details.sequence ) 
        group by offer_details.market_id , offer_details.sequence
      ) _max_t ON _max_t.max_ts = offer_details."ts" and offer_details.market_id = _max_t._m_id 
       and (offer_details.sequence = _max_t._seq or (offer_details.sequence is null and  _max_t._seq is null) ) 
      WHERE   COALESCE(offer_details."isp_unit"=:isp_unit,TRUE )  
       ORDER BY offer_details.market_id , offer_details.sequence desc, offer."ts" asc """

    INSERT_MARKET_OFFER = """ INSERT INTO "${table_prefix}market_offer" 
        ("offer_id", "isp_start",  "cost_mwh", "ts", "isp_len")
        VALUES (:offer_id, :isp_start,  :cost_mwh, :ts, :isp_len)   """

    DELETE_MARKET_OFFER = """ DELETE FROM "${table_prefix}market_offer"  WHERE offer_id=:offer_id  """


class AssetMarketOfferQueries(QueryObject):
    __PROJECTION__ = """   ${table_alias}."market_id",  ${table_alias}."asset_manager_uri",   ${table_alias}."ts",
    ${table_alias}."offer" """
    __TABLE_NAME__ = "asset_market_offer"
    # LIST = """SELECT ${projection}  FROM "${table_prefix}${table_name}" as ${table_alias} """
    SELECT_CURRENT_MARKET = """SELECT ${projection}  FROM ${table_prefix}${table_name} as ${table_alias}
    JOIN ( SELECT max(ts) as max_ts , "asset_manager_uri" FROM "${table_prefix}${table_name}"
          WHERE COALESCE(asset_manager_uri = :asset_manager_uri, TRUE) GROUP BY  "asset_manager_uri" ) _t 
          on _t.max_ts= ${table_alias}.ts AND _t.asset_manager_uri = ${table_alias}.asset_manager_uri 
        """

    INSERT = """INSERT INTO "${table_prefix}${table_name}"
         (  "market_id","asset_manager_uri","ts","offer"  )
         VALUES (:market_id, :asset_manager_uri, :ts, :offer) 
           ON CONFLICT ( "asset_manager_uri", "ts") DO UPDATE SET   "ts"=EXCLUDED.ts ,   offer=EXCLUDED.offer 
           """


class MarketOfferAPIImpl(MarketOfferAPI):
    def __init__(self, table_prefix: str):
        super(MarketOfferAPI, self).__init__(table_prefix=table_prefix)
        self.queries: MarketOfferQueries = self.build_queries(MarketOfferQueries)
        self.asset_offer_queries: AssetMarketOfferQueries = AssetMarketOfferQueries.build(table_prefix=table_prefix)

    def register_offer(self, market_offer: EnergyMarketOfferInfo) -> EnergyMarketOfferInfo:
        with ConnectionWrapper() as conn:
            inserted_id = conn.insert(q=self.queries.INSERT_MARKET_OFFER_DETAILS, args=vars(market_offer),
                                      return_id_col="offer_id")
            if inserted_id is None:
                raise ValueError(f"Market offer not saved: {market_offer.__dict__}")
            market_offer.offer_id = inserted_id
            return market_offer

    def list_offer_info(self, ts: Optional[TimeSpan], market_id: Optional[int] = None,
                        isp_unit: Optional[int] = None, sequence: Optional[str] = None) -> List[EnergyMarketOfferInfo]:
        with ConnectionWrapper() as conn:
            if ts is None:
                t = conn.get(q=self.queries.GET_MAX_TS,
                             args={"isp_unit": isp_unit, "market_id": market_id, "sequence": sequence}, raw=True)
                if t is None:
                    return []
                args = {"ts_from": t[0], "ts_to": t[0], "isp_unit": isp_unit, "market_id": market_id,
                        "sequence": sequence}
            else:

                args = {"ts_from": ts.ts_from, "ts_to": ts.ts_to, "isp_unit": isp_unit, "market_id": market_id,
                        "sequence": sequence}
            offers = conn.select(q=self.queries.LIST_OFFER_INFO, args=args, obj_type=EnergyMarketOfferInfo)
            return offers

    def list_current_offer_info(self, market_id: Optional[int] = None,
                                isp_unit: Optional[int] = None, sequence: Optional[str] = None) -> (
            List)[EnergyMarketOfferInfo]:
        with ConnectionWrapper() as conn:
            args = {"isp_unit": isp_unit, "market_id": market_id, "sequence": sequence}
            offers = conn.select(q=self.queries.LIST_CURRENT_OFFER_INFO, args=args, obj_type=EnergyMarketOfferInfo)
            return offers

    def get_offer_info(self, offer_uri: str) -> EnergyMarketOfferInfo:
        with ConnectionWrapper() as conn:
            args = {"offer_uri": offer_uri}
            offer = conn.get(q=self.queries.SELECT_MARKET_OFFER_INFO_BY_URI, args=args, obj_type=EnergyMarketOfferInfo)
            return offer

    def add_range(self, range_info: RangeInfo) -> RangeInfo:
        with ConnectionWrapper() as conn:
            inserted_id = conn.insert(q=self.queries.INSERT_RANGE, args=vars(range_info),
                                      return_id_col="range_id")
            if inserted_id is None:
                raise ValueError(f"Range not saved: {range_info.__dict__}")
            range_info.range_id = inserted_id
            return range_info

    def get_range(self, min_value: Optional[float] = None, max_value: Optional[float] = None) -> Optional[RangeInfo]:
        with ConnectionWrapper() as conn:
            args = {"min_value": min_value, "max_value": max_value}
            range_info = conn.get(q=self.queries.GET_RANGE, args=args, obj_type=RangeInfo)
            return range_info

    def list_range(self, min_value: Optional[float] = None, max_value: Optional[float] = None) -> List[RangeInfo]:
        with ConnectionWrapper() as conn:
            args = {"min_value": min_value, "max_value": max_value}
            range_info = conn.select(q=self.queries.SELECT_RANGE, args=args, obj_type=RangeInfo)
            return range_info

    def add_offer(self, market_offer_items: List[EnergyMarketOfferDAO]) -> List[Dict]:
        with ConnectionWrapper() as conn:
            inserted = conn.insert_batch(q=self.queries.INSERT_MARKET_OFFER,
                                         arg_list=[vars(mo) for mo in market_offer_items],
                                         return_id_col=["offer_id", "isp_start", "cost_mwh", "isp_len"],
                                         fail_safe=False)

            return [{k: v for k, v in zip(["offer_id", "isp_start", "cost_mwh", "isp_len"], r)} for r in inserted]

    def clear_market_offer(self, offer_id) -> int:
        with ConnectionWrapper() as conn:
            deleted = conn.update(q=self.queries.DELETE_MARKET_OFFER,
                                  args={"offer_id": offer_id})

            return deleted

    def list_market_offer(self, ts: TimeSpan, market_id: Optional[int] = None,
                          isp_unit: Optional[int] = None) -> List[EnergyMarketOffer]:
        with ConnectionWrapper() as conn:
            args = {"ts_from": ts.ts_from, "ts_to": ts.ts_to, "isp_unit": isp_unit, "market_id": market_id}
            offers = conn.select(q=self.queries.LIST_MARKET_OFFER, args=args, obj_type=EnergyMarketOffer)

            return offers

    def list_current_market_offer(self, market_id: Optional[int] = None, isp_unit: Optional[int] = None,
                                  sequence: Optional[str] = None) -> List[EnergyMarketOffer]:
        with ConnectionWrapper() as conn:
            args = {"isp_unit": isp_unit, "market_id": market_id, "sequence": sequence}
            offers = conn.select(q=self.queries.LIST_CURRENT_MARKET_OFFER, args=args, obj_type=EnergyMarketOffer)

            return offers

    def get_market_offer(self, offer_id: int) -> List[EnergyMarketOfferDAO]:
        with ConnectionWrapper() as conn:
            args = {"offer_id": offer_id}
            offer = conn.select(q=self.queries.GET_MARKET_OFFER_BY_OFFER_ID, args=args, obj_type=EnergyMarketOfferDAO)
            return offer

    def add_asset_offer(self, market_offer: MarketOffer, ) -> Optional[MarketOffer]:
        with ConnectionWrapper() as conn:
            insert_count = conn.insert(q=self.asset_offer_queries.INSERT, args=vars(market_offer))
            if insert_count > 0:
                return market_offer
            return None

    def get_current_asset_offer(self, asset_uri: Optional[str] = None) -> List[MarketOffer]:
        with ConnectionWrapper() as conn:
            res = conn.select(q=self.asset_offer_queries.SELECT_CURRENT_MARKET, args={"asset_manager_uri": asset_uri},
                              obj_type=MarketOffer)

            return res

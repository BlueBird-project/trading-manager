from typing import List, Optional, Dict, Any

from fastapi import APIRouter
from ke_client.utils import time_utils

from bc5_sc.modules.ke_interaction.interactions.tm_model import TMInfo
from bc5_sc.modules.pilot.api import PilotAPI

ki_router = APIRouter(prefix="", tags=["KI"])


@ki_router.get("/tm", response_description="returns List[TOUPrice]",
               description="Get current tm")
async def tm_info() -> TMInfo:
    from bc5_sc.modules.ke_interaction.service.tm_service import TradingManager
    return TradingManager.instance()


@ki_router.get("/fm/power", description="Get current price timeseries metadata ")
async def tou_offer_info(ts_from: Optional[int] = None, ts_to: Optional[int] = None) -> list[Dict]:
    if ts_to is None:
        ts_to = time_utils.current_timestamp()
    if ts_from is None:
        ts_from = ts_to - 7 * 24 * 3600 * 1000
    return PilotAPI().get_power(ts_from=ts_from, ts_to=ts_to)

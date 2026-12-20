from typing import Optional, Union

from ke_client import BindingsBase, ki_object, OptionalLiteral
from rdflib import URIRef, Literal

from ke_client.utils import time_utils


@ki_object("baseline-request", allow_partial=True)
class BaselineDateRequest(BindingsBase):
    market: URIRef = URIRef("http://bluebird.com/capacity-market/pl")
    asset_manager: URIRef
    # my timeseries uri
    ts_uri: URIRef
    ts_baseline_from: Literal
    ts_baseline_to: Literal
    baseline_interval_uri: URIRef

    @property
    def baseline_from_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_baseline_from)

    @property
    def baseline_to_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_baseline_to)


@ki_object("flex-demand")
class KECapacityNotification(BindingsBase):
    asset_manager: URIRef
    flex_instruction: URIRef
    flex_request: URIRef
    flex_profile: URIRef
    power_limit: URIRef
    ts: Literal
    max_consumption: URIRef
    max_consumption_value: Literal

    @property
    def ts_ms(self):
        return time_utils.xsd_to_ts(self.ts)


@ki_object("flex-demand", allow_partial=True)
class KECapacityNotificationQuery(BindingsBase):
    flex_instruction: Optional[URIRef] = None


@ki_object("flex-request")
class KEFlexRequest(BindingsBase):
    market: URIRef
    flex_request: URIRef
    offer_period: URIRef
    ts: Literal
    ts_date_from: Literal
    ts_date_to: Literal


@ki_object("baseline-request", allow_partial=True)
class BaselineDateRequest(BindingsBase):
    market: URIRef = URIRef("http://bluebird.com/capacity-market/pl")
    asset_manager: URIRef
    # my timeseries uri
    ts_uri: URIRef
    ts_baseline_from: Literal
    ts_baseline_to: Literal
    baseline_interval_uri: URIRef

    @property
    def baseline_from_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_baseline_from)

    @property
    def baseline_to_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_baseline_to)


@ki_object("baseline-request")
class BaselineDateResponse(BaselineDateRequest):
    baseline_ts_uri: URIRef
    ts_uri: URIRef
    day_interval_uri: URIRef
    ts_day_from: Literal
    ts_day_to: Literal

    @property
    def from_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_day_from)

    @property
    def to_ts(self) -> int:
        return time_utils.xsd_to_ts(self.ts_day_to)


@ki_object("baseline")
class BaselineRequest(BindingsBase):
    ts_uri: URIRef
    asset_manager: URIRef
    dp: URIRef
    ts: Literal
    dpr: URIRef
    value: OptionalLiteral

    @property
    def ts_ms(self):
        return time_utils.xsd_to_ts(self.ts)

    def get_value(self):
        return self.convert_value(self.value, float)


@ki_object("baseline-response")
class Baseline(BindingsBase):
    ts_uri: URIRef
    dp_baseline: URIRef
    ts: Literal
    dpr_baseline: URIRef
    value_baseline: Union[URIRef, Literal, None]


###################################
@ki_object("flex-offer")
class KEFlexOffer(BindingsBase):
    market: URIRef
    flex_request: URIRef
    flex_offer: URIRef
    asset_manager: URIRef
    flex_profile: URIRef
    profile_price: Optional[URIRef] = None
    price: OptionalLiteral = None
    dp: URIRef
    ts: Literal
    dpr: URIRef
    value: Literal

    @property
    def ts_ms(self) -> int:
        return time_utils.xsd_to_ts(self.ts)

    # def rdf_parse(self) -> FlexOffer:
    #     return FlexOffer(
    #         flex_request_uri=self.flex_request.n3(), asset_manager_uri=self.asset_manager.n3(),
    #         flex_profile_uri=self.flex_profile.n3(), profile_price_uri=self.profile_price.n3(),
    #         flex_price=self.convert_value(self.price, float),
    #         ts=time_utils.xsd_to_ts(self.ts), flex_value=self.convert_value(self.value, float))

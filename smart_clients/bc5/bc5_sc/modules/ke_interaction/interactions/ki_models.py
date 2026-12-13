from ke_client import ki_split_uri, SplitURIBase


@ki_split_uri(uri_template="http://ubflex.bluebird.eu/interval/${ts_from}/${ts_to}")
class KETimeIntervalUri(SplitURIBase):
    ts_from: int
    ts_to: int


@ki_split_uri(uri_template="https://ubflex.bluebird.eu/period_${minutes}")
class DurationURI(SplitURIBase):
    minutes: int

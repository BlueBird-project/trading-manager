from typing import List
from zoneinfo import ZoneInfo

from effi_onto_tools.utils import DictBaseSettings
from ke_client import KEClient
from pydantic import Field
from pydantic_settings import SettingsConfigDict

__TIME_ZONE__ = ZoneInfo("Europe/Warsaw")

from bc5_sc import app_args


class APPSettings(DictBaseSettings):
    logging_conf_path: str = Field(default="./resources/logging.ini")
    use_scheduler: bool = Field(default=False)
    use_rest_api: bool = Field(default=True)
    use_ke_api: bool = Field(default=False)
    time_zone: str = Field(default="UTC")
    # logging_out_path: str = Field(default="./resources/logging.ini")
    # ke_config_path: str = Field(default="./resources/ke_config.yaml")
    home_assistant_endpoint: str = Field(default="localhost:8125")
    home_assistant_token: str = Field(default="")
    power_entities: List[str] = Field(default=[])
    model_config = SettingsConfigDict(env_prefix='APP_', env_file=DictBaseSettings.env_path(),
                                      env_file_encoding="utf-8")

    @classmethod
    def load(cls, **kwargs):
        return super().load(app_args.config_path, "APP".lower())

    def zone_info(self):
        return ZoneInfo(self.time_zone)


app_settings: APPSettings = APPSettings.load()

smart_client: KEClient
_smart_client_initialized = False


def init_sc(env_path: str = ".env"):
    global smart_client
    global _smart_client_initialized
    if _smart_client_initialized:
        return smart_client
    import ke_client

    ke_client.VERIFY_SERVER_CERT = False
    ke_client.ENV_FILE = env_path
    from bc5_sc.core.smart_client import setup_ke
    setup_ke()
    from ke_client import KEClient
    import logging
    ki_client: KEClient = KEClient.build(logger=logging.getLogger())
    smart_client = ki_client
    _smart_client_initialized = True
    return smart_client

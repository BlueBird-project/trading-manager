from typing import Optional, List
from zoneinfo import ZoneInfo

from effi_onto_tools.utils import DictBaseSettings
from pydantic import Field
from pydantic_settings import SettingsConfigDict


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
        from bc5_sc.core import app_args
        return super().load(app_args.config_path, "APP".lower())

    def zone_info(self):
        return ZoneInfo(self.time_zone)


class ServiceSettings(DictBaseSettings):
    port: int = Field(default=8080)
    host: str = Field(default="0.0.0.0")
    root_path: str = Field(default="/")
    name: Optional[str] = Field(default="DEFAULT_SERVICE")
    model_config = SettingsConfigDict(env_prefix='SERVICE_', env_file=DictBaseSettings.env_path(),
                                      env_file_encoding="utf-8")

    @classmethod
    def load(cls, **kwargs):
        from bc5_sc.core import app_args
        return super().load(app_args.config_path, "SERVICE".lower())

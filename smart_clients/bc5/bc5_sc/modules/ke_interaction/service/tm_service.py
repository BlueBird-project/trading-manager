
from bc5_sc.modules.ke_interaction.interactions.tm_model import TMInfo


class TradingManager:
    tm: TMInfo = None

    @classmethod
    def set_tm(cls, tm: TMInfo):
        cls.tm = tm

    @classmethod
    @property
    def instance(cls):
        if cls.tm is None:
            raise ValueError("Trading manager instance is not set")
        return cls.tm

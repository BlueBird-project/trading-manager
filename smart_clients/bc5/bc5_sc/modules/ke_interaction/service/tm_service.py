from bc5_sc.modules.ke_interaction.interactions.tm_model import TMInfo


class TradingManager:
    tm: TMInfo = None

    @classmethod
    def set_tm(cls, tm: TMInfo):
        print(f"Observed TM : {tm}")
        cls.tm = tm

    @classmethod
    def instance(cls) -> TMInfo:
        if cls.tm is None:
            raise ValueError("Trading manager instance is not set")
        return cls.tm

from time import sleep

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



def set_tm():
    """
    Find trading manager in the KE
    :return:
    """

    from bc5_sc.modules.ke_interaction.interactions.tm_interactions import find_tm
    tm_info_list = find_tm()
    if len(tm_info_list) < 1:
        print("Error: no tm")
        sleep(60)
        return False
    else:
        _tm = tm_info_list[0]
        TradingManager.set_tm(tm=_tm)
        print(f"TM : {_tm}")
        return True

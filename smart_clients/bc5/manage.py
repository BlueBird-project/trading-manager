################################################
# load env files :
# ./resources/.env
# ./resources/env/.env.fm
# then run: ./examples/fm_ki.py -c ./examples/config.yaml
################################################
import logging
from asyncio import sleep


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
        from bc5_sc.modules.ke_interaction.service.tm_service import TradingManager
        TradingManager.set_tm(tm=_tm)
        print(f"TM : {_tm}")
        return True


if __name__ == "__main__":
    ###
    # setup configurations
    ###
    import bc5_sc.core as core
    import bc5_sc
    import bc5_sc.core.config as config

    app_args: core.AppArgs = core.app_configure()

    core.set_logging()
    from bc5_sc.core import service_settings
    from effi_onto_tools import utils

    utils.ENV_FILE = core.app_args.env_path
    logging.info(f"START {service_settings.name}")
    bc5_sc.init_service()
    tm_state = False
    while not tm_state:
        try:
            tm_state = set_tm()
        except Exception as ex:
            print(f"can't get TM :{ex} ({core.smart_client.state()} ")
            sleep(15)

    bc5_sc.start_service()

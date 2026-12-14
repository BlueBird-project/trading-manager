################################################
# load env files :
# ./resources/.env
# ./resources/env/.env.fm
# then run: ./examples/fm_ki.py -c ./examples/config.yaml
################################################
import logging
from time import sleep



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

    bc5_sc.start_service()

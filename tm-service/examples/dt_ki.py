################################################
#  dt env files (load before starting script ) :
# ./resources/.env
# ./resources/env/.env.tm
# then run: ./examples/dt_ki.py -c ./examples/config.yaml
################################################
import logging
from time import sleep
from typing import Optional

import tm

################################################
# setup configurations
################################################
app_args = tm.init_args()
from tm.core import app_settings

# from tm.core.service import settings as service_settings
tm.set_logging()
logging.info(f"START DT Smart Client")


# region helpers
def get_tm():
    """
    Find trading manager in the KE
    :return:
    """
    from examples.ki.dt_sc_interactions import find_tm
    from examples.ki.dt_sc_interactions import set_tm
    _tm: Optional[TMInfo] = None
    tm_info_list = find_tm()
    if len(tm_info_list) < 1:
        print("Error: no tm")
        sleep(15)
    else:
        # choose first observed market
        _tm = tm_info_list[0]
        set_tm(tm=_tm)
    return _tm


# endregion

if __name__ == "__main__" and app_settings:
    logging.info("INIT KI")
    ################################################
    # setup knowledge engine client (also called smart client)
    ################################################
    import ke_client

    ke_client.VERIFY_SERVER_CERT = False
    ke_client.ENV_FILE = tm.app_args.env_path
    from tm.modules.ke_interaction.interactions import setup_ke

    setup_ke()
    from examples.ki.smart_client import start_bg_ke_client
    from examples.ki.dt_sc_interactions import dt_ki

    ################################################
    # register knowledge interaction modules
    ################################################
    client = start_bg_ke_client([dt_ki])
    from examples.ki.dt_model import TMInfo

    success = False
    #####################################
    # Find trading manager
    #####################################
    tm_info: Optional[TMInfo] = None

    while tm_info is None:
        try:
            print("Try find TM")
            tm_info = get_tm()
        except Exception as ex:
            print(f"can't get TM :{ex}({client.state()}) ")
            sleep(15)

    print(f"Observed TM : {tm_info}")
    ################################################
    ################################################
    # #publish information about digital twin
    ################################################
    ################################################
    success = False
    while not success:
        try:
            from examples.ki.dt_sc_interactions import post_dt_info
            # inform TM that there is DT in the network
            print(f"Post Digital Twin metadata ")
            dt_info_ack = post_dt_info()
            print(len(dt_info_ack))
            # print(dt_info_ack)
            if len(dt_info_ack) > 0:
                success = True
            else:
                sleep(60)
        except Exception as ex:
            print(f"can't publish DT info :{ex} ({client.state()}) ")
            sleep(15)

    ################################################
    ################################################
    # #publish dummy forecast
    ################################################
    ################################################
    while True:
        try:
            from examples.ki.dt_sc_interactions import post_dt_info, post_forecast, get_offer_uri, get_offer
            # get current offer metadata
            offer_uris = get_offer_uri()
            if len(offer_uris) < 1:
                print("Error: no offer")
                sleep(35)
                continue
            else:
                print(f"offer info: {len(offer_uris)}")
                success = True
            for o in offer_uris:
                from examples.ki.dt_offer_helper import offer_manager
                offer_manager.set_offer_info(offer_uri=o.offer_uri,end_ts=o.end_ts,sequence=o.sequence)
            # get offer(prices) timeseries/datapoints
            current_offer = get_offer(offer_uris=[o.offer_uri for o in offer_uris])
            # print(current_offer)
            print(f"len offer: {len(current_offer)}")
            current_offer_dict = {c.offer_uri: c for c in current_offer}
            for k in current_offer_dict.keys():
                # publish dummy forecast for each offer
                offer_manager.set_offer(offer_uri=k,offer=[o for o in current_offer if o.offer_uri == k])
                ts_ack = post_forecast(offer_uri=k, offer=[o for o in current_offer if o.offer_uri == k])
                print("ack: " + str(len(ts_ack)))
                if len(ts_ack) > 0:
                    print("ack: " + str(len(ts_ack)) + " " + str(ts_ack[0]))
                else:
                    print("ack: " + str(len(ts_ack)))

            sleep(300)
        except Exception as ex:
            print(f"Some issue occurred: {ex} ( {client.state()})")
            sleep(60)

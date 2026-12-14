import logging
from ke_client import KEClient


# def init_client() -> KEClient:
#     from bc5_sc.modules.ke_interaction.interactions.fm_interactions import fm_ki as fm_ki
#     from bc5_sc.modules.ke_interaction.interactions.tm_interactions import tm_ki as tm_ki
#     from bc5_sc.modules.ke_interaction.interactions.capacity_market_interactions import ki as cm_ki
#
#     client: KEClient = KEClient.build(logger=logging.getLogger())
#     client.include(ki_holder=fm_ki)
#     client.include(ki_holder=tm_ki)
#     client.include(ki_holder=cm_ki)
#     return client

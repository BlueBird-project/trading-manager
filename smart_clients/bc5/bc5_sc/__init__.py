def init_service():
    # if ke is enabled
    import logging
    from bc5_sc.core import app_args
    # from bc5_sc.core.db import setup_db
    # todo:
    # setup_db()
    from bc5_sc.core import app_settings, init_sc
    if app_settings.use_ke_api:
        logging.info("INIT KI")
        smart_client = init_sc(env_path=app_args.env_path)

        from bc5_sc.modules.ke_interaction.interactions.capacity_market_interactions import \
            ki as cm_ki
        from bc5_sc.modules.ke_interaction.interactions.fm_interactions import fm_ki
        from bc5_sc.modules.ke_interaction.interactions.tm_interactions import tm_ki
        smart_client.include(ki_holder=fm_ki)
        smart_client.include(ki_holder=tm_ki)
        smart_client.include(ki_holder=cm_ki)
    # todo scheduler
    # if app_settings.use_scheduler:
    #     # from tm.core import task_manager
    #
    #     from bc5_sc.core import task_manager
    #     task_manager.setup_scheduler()


def start_service():
    # from tm_capacity_pl.core.task_manager import start_scheduler
    # from bc5_sc.core import start_sc
    from bc5_sc.core import app_settings, start_sc
    if app_settings.use_ke_api:
        start_sc()
    # todo:
    # if app_settings.use_scheduler:
    #     start_scheduler()

    if app_settings.use_rest_api:
        import uvicorn
        from bc5_sc.core import service_settings
        from bc5_sc.modules.rest.app import app
        uvicorn.run(app, port=service_settings.port, host=service_settings.host, root_path=service_settings.root_path,
                    log_config=None)

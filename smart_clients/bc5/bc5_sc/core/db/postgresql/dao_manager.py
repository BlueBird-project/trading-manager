from effi_onto_tools.db.app_settings_dao import AppSettingsDAO
from effi_onto_tools.db.postgresql.init_db import DBMeta

# from tm.core.db.api.day_ahead import DayAheadAPI
# from  core.db.api.dt_api import DTAPI


# day_ahead_dao: DayAheadAPI
app_settings_dao: AppSettingsDAO

def init_postgresql(db_meta: DBMeta):
    from effi_onto_tools.db.postgresql import dbconnection
    dbconnection.connection_manager.init(db_meta=db_meta)
    global app_settings_dao
    from effi_onto_tools.db.postgresql.app_settings_dao_impl import AppSettingsImpl
    app_settings_dao = AppSettingsImpl(db_meta.db_table_prefix, init_db=False)


# TODO: make in configurable
def init() -> DBMeta:
    from bc5_sc.core.db.postgresql import api_impl
    db_meta = DBMeta(
        db_version=api_impl.__DB_VERSION__,
        db_version_hashmap=api_impl.__DB_HASH__,
        db_schema_name=api_impl.__SCHEMA_NAME__, )
    init_postgresql(db_meta=db_meta)
    return db_meta

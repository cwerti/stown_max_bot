from app.utils.factory import async_session_factory
from app.core.config import config
from app.utils import json_serialization

engine_params = dict(json_serializer=json_serialization.dumps)

db_async_session, db_async_session_manager, async_engine = async_session_factory(
    config.async_db_conn_str, **engine_params, echo=False
)

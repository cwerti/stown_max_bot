from typing import Any
from maxo.routing.interfaces.middleware import BaseMiddleware, NextMiddleware
from maxo.routing.ctx import Ctx
from maxo.routing.updates import MessageCreated, BotStarted

from utils.database_connection import db_async_session_manager


class DbSessionMiddleware(BaseMiddleware[Any]):
    async def __call__(
        self,
        update: Any,
        ctx: Ctx,
        next: NextMiddleware[Any],
    ) -> Any:
        async with db_async_session_manager() as session:
            ctx["session"] = session
            result = await next(ctx)
            return result

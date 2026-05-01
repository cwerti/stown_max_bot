"""
Унифицированный dumps/loads во избежание проблем с форматами.
"""

from typing import Any, TypeVar

import orjson
from pydantic._internal._utils import lenient_issubclass
from pydantic import BaseModel as BaseModelV2
from pydantic.v1 import BaseModel as BaseModelV1

_PydanticModel = TypeVar("_PydanticModel", "BaseModelV1", "BaseModelV2")

def is_pydantic_class(cls: type) -> bool:
    """Является ли класс моделью Pydantic"""
    return lenient_issubclass(cls, (BaseModelV1, BaseModelV2))

def model_dump(
    model: _PydanticModel,
    *,
    include: set[str] | None = None,
    exclude: set[str] | None = None,
    by_alias: bool = False,
    exclude_unset: bool = False,
    exclude_defaults: bool = False,
    exclude_none: bool = False,
) -> dict[str, Any]:
    """Преобразует экземпляр pydantic-модели в dict"""
    if isinstance(model, BaseModelV1):
        return model.dict(  # type: ignore[reportDeprecated]
            include=include,
            exclude=exclude,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
        )
    if isinstance(model, BaseModelV2):
        return model.model_dump(
            include=include,
            exclude=exclude,
            by_alias=by_alias,
            exclude_unset=exclude_unset,
            exclude_defaults=exclude_defaults,
            exclude_none=exclude_none,
        )

    if not is_pydantic_class(type(model)):
        msg = f"Argument `model` must be a pydantic model, received `{model}`"
        raise TypeError(msg)
    raise NotImplementedError


def dumps(data: Any, default: Any = None, raw: bool = False) -> str | bytes:
    """
    Универсальная серриализация в json.

    - работает на pydantic моделях
    - быстрее стандартного json (потому что orjson на расте, да и по бенчам не плох)
    """
    if is_pydantic_class(type(data)):
        # Возможно, лучше использовать model_dump_json для pydantic >= v2
        data = model_dump(data)

    if not raw:
        return orjson.dumps(data, default=default, option=orjson.OPT_NON_STR_KEYS).decode("utf-8")

    return orjson.dumps(data, default=default, option=orjson.OPT_NON_STR_KEYS)


def loads(data: str | bytes) -> Any:
    """
    Десерриализация json jбъекта.

    - быстрее стандартного json
    - умеет парсить даты
    """
    return orjson.loads(data)

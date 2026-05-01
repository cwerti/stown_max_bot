from typing import Any
import logging
from maxo.fsm import State, StatesGroup
from maxo.dialogs import Dialog, Window, DialogManager
from maxo.dialogs.widgets.kbd import Button, Select, Back, Group
from maxo.dialogs.widgets.text import Const, Format, Case
from maxo.utils.facades import MessageCallbackFacade
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.user import get_user_by_max_id
from app.services.stown import StownService
from maxo import Router

logger = logging.getLogger(__name__)
stown_service = StownService()
router = Router(name="houses")

class HousesSG(StatesGroup):
    houses = State()
    doors = State()

async def get_user_from_ctx(dialog_manager: DialogManager):
    session: AsyncSession = dialog_manager.middleware_data["session"]
    event = dialog_manager.event
    user_obj = event.user if hasattr(event, "user") else event.message.sender
    return await get_user_by_max_id(session, str(user_obj.user_id))

async def get_houses_data(dialog_manager: DialogManager, **kwargs):
    session: AsyncSession = dialog_manager.middleware_data["session"]
    user = await get_user_from_ctx(dialog_manager)
    if not user or not user.phone:
        return {"houses": []}
    
    token = await stown_service.get_token(session, user)
    if not token:
        return {"houses": []}
    
    houses = await stown_service.get_houses(token, user.phone)
    return {"houses": houses}

async def on_house_selected(callback: Any, widget: Any, manager: DialogManager, item_id: str):
    manager.dialog_data["house_id"] = item_id
    await manager.switch_to(HousesSG.doors)

async def get_doors_data(dialog_manager: DialogManager, **kwargs):
    session: AsyncSession = dialog_manager.middleware_data["session"]
    user = await get_user_from_ctx(dialog_manager)
    if not user:
        return {"doors": []}
    
    token = await stown_service.get_token(session, user)
    if not token:
        return {"doors": []}
    
    doors = await stown_service.get_doors(token)
    for door in doors:
        name = door.get("name", "")
        addr = door.get("addr", "")
        if not name or name.startswith("908") or "Тест" in name:
            name = addr if addr else f"Замок #{door.get('id')}"
        door["display_name"] = name
    return {"doors": doors}

def get_status_selector(data: dict, widget: Any, manager: DialogManager):
    # Try to find item in different common locations
    item = data.get("item") or data.get("item_data")
    if item:
        return item.get("status")
    return None

async def toggle_door(callback: Any, widget: Any, dialog_manager: DialogManager, item_id: str):
    user = await get_user_from_ctx(dialog_manager)
    token = await stown_service.get_token(dialog_manager.middleware_data["session"], user)
    facade: MessageCallbackFacade = dialog_manager.middleware_data["facade"]
    
    doors = await stown_service.get_doors(token)
    door = next((d for d in doors if str(d["id"]) == item_id), None)
    
    if door:
        status = door.get("status")
        if status == 1 or status is True:
            success, msg = await stown_service.close_door(token, int(item_id))
        else:
            success, msg = await stown_service.open_door(token, int(item_id))
        
        if not success:
            error_map = {
                "box_offile": "Замок не в сети (оффлайн) 📵",
                "box_offline": "Замок не в сети (оффлайн) 📵",
                "permission_denied": "Нет прав на это действие 🚫",
                "network_error": "Ошибка сети при запросе 🌐"
            }
            await facade.send_message(error_map.get(msg, f"Ошибка: {msg}"))
        else:
            await facade.send_message("Команда отправлена! ✅")
    
    await dialog_manager.show()

async def refresh_data(callback: Any, widget: Any, manager: DialogManager):
    await manager.show()

houses_dialog = Dialog(
    Window(
        Const("🏠 Выберите объект:"),
        Group(
            Select(
                Format("{item[home_number]}"),
                id="s_houses",
                item_id_getter=lambda x: str(x["home_id"]),
                items="houses",
                on_click=on_house_selected,
            ),
            width=1,
        ),
        Button(Const("🔄 Обновить"), id="refresh_h", on_click=refresh_data),
        getter=get_houses_data,
        state=HousesSG.houses,
    ),
    Window(
        Const("🔑 Список доступных устройств:"),
        Group(
            Select(
                Case(
                    {
                        1: Format("🔓 {item[display_name]} (Открыто)"),
                        True: Format("🔓 {item[display_name]} (Открыто)"),
                        0: Format("🔒 {item[display_name]} (Закрыто)"),
                        False: Format("🔒 {item[display_name]} (Закрыто)"),
                        ...: Format("🚪 {item[display_name]}")
                    },
                    selector=get_status_selector,
                ),
                id="s_doors",
                item_id_getter=lambda x: str(x["id"]),
                items="doors",
                on_click=toggle_door,
            ),
            width=1,
        ),
        Back(Const("⬅️ Назад")),
        Button(Const("🔄 Обновить статус"), id="refresh_d", on_click=refresh_data),
        getter=get_doors_data,
        state=HousesSG.doors,
    )
)

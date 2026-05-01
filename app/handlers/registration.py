import re
from typing import Any
from maxo.fsm import State, StatesGroup
from maxo.dialogs import Dialog, Window, DialogManager, StartMode
from maxo.dialogs.widgets.kbd import RequestContact, Button
from maxo.dialogs.widgets.text import Const, Format
from maxo.dialogs.widgets.input import MessageInput
from maxo.omit import is_defined
from maxo.routing.updates import BotStarted, MessageCreated
from maxo.enums import AttachmentType
from maxo.utils.facades import MessageCreatedFacade, BotStartedFacade
from sqlalchemy.ext.asyncio import AsyncSession
from app.services.user import get_user_by_max_id, create_user, update_user_phone
from maxo import Router

router = Router(name="registration")

class RegistrationSG(StatesGroup):
    waiting_contact = State()
    main_menu = State()

def extract_phone(vcf_text: str) -> str | None:
    # Простой поиск номера телефона в VCard
    match = re.search(r"TEL.*:([+\d\s-]+)", vcf_text)
    if match:
        return re.sub(r"[\s-]", "", match.group(1))
    return None

async def handle_contact(message: MessageCreated, widget: Any, dialog_manager: DialogManager):
    session: AsyncSession = dialog_manager.middleware_data["session"]
    facade: MessageCreatedFacade = dialog_manager.middleware_data["facade"]
    
    attachments = message.message.body.attachments
    if is_defined(attachments) and attachments:
        for attachment in attachments:
            if attachment.type == AttachmentType.CONTACT:
                payload = attachment.payload
                phone = None
                
                if is_defined(payload.vcf_info) and payload.vcf_info:
                    phone = extract_phone(payload.vcf_info)
                
                if phone:
                    sender = message.message.sender
                    if is_defined(sender) and sender:
                        user_max_id = str(sender.user_id)
                        user = await get_user_by_max_id(session, user_max_id)
                        if user:
                            await update_user_phone(session, user.id, phone)
                            await dialog_manager.switch_to(RegistrationSG.main_menu)
                            return

    await facade.answer_text("Пожалуйста, нажмите на кнопку ниже, чтобы поделиться контактом.")

async def get_reg_data(dialog_manager: DialogManager, **kwargs):
    return {"name": dialog_manager.start_data.get("first_name", "пользователь")}

from app.handlers.houses import HousesSG

async def start_houses(callback: Any, widget: Any, manager: DialogManager):
    await manager.start(HousesSG.houses, mode=StartMode.RESET_STACK)

registration_dialog = Dialog(
    Window(
        Const("Добро пожаловать! Для продолжения работы необходимо зарегистрироваться. Пожалуйста, поделитесь вашим номером телефона."),
        RequestContact(Const("📱 Поделиться контактом")),
        MessageInput(func=handle_contact),
        state=RegistrationSG.waiting_contact,
    ),
    Window(
        Format("Регистрация завершена! Здравствуйте, {name}."),
        Button(Const("Посмотреть список домов"), id="houses_btn", on_click=start_houses),
        getter=get_reg_data,
        state=RegistrationSG.main_menu,
    )
)

@router.bot_started()
async def on_bot_started(update: BotStarted, facade: BotStartedFacade, dialog_manager: DialogManager, session: AsyncSession):
    user_max_id = str(update.user.user_id)
    user = await get_user_by_max_id(session, user_max_id)
    
    if not user:
        user = await create_user(
            session, 
            user_max_id, 
            update.user.first_name, 
            update.user.last_name if is_defined(update.user.last_name) else None
        )
    
    if not user.phone:
        await dialog_manager.start(RegistrationSG.waiting_contact, data={"first_name": user.first_name}, mode=StartMode.RESET_STACK)
    else:
        await dialog_manager.start(HousesSG.houses, mode=StartMode.RESET_STACK)

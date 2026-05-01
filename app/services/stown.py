import aiohttp
import datetime
import logging
from typing import List, Dict, Any
from app.core.config import AppConfig
from app.models.general import User
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

class StownService:
    def __init__(self):
        self.auth_url = AppConfig.STOWN_AUTH_URL
        self.api_url = AppConfig.API_URL
        self.measures_url = AppConfig.MEASURES_URL
        self.client_id = AppConfig.STOWN_CLIENT_ID
        self.client_secret = AppConfig.STOWN_CLIENT_SECRET

    async def get_token(self, session: AsyncSession, user: User) -> str | None:
        if user.access_token and user.token_expires_at and user.token_expires_at > datetime.datetime.utcnow():
            return user.access_token

        password = AppConfig.TEST_PASSWORD 
        if not password:
            return None

        username = user.phone.replace("+", "")
        if username.startswith("7") and len(username) > 10:
            username = username[1:]
        
        async with aiohttp.ClientSession() as client:
            data = {
                "grant_type": "password",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "username": username,
                "password": password
            }
            try:
                async with client.post(self.auth_url, data=data) as resp:
                    if resp.status == 200:
                        token_data = await resp.json()
                        user.access_token = token_data.get("token") or token_data.get("access") or token_data.get("access_token")
                        user.refresh_token = token_data.get("refresh_token") or token_data.get("refresh")
                        expires_in = token_data.get("expires_in", 3600 * 24 * 7)
                        user.token_expires_at = datetime.datetime.utcnow() + datetime.timedelta(seconds=expires_in)
                        await session.commit()
                        return user.access_token
            except Exception as e:
                logger.error(f"Token request failed: {e}")
            return None

    async def get_houses(self, token: str, phone: str) -> List[Dict[str, Any]]:
        boxes = await self.get_doors(token)
        if boxes:
            return [{
                "home_id": "my_devices",
                "home_number": "Мои замки",
                "addr": "Доступные устройства"
            }]
        return []

    async def get_doors(self, token: str) -> List[Dict[str, Any]]:
        url = f"{self.api_url}api/control/box/"
        headers = {"Authorization": f"JWT {token}"}
        try:
            async with aiohttp.ClientSession() as client:
                async with client.get(url, headers=headers) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    logger.error(f"Get doors failed ({resp.status})")
        except Exception as e:
            logger.error(f"Get doors request failed: {e}")
        return []

    async def open_door(self, token: str, box_id: int) -> tuple[bool, str]:
        url = f"{self.api_url}api/control/box-open/"
        headers = {"Authorization": f"JWT {token}"}
        data = {"id": box_id}
        logger.info(f"Sending open request for box {box_id}")
        try:
            async with aiohttp.ClientSession() as client:
                async with client.post(url, headers=headers, json=data) as resp:
                    body = await resp.json()
                    logger.info(f"Open response ({resp.status}): {body}")
                    is_success = body.get("is_success", False) or (resp.status == 200 and body.get("status") == "ok")
                    return is_success, body.get("status", "error")
        except Exception as e:
            logger.error(f"Open request failed: {e}")
            return False, "network_error"

    async def close_door(self, token: str, box_id: int) -> tuple[bool, str]:
        url = f"{self.api_url}api/control/box-close/"
        headers = {"Authorization": f"JWT {token}"}
        data = {"id": box_id}
        logger.info(f"Sending close request for box {box_id}")
        try:
            async with aiohttp.ClientSession() as client:
                async with client.post(url, headers=headers, json=data) as resp:
                    body = await resp.json()
                    logger.info(f"Close response ({resp.status}): {body}")
                    is_success = body.get("is_success", False) or (resp.status == 200 and body.get("status") == "ok")
                    return is_success, body.get("status", "error")
        except Exception as e:
            logger.error(f"Close request failed: {e}")
            return False, "network_error"

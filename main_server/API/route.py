from pathlib import Path

from fastapi import APIRouter, Request, status, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

import logging

from configurations.env_conf import EnvConfig
from .pydantic import UserProperties
from functions import Password, Database  # Импорт из родительской директории

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
env = EnvConfig.read()
ADMIN_USERNAME = env.str("ADMIN_USERNAME", default="admin")
ADMIN_PASSWORD = env.str("ADMIN_PASSWORD", default="admin")


class AdminCredentials(BaseModel):
    username: str
    password: str


server_router = APIRouter(
    prefix='/server',
    tags=['server']
)

server_logger = logging.getLogger(__name__)


@server_router.post('/chek/password')
async def operation_emulation(user_properties: UserProperties):
    try:
        server_logger.info('Password verification request')
        user_id = user_properties.user_id
        unique_key = user_properties.key
        entropy = user_properties.entropy

        server_logger.info('Getting parameters for generation')
        properties = Database.get_user_key_properties(user_id)
        secret_key, is_active = properties['secret_key'], properties['is_active']

        if is_active is None:
            return False

        server_logger.info('Parameters received')
        gen_key = Password.generated_new_key(secret_key, entropy)
        server_logger.info('Generate a key to check against the reader key')
        check_keys = Password.key_verification(unique_key, gen_key[0])
        server_logger.info(f'status={check_keys}')

        return check_keys
    except Exception as e:
        server_logger.error('Error checking key', exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@server_router.get('/admin/login', response_class=HTMLResponse)
async def admin_login_page(request: Request):
    try:
        server_logger.info('Rendering admin login page')
        return templates.TemplateResponse('admin_login.html', {'request': request})
    except Exception:
        server_logger.error('Error rendering admin login page', exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@server_router.get('/admin', response_class=HTMLResponse)
async def admin_panel_page(request: Request):
    try:
        server_logger.info('Rendering admin panel page')
        return templates.TemplateResponse('admin_panel.html', {'request': request})
    except Exception:
        server_logger.error('Error rendering admin panel page', exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


@server_router.post('/admin/login')
async def admin_login(credentials: AdminCredentials):
    try:
        server_logger.info('Admin login attempt')
        if credentials.username == ADMIN_USERNAME and credentials.password == ADMIN_PASSWORD:
            server_logger.info('Admin authentication succeeded')
            return {'success': True}
        server_logger.warning('Admin authentication failed')
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={'success': False, 'message': 'Invalid credentials'}
        )
    except Exception:
        server_logger.error('Error during admin login processing', exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
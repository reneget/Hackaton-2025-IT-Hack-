from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

import logging

import API
from DataBase.core.db_connection import create_tables
from log import config


logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)

logging.config.dictConfig(config)
main_log = logging.getLogger(__name__)

main_log.info('Creating Tables')
create_tables()
main_log.info('Tables created')

app = FastAPI()
main_log.info('FastAPI object initialized')

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
main_log.info('CORS middleware configured')

main_log.info('Connecting routers')
app.include_router(API.user_router)
main_log.info('Routers are connected')


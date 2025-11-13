from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

import logging

from API import server_router
from log import config

logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)

logging.config.dictConfig(config)
main_log = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
static_dir = BASE_DIR / "static"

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

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    main_log.info('Static files mounted')
else:
    main_log.warning('Static directory not found; static files not mounted')

main_log.info('Connecting routers')
app.include_router(server_router)
main_log.info('Routers are connected')

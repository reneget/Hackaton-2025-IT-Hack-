import logging
import os

import requests

from crypto import generate_key

func_logger = logging.getLogger(__name__)

DATABASE_API_URL = os.getenv('DATABASE_API_URL', 'http://localhost:8000')


class Database:
    @staticmethod
    def get_user_key_properties(user_id: int):
        func_logger.info(f'Getting a koluch from the base: {user_id}')
        response = requests.get(f'{DATABASE_API_URL}/user/get/key/properties/user/{user_id}')
        response.raise_for_status()
        func_logger.info('Key received')
        return response.json()


class Password:
    @staticmethod
    def key_verification(key: str, gen_key: str) -> bool:
        func_logger.info('Checking keys')
        status = key == gen_key
        func_logger.info(f'status={status}')
        return status
    
    @staticmethod
    def generated_new_key(secret_key: str, entropy: str) -> str:
        func_logger.info('Generate a new key')
        new_key = generate_key(secret_key, entropy)
        func_logger.info('New key generated')
        return new_key

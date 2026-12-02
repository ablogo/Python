import os, requests
from dependency_injector.wiring import Provide, inject
from dotenv import load_dotenv
from log2mongo import log2mongo

from src.dependency_injection.containers import Container
from src.models.user_model import User

log_service: log2mongo = Provide[Container.logging]
load_dotenv()

@inject
async def verify_token(token: str, log = log_service):
    result = False
    email = None
    try:
        url = os.environ["API_AUTH_URL"] + "/auth/validate-token"
        headers = {"Authorization": token}        
        response = requests.post(url, headers= headers)

        if response.ok:
            email = response.text
            result = True

    except Exception as e:
        log.logger.error(e)
    return result, email

@inject
async def get_user(token: str, log = log_service) -> User | None:
    try:
        url = os.environ["API_AUTH_URL"] + "/user"
        headers = {"Authorization": "Bearer " + token}
        response = requests.post(url, headers= headers)

        if response.ok:
            return User(**response.json())
        else:
            return None
    except Exception as e:
        log.logger.error(e)
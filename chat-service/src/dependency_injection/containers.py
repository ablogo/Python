from dependency_injector import containers, providers
import os
from dotenv import load_dotenv
from log2mongo import log2mongo

from src.services import mongodb_service
#from src.services.crypto_service import CryptoService

load_dotenv()

class Container(containers.DeclarativeContainer):

    wiring_config = containers.WiringConfiguration(
        modules=[
            "src.services.user_service",
            "src.middlewares.http_middleware",
            "src.routers.chat_router",
            "src.services.chat_service"
            ])

    logging = providers.Singleton(
        log2mongo,
        os.environ["LOG_DB_URL"],
        os.environ["LOG_DATABASE_NAME"],
        level = os.environ["LOG_LEVEL"],
    )

    database_client = providers.Singleton(
        mongodb_service.MongoAsyncService,
        os.environ["DB_URL"],
        os.environ["DB_NAME"],
    )

    #crypto_service = providers.Singleton(
        #CryptoService,
        #logging
    #)
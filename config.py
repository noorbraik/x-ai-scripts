import os
import sys

from dotenv import load_dotenv
from loguru import logger

from constants import LOGGING_LEVEL, VIDEO_ANNOTATION_LOGGER

environment = os.getenv('ENVIRONMENT', 'default')

logger.add(
    sys.stderr,
    format="{time} {level} {message}",
    level=LOGGING_LEVEL,
    colorize=True,
    filter=lambda record: record["name"] == VIDEO_ANNOTATION_LOGGER
)

if environment == 'prod':
    load_dotenv('.prod.env')

elif environment == 'dev':
    load_dotenv('.dev.env')
else:
    load_dotenv('.env')


PG_HOST = os.getenv("PG_HOST")
PG_PORT = int(os.getenv("PG_PORT"))
PG_DB = os.getenv("PG_DB")
PG_USER = os.getenv("PG_USER")
PASSWORD = os.getenv("PASSWORD")

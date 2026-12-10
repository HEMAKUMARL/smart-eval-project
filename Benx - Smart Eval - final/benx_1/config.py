import os
from dotenv import load_dotenv

load_dotenv()

class Config(object):
    SECRET_KEY = os.getenv('SECRET_KEY')
    MONGO_URI = os.getenv('MONGO_URI')
    MODEL_URL = os.getenv('MODEL_URL')
    MODEL_PATH = os.getenv('MODEL_PATH')
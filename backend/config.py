import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = 'dev-key'
    DEBUG = True

config = {
    'development': Config,
    'default': Config
}
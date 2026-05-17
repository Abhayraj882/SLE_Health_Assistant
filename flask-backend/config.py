import os
from dotenv import load_dotenv
from pathlib import Path
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, 'instance', 'config.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', os.path.join(basedir, 'uploads'))
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    JWT_SECRET = os.environ.get('JWT_SECRET', 'super-jwt-secret')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    MODEL_OUTPUT_DIR = os.environ.get('MODEL_OUTPUT_DIR', os.path.join(basedir, 'model_outputs'))

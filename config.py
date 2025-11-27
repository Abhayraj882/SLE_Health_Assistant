import os

DB_USER = "Abhay"
DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_NAME = "sle_app"

# safer: read password from environment variable
DB_PASSWORD = os.environ.get("MYSQL_PASSWORD", "YOUR_PASSWORD_HERE")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

UPLOAD_FOLDER = "uploads"
MODEL_PATH = "models/best_model.pth"
RESET_LINK_BASE = "http://localhost:8501"

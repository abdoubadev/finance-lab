import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "finance_lab")

DB_ROLES = {
    "lecteur": {
        "user": os.environ["DB_LECTEUR_USER"],
        "password": os.environ["DB_LECTEUR_PASSWORD"]
    },
    "gestionnaire": {
        "user": os.environ["DB_GESTIONNAIRE_USER"],
        "password": os.environ["DB_GESTIONNAIRE_PASSWORD"]
    },
    "admin": {
        "user": os.environ["DB_ADMIN_USER"],
        "password": os.environ["DB_ADMIN_PASSWORD"]
    }
}

DEBUG = False

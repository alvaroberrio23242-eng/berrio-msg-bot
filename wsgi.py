from dotenv import load_dotenv

load_dotenv()

from app import app_desde_env  # noqa: E402

app = app_desde_env()

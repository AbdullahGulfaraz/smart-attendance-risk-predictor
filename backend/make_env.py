"""Create backend/.env from .env.example with a random SECRET_KEY (run once)."""
import secrets
from pathlib import Path

here = Path(__file__).parent
target = here / ".env"
if target.exists():
    print(".env already exists - left unchanged")
else:
    text = (here / ".env.example").read_text()
    target.write_text(text.replace("change-this-to-a-long-random-string", secrets.token_hex(32)))
    print("Created backend/.env")

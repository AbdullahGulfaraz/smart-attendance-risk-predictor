"""Start the API server:  python run.py"""
import os

from app import create_app
from ml import predictor

app = create_app()

if __name__ == "__main__":
    predictor.get_bundle()  # load (or train) the model before the first request
    port = int(os.getenv("PORT", "5000"))
    print(f"\nSmart Attendance Risk Predictor running on http://localhost:{port}\n")
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=port,
            debug=os.getenv("FLASK_DEBUG") == "1")

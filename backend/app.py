import logging
import os
import sys

from flask import Flask
from flask_cors import CORS

# Allow running as `python backend/app.py` from the project root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.config import Config
from backend.extensions import db
from backend.routes.alerts import alerts_bp
from backend.routes.backups import backups_bp
from backend.routes.connection import connection_bp
from backend.routes.dashboard import dashboard_bp
from backend.routes.devices import devices_bp
from backend.routes.health import health_bp
from backend.routes.metrics import metrics_bp
from backend.routes.topology import topology_bp
from backend.services.scheduler import start_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    db.init_app(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(connection_bp)
    app.register_blueprint(devices_bp)
    app.register_blueprint(metrics_bp)
    app.register_blueprint(backups_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(topology_bp)

    with app.app_context():
        db.create_all()

    start_scheduler(app)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, port=5000)

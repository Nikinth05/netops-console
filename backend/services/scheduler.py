import logging
import os

from apscheduler.schedulers.background import BackgroundScheduler

from backend.config import Config
from backend.services.backup_service import BackupService
from backend.services.polling_service import PollingService

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()


def start_scheduler(app):
    """Register background jobs once the Flask app context is available."""
    # Flask's debug reloader spawns a parent watchdog process — skip it
    if app.debug and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return

    def poll_job():
        with app.app_context():
            PollingService().poll_all_active()

    def backup_job():
        with app.app_context():
            BackupService().backup_all_active()

    if not scheduler.get_job("poll_active_devices"):
        scheduler.add_job(
            poll_job,
            trigger="interval",
            minutes=Config.POLL_INTERVAL_MINUTES,
            id="poll_active_devices",
            replace_existing=True,
        )

    if not scheduler.get_job("backup_active_devices"):
        scheduler.add_job(
            backup_job,
            trigger="interval",
            hours=Config.BACKUP_INTERVAL_HOURS,
            id="backup_active_devices",
            replace_existing=True,
        )

    if not scheduler.running:
        scheduler.start()
        logger.info(
            "Scheduler started — polling every %s min, backups every %s hr",
            Config.POLL_INTERVAL_MINUTES,
            Config.BACKUP_INTERVAL_HOURS,
        )

"""APScheduler setup for background jobs."""
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.scheduler.jobs import run_daily_scrape_sync


class AppScheduler:
    """Application scheduler for background jobs."""

    def __init__(self):
        """Initialize scheduler."""
        self.scheduler = BackgroundScheduler()
        self._setup_jobs()

    def _setup_jobs(self):
        """Set up scheduled jobs."""
        if not settings.scheduler_enabled:
            print("Scheduler is disabled in settings")
            return

        # Daily scrape at 2 AM UTC
        self.scheduler.add_job(
            run_daily_scrape_sync,
            trigger=CronTrigger(hour=2, minute=0),
            id="daily_scrape",
            name="Daily Twitter Scrape",
            replace_existing=True,
        )

        print("Scheduled jobs:")
        print("  - Daily scrape: 02:00 UTC")

    def start(self):
        """Start the scheduler."""
        if not settings.scheduler_enabled:
            print("Scheduler not started (disabled in settings)")
            return

        self.scheduler.start()
        print("Scheduler started")

    def shutdown(self):
        """Shutdown the scheduler."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            print("Scheduler stopped")


# Global scheduler instance
app_scheduler = AppScheduler()

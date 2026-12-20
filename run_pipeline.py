
import subprocess
import sys
import logging
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "pipeline.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ],
    force=True
)

logger = logging.getLogger("marketplace_pipeline")

PIPELINE_STAGES = [
    ("Clean events", "processing/clean_events_spark.py"),
    ("Process product metadata", "processing/clean_product_metadata.py"),
    ("Join events and categories", "processing/join_events_categories.py"),
    ("Create analytical aggregations", "processing/create_aggregations.py"),
    ("Load analytics into PostgreSQL", "database/load_analytics.py"),
    ("Data quality tests", "tests/test_data_quality.py"),
]


def run_pipeline():
    start_time = datetime.now()

    logger.info("=" * 60)
    logger.info("MARKETPLACE DATA ENGINEERING PIPELINE STARTED")
    logger.info("Start time: %s", start_time)
    logger.info("=" * 60)

    for stage_name, script_path in PIPELINE_STAGES:
        stage_start = datetime.now()

        logger.info("Starting stage: %s", stage_name)

        script = PROJECT_ROOT / script_path

        if not script.exists():
            raise FileNotFoundError(f"Script not found: {script}")

        subprocess.run(
            [sys.executable, str(script)],
            cwd=PROJECT_ROOT,
            check=True
        )

        stage_duration = datetime.now() - stage_start

        logger.info(
            "Completed stage: %s | Duration: %s",
            stage_name,
            stage_duration
        )

    end_time = datetime.now()
    total_duration = end_time - start_time

    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("End time: %s", end_time)
    logger.info("Total duration: %s", total_duration)
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception:
        logger.exception("PIPELINE FAILED")
        sys.exit(1)

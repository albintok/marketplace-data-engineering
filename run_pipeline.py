
import subprocess
import sys
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent

PIPELINE_STAGES = [
    ("Clean events", "processing/clean_events_spark.py"),
    ("Process product metadata", "processing/clean_product_metadata.py"),
    ("Join events and categories", "processing/join_events_categories.py"),
    ("Create analytical aggregations", "processing/create_aggregations.py"),
    ("Load analytics into PostgreSQL", "database/load_analytics.py"),
]

def run_pipeline():
    start_time = datetime.now()

    print("=" * 60)
    print("MARKETPLACE DATA ENGINEERING PIPELINE")
    print("Started:", start_time.strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)

    for stage_name, script_path in PIPELINE_STAGES:
        print(f"\nStarting: {stage_name}")
        print("-" * 60)

        script = PROJECT_ROOT / script_path

        if not script.exists():
            raise FileNotFoundError(f"Script not found: {script}")

        subprocess.run(
            [sys.executable, str(script)],
            cwd=PROJECT_ROOT,
            check=True
        )

        print(f"Completed: {stage_name}")

    end_time = datetime.now()
    duration = end_time - start_time

    print("\n" + "=" * 60)
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("Finished:", end_time.strftime("%Y-%m-%d %H:%M:%S"))
    print("Duration:", duration)
    print("=" * 60)


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception as error:
        print("\nPIPELINE FAILED:", error)
        sys.exit(1)

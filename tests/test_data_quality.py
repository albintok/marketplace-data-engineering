
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os
from urllib.parse import quote_plus

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EVENTS_PATH = PROJECT_ROOT / "data/processed/events_cleaned_spark"
DAILY_PATH = PROJECT_ROOT / "data/processed/daily_analytics"
PRODUCT_PATH = PROJECT_ROOT / "data/processed/product_analytics"
CATEGORY_PATH = PROJECT_ROOT / "data/processed/category_analytics"

load_dotenv(PROJECT_ROOT / ".env")

password = os.getenv("POSTGRES_PASSWORD")

if not password:
    raise ValueError("POSTGRES_PASSWORD is missing from .env")

connection_url = (
    "postgresql+psycopg2://marketplace_user:"
    f"{quote_plus(password)}"
    "@localhost:5432/marketplace_db"
)

engine = create_engine(connection_url)


def test_cleaned_events():
    print("\nTEST 1: Cleaned event data")

    events = pd.read_parquet(EVENTS_PATH)

    assert len(events) > 0, "Event dataset is empty"
    assert events["visitorid"].notna().all(), "Missing visitor IDs"
    assert events["itemid"].notna().all(), "Missing item IDs"
    assert events["timestamp"].notna().all(), "Missing timestamps"
    assert events["event"].isin(
        ["view", "addtocart", "transaction"]
    ).all(), "Unexpected event type"
    assert not events.duplicated().any(), "Duplicate events found"

    print("PASS: Event data quality checks")


def test_aggregation_totals():
    print("\nTEST 2: Aggregation reconciliation")

    events = pd.read_parquet(EVENTS_PATH)
    daily = pd.read_parquet(DAILY_PATH)
    products = pd.read_parquet(PRODUCT_PATH)
    categories = pd.read_parquet(CATEGORY_PATH)

    event_total = len(events)
    daily_total = int(daily["event_count"].sum())

    assert event_total == daily_total, (
        f"Daily totals mismatch: {event_total} != {daily_total}"
    )

    for event_type, column in [
        ("view", "views"),
        ("addtocart", "add_to_carts"),
        ("transaction", "transactions"),
    ]:
        expected = int((events["event"] == event_type).sum())

        product_total = int(products[column].sum())
        category_total = int(categories[column].sum())

        assert expected == product_total, (
            f"Product aggregation mismatch for {event_type}"
        )

        assert expected == category_total, (
            f"Category aggregation mismatch for {event_type}"
        )

    print("PASS: Daily, product and category totals reconcile")


def test_database_tables():
    print("\nTEST 3: PostgreSQL validation")

    tables = [
        "daily_analytics",
        "product_analytics",
        "category_analytics",
    ]

    with engine.connect() as connection:
        for table in tables:
            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()

            assert count > 0, f"{table} is empty"

            print(f"PASS: {table} contains {count:,} records")


if __name__ == "__main__":
    tests = [
        test_cleaned_events,
        test_aggregation_totals,
        test_database_tables,
    ]

    try:
        for test in tests:
            test()

        print("\nALL DATA QUALITY TESTS PASSED")

    finally:
        engine.dispose()

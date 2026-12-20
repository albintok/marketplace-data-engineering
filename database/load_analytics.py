
import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load environment variables from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

password = os.getenv("POSTGRES_PASSWORD")

if not password:
    raise ValueError("POSTGRES_PASSWORD is missing from .env")

# Create PostgreSQL connection
connection_url = (
    "postgresql+psycopg2://marketplace_user:"
    f"{quote_plus(password)}"
    "@localhost:5432/marketplace_db"
)

engine = create_engine(connection_url)

# Analytical datasets
datasets = {
    "daily_analytics": "data/processed/daily_analytics",
    "product_analytics": "data/processed/product_analytics",
    "category_analytics": "data/processed/category_analytics",
}

try:
    for table_name, relative_path in datasets.items():

        parquet_path = PROJECT_ROOT / relative_path

        print(f"\nLoading {table_name}...")

        # Read Parquet dataset
        df = pd.read_parquet(parquet_path)

        print("Records:", len(df))

        # Load into PostgreSQL
        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=5000,
            method="multi"
        )

        print(f"{table_name} loaded successfully.")

    # Verify loaded table counts
    print("\n--- DATABASE VALIDATION ---")

    with engine.connect() as connection:
        for table_name in datasets:
            count = connection.execute(
                text(f'SELECT COUNT(*) FROM "{table_name}"')
            ).scalar_one()

            print(f"{table_name}: {count} records")

finally:
    engine.dispose()

print("\nAll analytical datasets loaded successfully.")

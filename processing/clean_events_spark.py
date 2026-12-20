
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, timestamp_millis
from pyspark.sql.types import (
    StructType,
    StructField,
    LongType,
    StringType,
    DoubleType
)

from spark_session import create_spark_session


# Project paths
RAW_PATH = "data/raw/events.csv"
OUTPUT_PATH = "data/processed/events_cleaned_spark"


def clean_events():

    spark = create_spark_session()

    # Define the expected structure of the source data
    schema = StructType([
        StructField("timestamp", LongType(), True),
        StructField("visitorid", LongType(), True),
        StructField("event", StringType(), True),
        StructField("itemid", LongType(), True),
        StructField("transactionid", DoubleType(), True)
    ])

    print("Reading raw events...")

    events = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(RAW_PATH)
    )

    original_count = events.count()
    print("Original records:", original_count)

    # Remove exact duplicate records
    cleaned = events.dropDuplicates()

    # Convert milliseconds into a proper timestamp
    cleaned = cleaned.withColumn(
        "timestamp",
        timestamp_millis(col("timestamp"))
    )

    # Keep only the three expected event types
    valid_events = ["view", "addtocart", "transaction"]

    cleaned = cleaned.filter(col("event").isin(valid_events))

    cleaned_count = cleaned.count()

    print("Cleaned records:", cleaned_count)
    print("Records removed:", original_count - cleaned_count)

    # Save the cleaned data in Parquet format
    (
        cleaned.write
        .mode("overwrite")
        .parquet(OUTPUT_PATH)
    )

    print("Remaining duplicates:", cleaned_count - cleaned.dropDuplicates().count())
    print("Saved cleaned data to:", OUTPUT_PATH)

    spark.stop()


if __name__ == "__main__":
    clean_events()

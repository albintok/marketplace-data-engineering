
from pyspark.sql import Window
from pyspark.sql.functions import (
    col,
    row_number,
    to_timestamp
)
from pyspark.sql.types import (
    StructType,
    StructField,
    LongType,
    StringType
)

from spark_session import create_spark_session


# Input files
PART1_PATH = "data/raw/item_properties_part1.csv"
PART2_PATH = "data/raw/item_properties_part2.csv"

# Output directory
OUTPUT_BASE = "data/processed"


def clean_product_metadata():

    spark = create_spark_session()

    # Define schema explicitly
    schema = StructType([
        StructField("timestamp", LongType(), True),
        StructField("itemid", LongType(), True),
        StructField("property", StringType(), True),
        StructField("value", StringType(), True)
    ])

    print("Reading product metadata...")

    part1 = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(PART1_PATH)
    )

    part2 = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(PART2_PATH)
    )

    # Combine both files
    properties = part1.unionByName(part2)

    original_count = properties.count()
    print("Total property records:", original_count)

    # Convert timestamp from milliseconds
    properties = properties.withColumn(
        "timestamp",
        to_timestamp(
            (col("timestamp") / 1000).cast("double")
        )
    )

    # Save complete historical property data
    history_path = f"{OUTPUT_BASE}/product_properties_history"

    properties.write.mode("overwrite").parquet(history_path)

    print("Historical properties saved.")

    # Find latest value for every product-property combination
    window = (
        Window
        .partitionBy("itemid", "property")
        .orderBy(col("timestamp").desc())
    )

    latest_properties = (
        properties
        .withColumn("row_number", row_number().over(window))
        .filter(col("row_number") == 1)
        .drop("row_number")
    )

    latest_path = f"{OUTPUT_BASE}/product_latest_properties"

    latest_properties.write.mode("overwrite").parquet(latest_path)

    print("Latest product properties saved.")

    # Extract latest product categories
    product_categories = (
        latest_properties
        .filter(col("property") == "categoryid")
        .select(
            "itemid",
            col("value").cast("long").alias("categoryid")
        )
    )

    category_path = f"{OUTPUT_BASE}/product_categories"

    product_categories.write.mode("overwrite").parquet(category_path)

    print("Product categories saved.")

    print("Historical records:", properties.count())
    print("Latest property records:", latest_properties.count())
    print("Products with category:", product_categories.count())

    spark.stop()


if __name__ == "__main__":
    clean_product_metadata()

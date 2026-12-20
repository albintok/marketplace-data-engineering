
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, when

spark = (
    SparkSession.builder
    .appName("JoinEventsWithCategories")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

# Read cleaned events and product categories
events = spark.read.parquet(
    "data/processed/events_cleaned_spark"
)

categories = spark.read.parquet(
    "data/processed/product_categories"
)

print("Joining events with product categories...")

# LEFT JOIN to preserve every event
enriched_events = events.join(
    categories,
    on="itemid",
    how="left"
)

# Validate the join
original_count = events.count()
enriched_count = enriched_events.count()

matched_events = enriched_events.filter(
    col("categoryid").isNotNull()
).count()

unmatched_events = enriched_events.filter(
    col("categoryid").isNull()
).count()

print("\n--- JOIN VALIDATION ---")
print("Original event records:", original_count)
print("Enriched event records:", enriched_count)
print("Events with category:", matched_events)
print("Events without category:", unmatched_events)

# Save enriched dataset
output_path = "data/processed/enriched_events"

enriched_events.write.mode("overwrite").parquet(output_path)

print("\nEnriched events saved to:", output_path)

spark.stop()


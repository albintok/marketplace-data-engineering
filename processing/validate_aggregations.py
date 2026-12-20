
from pyspark.sql import SparkSession
from pyspark.sql.functions import sum as spark_sum

spark = (
    SparkSession.builder
    .appName("ValidateAggregations")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

events = spark.read.parquet(
    "data/processed/enriched_events"
)

daily = spark.read.parquet(
    "data/processed/daily_analytics"
)

products = spark.read.parquet(
    "data/processed/product_analytics"
)

categories = spark.read.parquet(
    "data/processed/category_analytics"
)

original_count = events.count()

daily_count = daily.agg(
    spark_sum("event_count")
).first()[0]

product_count = products.agg(
    spark_sum("views"),
    spark_sum("add_to_carts"),
    spark_sum("transactions")
).first()

category_count = categories.agg(
    spark_sum("views"),
    spark_sum("add_to_carts"),
    spark_sum("transactions")
).first()

print("\n--- AGGREGATION VALIDATION ---")

print("Original event records:", original_count)
print("Daily aggregated events:", daily_count)

print("\nProduct totals:")
print("Views:", product_count[0])
print("Add to carts:", product_count[1])
print("Transactions:", product_count[2])

print("\nCategory totals:")
print("Views:", category_count[0])
print("Add to carts:", category_count[1])
print("Transactions:", category_count[2])

spark.stop()


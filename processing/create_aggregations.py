
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, count, countDistinct, to_date,
    sum as spark_sum, when
)

spark = (
    SparkSession.builder
    .appName("MarketplaceAnalytics")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

events = spark.read.parquet(
    "data/processed/enriched_events"
)

# 1. Daily event analytics
daily_analytics = (
    events
    .withColumn("event_date", to_date(col("timestamp")))
    .groupBy("event_date", "event")
    .agg(
        count("*").alias("event_count"),
        countDistinct("visitorid").alias("unique_visitors")
    )
)

daily_analytics.write.mode("overwrite").parquet(
    "data/processed/daily_analytics"
)

# 2. Product analytics
product_analytics = (
    events
    .groupBy("itemid")
    .agg(
        spark_sum(when(col("event") == "view", 1).otherwise(0))
        .alias("views"),
        spark_sum(when(col("event") == "addtocart", 1).otherwise(0))
        .alias("add_to_carts"),
        spark_sum(when(col("event") == "transaction", 1).otherwise(0))
        .alias("transactions"),
        countDistinct("visitorid").alias("unique_visitors")
    )
)

product_analytics.write.mode("overwrite").parquet(
    "data/processed/product_analytics"
)

# 3. Category analytics
category_analytics = (
    events
    .withColumn(
        "category",
        when(col("categoryid").isNull(), "Unknown")
        .otherwise(col("categoryid").cast("string"))
    )
    .groupBy("category")
    .agg(
        spark_sum(when(col("event") == "view", 1).otherwise(0))
        .alias("views"),
        spark_sum(when(col("event") == "addtocart", 1).otherwise(0))
        .alias("add_to_carts"),
        spark_sum(when(col("event") == "transaction", 1).otherwise(0))
        .alias("transactions"),
        countDistinct("visitorid").alias("unique_visitors")
    )
)

category_analytics.write.mode("overwrite").parquet(
    "data/processed/category_analytics"
)

print("All analytical datasets created successfully.")

print("\nDaily analytics:")
daily_analytics.show(10, truncate=False)

print("\nTop 10 products by views:")
product_analytics.orderBy(
    col("views").desc()
).show(10)

print("\nCategory analytics:")
category_analytics.show(10, truncate=False)

spark.stop()


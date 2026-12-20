
from pyspark.sql import SparkSession

def create_spark_session():

    spark = (
        SparkSession.builder
        .appName("MarketplaceDataEngineering")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("ERROR")

    return spark


if __name__ == "__main__":

    spark = create_spark_session()

    print("Spark session created successfully!")
    print("Spark version:", spark.version)
    print("Application name:", spark.sparkContext.appName)

    spark.stop()

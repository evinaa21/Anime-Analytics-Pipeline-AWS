"""
AWS Glue ETL Job for Anime Dataset Processing

This script performs the following operations:
1. Reads raw CSV files from S3 (anime.csv and rating.csv)
2. Cleans and standardizes data types
3. Aggregates user ratings by anime
4. Joins anime metadata with rating statistics
5. Writes curated Parquet files partitioned by year
"""

import sys
from pyspark.sql import SparkSession, functions as F

# Configuration
S3_BUCKET = "s3://anime-analytics-your-bucket-name"  # UPDATE THIS
CSV_OPTIONS = {"header": "true", "inferSchema": "true"}

# Initialize Spark Session
spark = SparkSession.builder.appName("anime-etl-pipeline").getOrCreate()
spark.sparkContext.setLogLevel("INFO")

print("Starting Anime ETL Pipeline...")

# Read raw data from S3
print("Reading raw data from S3...")
try:
    anime_df = spark.read.options(**CSV_OPTIONS).csv(f"{S3_BUCKET}/raw/anime/")
    ratings_df = spark.read.options(**CSV_OPTIONS).csv(f"{S3_BUCKET}/raw/ratings/")
except Exception as e:
    print(f"Error reading data from S3: {e}")
    spark.stop()
    sys.exit(1)

# Data cleaning and transformation
print("Cleaning anime dataset...")
anime_df = (anime_df
    # Standardize column names
    .withColumnRenamed("Anime_id", "anime_id")
    .withColumnRenamed("Name", "title")
    .withColumnRenamed("Type", "type")
    .withColumnRenamed("Episodes", "episodes")
    .withColumnRenamed("Rating", "rating")
    .withColumnRenamed("Members", "members")
    
    # Cast to appropriate data types
    .withColumn("anime_id", F.col("anime_id").cast("int"))
    .withColumn("rating", F.col("rating").cast("double"))
    .withColumn("episodes", F.col("episodes").cast("int"))
    .withColumn("members", F.col("members").cast("long"))
    
    # Extract year from aired_from date
    .withColumn("year", F.year(F.to_date(F.col("aired_from"), "yyyy-MM-dd")))
    
    # Handle null values
    .fillna({"rating": -1.0})
    .fillna({"episodes": 0})
)

print("Cleaning ratings dataset...")
ratings_df = (ratings_df
    # Standardize column names
    .withColumnRenamed("anime_id", "anime_id")
    .withColumnRenamed("rating", "user_rating")
    
    # Cast to appropriate data types
    .withColumn("anime_id", F.col("anime_id").cast("int"))
    .withColumn("user_rating", F.col("user_rating").cast("double"))
    
    # Filter out invalid ratings (0 means not rated)
    .filter(F.col("user_rating") > 0)
)

# Aggregate user ratings
print("Aggregating user ratings...")
ratings_summary = (ratings_df
    .groupBy("anime_id")
    .agg(
        F.count("*").alias("rating_count"),
        F.avg("user_rating").alias("avg_user_rating"),
        F.min("user_rating").alias("min_user_rating"),
        F.max("user_rating").alias("max_user_rating"),
        F.stddev("user_rating").alias("stddev_user_rating")
    )
    .withColumn("avg_user_rating", F.round(F.col("avg_user_rating"), 2))
    .withColumn("stddev_user_rating", F.round(F.col("stddev_user_rating"), 2))
)

# Join anime metadata with ratings
print("Joining anime metadata with ratings statistics...")
anime_curated = (anime_df
    .join(ratings_summary, on="anime_id", how="left")
    .select(
        "anime_id",
        "title",
        "type",
        "episodes",
        "rating",
        "members",
        "year",
        "studio",
        "source",
        "genres",
        "rating_count",
        "avg_user_rating",
        "min_user_rating",
        "max_user_rating",
        "stddev_user_rating"
    )
)

# Display statistics
print("\nData Processing Statistics:")
print(f"Total anime records: {anime_curated.count()}")
print(f"Anime with user ratings: {anime_curated.filter(F.col('rating_count').isNotNull()).count()}")
print(f"Date range: {anime_curated.agg(F.min('year')).collect()[0][0]} - {anime_curated.agg(F.max('year')).collect()[0][0]}")

# Write curated data to S3 as Parquet (partitioned by year)
print("\nWriting curated data to S3...")
try:
    (anime_curated
        .repartition("year")
        .write
        .mode("overwrite")
        .partitionBy("year")
        .parquet(f"{S3_BUCKET}/curated/anime/")
    )
    print("✓ Successfully wrote anime data to S3")
except Exception as e:
    print(f"✗ Error writing data to S3: {e}")
    spark.stop()
    sys.exit(1)

# Cleanup
spark.stop()
print("\n✓ ETL Pipeline completed successfully")

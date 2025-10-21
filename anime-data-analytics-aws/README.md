# Anime Data Analytics Pipeline on AWS

A serverless, cloud-native data pipeline for analyzing anime datasets using AWS services and Grafana. This project demonstrates how to build scalable, cost-efficient analytics infrastructure that ingests raw data, transforms it through ETL processes, and visualizes insights in real-time dashboards.

## Overview

This pipeline automates the complete analytics workflow from raw CSV ingestion to interactive visualizations:

- **Ingest**: Upload raw anime and ratings data to Amazon S3
- **Transform**: Clean and process data using AWS Glue ETL jobs
- **Query**: Run SQL queries directly on S3 data with Amazon Athena
- **Visualize**: Create interactive dashboards with Amazon Managed Grafana

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌────────────┐      ┌─────────┐
│   Raw CSV   │ ───> │   S3 Staging │ ───> │ AWS Glue   │ ───> │  S3     │
│   Files     │      │              │      │   (ETL)    │      │ Curated │
└─────────────┘      └──────────────┘      └────────────┘      └────┬────┘
                                                                      │
                                           ┌──────────────────────────┘
                                           │
                                           ▼
                                      ┌─────────────┐
                                      │   Athena    │
                                      │  (SQL)      │
                                      └──────┬──────┘
                                             │
                                             ▼
                                         ┌─────────────┐
                                         │  Grafana    │
                                         │  Dashboard  │
                                         └─────────────┘
```

## AWS Services Used

| Service | Purpose |
|---------|---------|
| **Amazon S3** | Data lake for raw and processed datasets |
| **AWS Glue** | Serverless ETL service with data catalog |
| **Amazon Athena** | Serverless SQL queries on S3 data |
| **Managed Grafana** | Real-time dashboard and visualization |
| **IAM** | Access control and security |

## Dataset

Source: [Anime Recommendations Database - Kaggle](https://www.kaggle.com/datasets/CooperUnion/anime-recommendations-database)

Files:
- `anime.csv` - Metadata including titles, ratings, episodes, studios, genres, and airing dates
- `rating.csv` - User ratings data

## Prerequisites

- AWS Account with appropriate IAM permissions
- AWS CLI configured with credentials
- Kaggle dataset downloaded locally
- Basic understanding of S3, SQL, and data pipelines

## Setup Instructions

### Step 1: Create S3 Bucket and Folders

1. Navigate to the [S3 Console](https://s3.console.aws.amazon.com/)
2. Create a new bucket: `anime-analytics-{your-name}-{unique-id}`
3. Create the following folder structure inside your bucket:

```
anime-analytics-{your-name}-{unique-id}/
├── raw/
│   ├── anime/
│   └── ratings/
├── curated/
│   ├── anime/
│   └── ratings/
└── athena-results/
```

4. Upload your datasets:
   - `anime.csv` → `raw/anime/`
   - `rating.csv` → `raw/ratings/`

### Step 2: Configure IAM Role for AWS Glue

1. Go to the [IAM Console](https://console.aws.amazon.com/iam/)
2. Create a new role named `AWSGlueServiceRole-Anime`
3. Attach these managed policies:
   - `AWSGlueServiceRole`
   - `AmazonS3FullAccess`
   - `AmazonAthenaFullAccess`

4. Add inline policy for S3 bucket operations:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": "arn:aws:s3:::anime-analytics-*/*"
    },
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::anime-analytics-*"
    }
  ]
}
```

### Step 3: Create Glue Database

1. Open the [AWS Glue Console](https://console.aws.amazon.com/glue/)
2. Navigate to **Data Catalog** → **Databases**
3. Click **Add database**
4. Name: `anime_analytics_db`
5. Click **Create**

### Step 4: Deploy ETL Job

1. Go to **AWS Glue** → **ETL jobs** → **Create job**
2. Choose **Script editor** (Spark, Python 3.9)
3. Configure:
   - Name: `anime-etl-job`
   - Role: `AWSGlueServiceRole-Anime`
   - Max capacity: 2 DPU (Data Processing Units)

4. Copy the ETL script from `scripts/etl_job.py` and paste it into the editor
5. Update `S3_BUCKET` variable with your actual bucket name
6. Click **Save** and then **Run job**
7. Monitor the job in the **Runs** tab until it shows "Succeeded"

The job will:
- Read raw CSV files from S3
- Standardize data types and column names
- Clean and validate records
- Join anime with user ratings data
- Write processed data as Parquet files to the curated folder

### Step 5: Configure Glue Data Catalog

1. In AWS Glue, navigate to **Crawlers**
2. Click **Create crawler**
3. Configure:
   - Name: `anime-curated-crawler`
   - Data source: S3 → `s3://your-bucket/curated/`
   - IAM role: `AWSGlueServiceRole-Anime`
   - Output database: `anime_analytics_db`

4. Click **Run crawler**
5. Once complete, verify tables appear in **Data Catalog** → **Tables**

### Step 6: Query Data with Athena

1. Open the [Athena Console](https://console.aws.amazon.com/athena/)
2. In the query editor, set **Query result location**: `s3://your-bucket/athena-results/`
3. Select database: `anime_analytics_db`
4. Run test queries from `queries/` folder

Example query:
```sql
SELECT title, type, year, avg_user_rating, rating_count
FROM cur_anime
WHERE year IS NOT NULL
ORDER BY rating_count DESC
LIMIT 10;
```

### Step 7: Setup Amazon Managed Grafana

1. Navigate to [Amazon Managed Grafana Console](https://console.aws.amazon.com/grafana/)
2. Click **Create workspace**
3. Configure:
   - Workspace name: `anime-analytics`
   - Authentication: AWS IAM Identity Center (or your preference)
   - Role: Create a new role or use existing with `AmazonAthenaFullAccess` and `AmazonS3ReadOnlyAccess`

4. Once the workspace is active, log in
5. Add data source: **Configuration** → **Data sources** → **Add data source**
6. Select **Athena**
7. Configure:
   - Region: Your AWS region
   - Database: `anime_analytics_db`
   - Workgroup: `primary`
   - Query result location: `s3://your-bucket/athena-results/`

8. Click **Save & test** - you should see "Data source is working"

### Step 8: Create Dashboards

#### Dashboard 1: Anime Production Timeline

```sql
SELECT year, COUNT(*) AS anime_count
FROM cur_anime
WHERE year IS NOT NULL AND year >= 1990
GROUP BY year
ORDER BY year;
```

Visualization: Bar chart - Shows how anime production has evolved over decades

#### Dashboard 2: Top Studios by Rating

```sql
SELECT studio, 
       COUNT(*) AS total_anime,
       ROUND(AVG(avg_user_rating), 2) AS avg_rating
FROM cur_anime
WHERE studio IS NOT NULL AND avg_user_rating IS NOT NULL
GROUP BY studio
HAVING COUNT(*) >= 5
ORDER BY avg_rating DESC
LIMIT 15;
```

Visualization: Horizontal bar chart - Identifies highest-rated production studios

#### Dashboard 3: Rating Distribution

```sql
SELECT 
    ROUND(avg_user_rating, 1) AS rating_bucket,
    COUNT(*) AS count
FROM cur_anime
WHERE avg_user_rating IS NOT NULL
GROUP BY ROUND(avg_user_rating, 1)
ORDER BY rating_bucket;
```

Visualization: Histogram - Shows distribution of anime ratings

#### Dashboard 4: Content Type Breakdown

```sql
SELECT type, COUNT(*) AS count
FROM cur_anime
WHERE type IS NOT NULL
GROUP BY type
ORDER BY count DESC;
```

Visualization: Pie chart - Displays anime format distribution (TV, Movie, OVA, etc.)

#### Dashboard 5: User Engagement Metrics

```sql
SELECT 
    ROUND(AVG(avg_user_rating), 2) AS avg_rating,
    ROUND(AVG(rating_count), 0) AS avg_ratings_per_anime,
    COUNT(*) AS total_anime,
    SUM(rating_count) AS total_ratings
FROM cur_anime;
```

Visualization: Stat panel - Key performance indicators

## Project Structure

```
anime-data-analytics-aws/
├── README.md              # This file
├── scripts/
│   └── etl_job.py        # AWS Glue ETL script
├── queries/
│   ├── production_timeline.sql
│   ├── top_studios.sql
│   ├── rating_distribution.sql
│   ├── content_types.sql
│   └── engagement_metrics.sql
└── docs/
    ├── ARCHITECTURE.md    # Detailed architecture documentation
    └── TROUBLESHOOTING.md # Common issues and solutions
```

## Key Insights You Can Discover

- Which studios produce the highest-rated anime?
- How has anime production volume changed over time?
- What's the relationship between episode count and ratings?
- Which content types (TV, Movie, OVA) are most popular?
- What genres dominate the dataset?
- How do user ratings correlate with production year?

## Cost Optimization Tips

1. **S3 Lifecycle Policies**: Archive old raw data after processing
2. **Glue Job Capacity**: Start with 2 DPU, scale based on data size
3. **Athena Partitioning**: Partition data by year to reduce scanned bytes
4. **Grafana**: Use Managed Grafana's auto-scaling features
5. **Monitor**: Enable AWS Cost Explorer to track spending

## Common Issues and Solutions

See [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for:
- Permission errors in Glue jobs
- Athena query timeouts
- Data type conversion issues
- Grafana connection problems

## Security Best Practices

- Use **IAM roles** instead of long-term credentials
- Enable **S3 bucket encryption** (SSE-S3 or SSE-KMS)
- Apply **least-privilege** IAM policies
- Enable **CloudTrail** for audit logging
- Keep **Grafana credentials** secure in AWS Secrets Manager
- Use **VPC endpoints** for private connectivity (optional)

## Performance Optimization

- Partition curated data by year for faster queries
- Use Parquet format for efficient storage and query performance
- Set appropriate Glue job capacity based on data volume
- Cache frequently-used Grafana dashboards
- Monitor Athena query metrics in CloudWatch

## Advanced Extensions

- **Automated scheduling**: Use EventBridge to run Glue jobs on a schedule
- **Real-time dashboards**: Integrate with Kinesis for streaming data
- **ML insights**: Add SageMaker for predictive analytics
- **Data quality**: Implement AWS Glue Data Quality checks
- **Notifications**: Send Grafana alerts via SNS or Slack

## Resources

- [AWS Glue Documentation](https://docs.aws.amazon.com/glue/)
- [Amazon Athena User Guide](https://docs.aws.amazon.com/athena/)
- [Grafana Documentation](https://grafana.com/docs/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)

## License

This project is licensed under the MIT License - feel free to use and modify for learning and portfolio purposes.

## Feedback

Found an issue or have suggestions? Open an issue on GitHub or reach out directly.

---

**Built with** ☕ **by** [Nidhal Labri](https://linkedin.com/in/nidhal-labri)

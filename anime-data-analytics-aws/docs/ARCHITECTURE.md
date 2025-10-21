# Architecture Overview

## System Design

The pipeline follows a modern data lake architecture pattern with clear separation of concerns:

### Data Flow

```
Raw Data Source
     ↓
S3 Staging (raw/)
     ↓
AWS Glue ETL
     ↓
S3 Data Lake (curated/)
     ↓
Glue Data Catalog
     ↓
Athena Query Engine
     ↓
Grafana Dashboards
```

## Component Details

### 1. Amazon S3 - Data Storage Layer

**Purpose**: Centralized storage for all data assets

**Structure**:
- `raw/` - Original CSV files as received (immutable)
- `curated/` - Processed, cleaned data in Parquet format (partitioned)
- `athena-results/` - Query results and metadata

**Key Characteristics**:
- Serverless, scalable, durable storage
- Partitioned by year for query optimization
- Parquet format for compression and performance
- Lifecycle policies can archive old data

### 2. AWS Glue - ETL & Metadata

**Purpose**: Transform and catalog data

**Components**:
- **Glue Studio**: Visual ETL job creation and editing
- **PySpark Runtime**: Distributed data processing
- **Data Catalog**: Automated metadata management
- **Crawlers**: Auto-discover schema from raw data

**Transformation Steps**:
1. Read CSV files with schema inference
2. Standardize column names and types
3. Clean invalid/null values
4. Join anime with ratings data
5. Aggregate user statistics
6. Write Parquet with partitioning

### 3. Amazon Athena - Query Layer

**Purpose**: SQL interface for data exploration

**Features**:
- No infrastructure to manage
- Direct SQL on S3 data
- Partitioned queries (cost optimization)
- Results cached temporarily
- CloudWatch metrics integration

**Cost Model**:
- Per TB of data scanned ($5/TB)
- Partitioning reduces scan volume
- Compressed Parquet saves ~80% vs CSV

### 4. Amazon Managed Grafana - Visualization

**Purpose**: Interactive dashboards and KPIs

**Features**:
- Athena native data source
- Real-time query execution
- Multiple visualization types
- Alert capabilities
- User access control

## Design Decisions

### Why Parquet?

- **Compression**: 4-5x smaller than CSV
- **Column-oriented**: Faster analytical queries
- **Schema preservation**: Type safety
- **Partitioning**: Query optimization
- **Standard format**: Works with most tools

### Why Glue?

- **Serverless**: No infrastructure management
- **Scalable**: Handles growth automatically
- **Integrated**: Works seamlessly with S3 and Athena
- **Cost-effective**: Pay per DPU-hour used
- **Data Catalog**: Free metadata layer

### Why Athena?

- **Serverless SQL**: No database to provision
- **S3 native**: Works directly on data lake
- **Cost model**: Only pay for scanned data
- **Performance**: Partition pruning and caching
- **Integration**: Works with Grafana out-of-box

## Data Pipeline Characteristics

### Scalability

- Handles datasets from GB to TB
- Automatic horizontal scaling in Glue
- Parallel query execution in Athena
- Grafana can handle thousands of dashboard views

### Performance

- Glue job completes in 5-15 minutes (typical dataset)
- Athena queries execute in 1-5 seconds
- Grafana dashboards render in <2 seconds
- Partitioning optimizes for common filters (year)

### Cost Efficiency

- Estimated monthly cost: $10-50 (varies with usage)
- S3 storage: ~$0.023/GB
- Glue: ~$0.44/DPU-hour
- Athena: $5.00/TB scanned
- Grafana: ~$15/workspace/month

### Security

- **IAM roles** control access
- **S3 encryption** protects data at rest
- **Glue role** limits permissions to necessary resources
- **Grafana permissions** managed via workspace roles
- **VPC endpoints** available for private connectivity

## Data Quality Considerations

### Validation

- Schema inference catches malformed records
- Type casting fails gracefully on invalid data
- Null value handling preserves data integrity
- Duplicate records checked during joins

### Monitoring

- Glue job logs in CloudWatch
- Athena query performance metrics
- S3 metrics and access logs
- Grafana alert notifications

## Extension Points

### For Real-Time Data

Use AWS Glue Streaming or:
- Kinesis Data Firehose → S3 → Athena refresh

### For Machine Learning

Add:
- AWS SageMaker for predictions
- S3 for training data
- Lambda for inference

### For Data Quality

Implement:
- AWS Glue Data Quality rules
- Custom validation in PySpark
- Data profiling jobs

## Compliance & Governance

- **Data lineage**: Tracked via Glue catalog
- **Audit logging**: Enable S3 access logs and CloudTrail
- **Data retention**: Define lifecycle policies
- **Access control**: Use IAM and resource-based policies

## Disaster Recovery

- **S3 versioning**: Enable for data protection
- **Backup strategy**: Cross-region replication
- **Job recovery**: Glue maintains job history
- **Data recovery**: Restore from versioned S3 objects

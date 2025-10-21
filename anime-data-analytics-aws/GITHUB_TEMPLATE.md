# Anime Data Analytics Pipeline on AWS

A serverless, cloud-native data pipeline for analyzing anime datasets using AWS services and Grafana. This project demonstrates how to build scalable, cost-efficient analytics infrastructure that ingests raw data, transforms it through ETL processes, and visualizes insights in real-time dashboards.

## 📚 Documentation

- **[README.md](README.md)** - Complete setup and deployment guide
- **[Quick Reference](QUICKREF.md)** - Fast lookup for commands and queries
- **[Architecture](docs/ARCHITECTURE.md)** - System design and data flow
- **[Troubleshooting](docs/TROUBLESHOOTING.md)** - Common issues and solutions
- **[Deployment](docs/DEPLOYMENT.md)** - Infrastructure setup guide

## 🏗️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Storage** | Amazon S3 |
| **ETL** | AWS Glue (PySpark) |
| **Query** | Amazon Athena (SQL) |
| **Visualization** | Amazon Managed Grafana |
| **Infrastructure** | AWS IAM, CloudWatch |

## 🚀 Quick Start

1. **Prepare your environment**
   ```bash
   aws configure
   ```

2. **Create S3 bucket and folders**
   ```bash
   aws s3 mb s3://anime-analytics-yourname-uniqueid
   aws s3api put-object --bucket anime-analytics-yourname-uniqueid --key raw/anime/
   ```

3. **Upload datasets** to `raw/anime/` and `raw/ratings/`

4. **Deploy via AWS Console** using the [README.md](README.md) step-by-step guide

5. **Create dashboards** using queries from `queries/` folder

## 📊 Key Insights

The pipeline enables analysis of:
- Anime production trends over decades
- Top-rated studios and production companies
- Rating distributions and user engagement
- Content type popularity
- Correlation between metadata and user ratings

## 💰 Cost Estimate

| Service | Monthly | Notes |
|---------|---------|-------|
| S3 | $1-5 | ~1-2 GB storage |
| Glue | $2-10 | 1-5 runs/day |
| Athena | $5-20 | 100-500 queries |
| Grafana | $15 | 1 workspace |
| **Total** | **$23-50** | Based on usage |

## 🔐 Security

- IAM role-based access control
- S3 encryption at rest
- Minimal privilege policies
- CloudTrail audit logging
- VPC endpoint support

## 📁 Project Structure

```
├── README.md              # Main documentation
├── QUICKREF.md            # Quick reference guide
├── scripts/
│   └── etl_job.py        # Glue ETL script
├── queries/
│   ├── production_timeline.sql
│   ├── top_studios.sql
│   ├── rating_distribution.sql
│   ├── content_types.sql
│   └── engagement_metrics.sql
└── docs/
    ├── ARCHITECTURE.md
    ├── TROUBLESHOOTING.md
    └── DEPLOYMENT.md
```

## 🎯 Features

✅ Serverless architecture (no infrastructure to manage)
✅ Scalable to billions of records
✅ Cost-optimized with partitioning
✅ Real-time dashboards
✅ Production-ready code
✅ Complete documentation
✅ Security best practices
✅ Disaster recovery procedures

## 🔗 Resources

- [AWS Glue Documentation](https://docs.aws.amazon.com/glue/)
- [Amazon Athena User Guide](https://docs.aws.amazon.com/athena/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Kaggle Dataset](https://www.kaggle.com/datasets/CooperUnion/anime-recommendations-database)

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

---

**Built with** ☕ **by** [Your Name](https://linkedin.com/in/your-profile)

*Questions or feedback?* Open an issue or reach out directly.

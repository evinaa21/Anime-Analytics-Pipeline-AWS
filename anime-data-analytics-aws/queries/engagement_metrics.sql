-- Key Engagement Metrics
-- Overall dataset statistics and KPIs
-- Use with: Stat panels in Grafana

SELECT 
    COUNT(*) AS total_anime,
    COUNT(DISTINCT studio) AS unique_studios,
    ROUND(AVG(avg_user_rating), 2) AS platform_avg_rating,
    SUM(rating_count) AS total_user_ratings,
    ROUND(AVG(rating_count), 0) AS avg_ratings_per_anime,
    MAX(rating_count) AS most_rated_anime_ratings,
    COUNT(CASE WHEN avg_user_rating >= 8.0 THEN 1 END) AS highly_rated_anime
FROM cur_anime
WHERE avg_user_rating IS NOT NULL;

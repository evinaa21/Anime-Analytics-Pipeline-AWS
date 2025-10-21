-- Rating Distribution
-- Shows how anime ratings are distributed
-- Use with: Histogram visualization

SELECT 
    ROUND(avg_user_rating, 1) AS rating_bucket,
    COUNT(*) AS anime_count
FROM cur_anime
WHERE avg_user_rating IS NOT NULL
GROUP BY ROUND(avg_user_rating, 1)
ORDER BY rating_bucket;

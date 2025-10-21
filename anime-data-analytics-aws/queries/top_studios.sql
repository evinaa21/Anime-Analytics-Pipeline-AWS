-- Top Studios by Rating
-- Identifies studios with highest-rated productions
-- Use with: Horizontal bar chart visualization

SELECT 
    studio,
    COUNT(*) AS total_anime,
    ROUND(AVG(avg_user_rating), 2) AS avg_rating,
    SUM(rating_count) AS total_user_ratings
FROM cur_anime
WHERE studio IS NOT NULL 
    AND avg_user_rating IS NOT NULL
GROUP BY studio
HAVING COUNT(*) >= 5
ORDER BY avg_rating DESC
LIMIT 20;

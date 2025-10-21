-- Production Timeline Query
-- Displays anime production volume by year
-- Use with: Bar chart visualization

SELECT 
    year,
    COUNT(*) AS anime_count,
    ROUND(AVG(avg_user_rating), 2) AS avg_rating_year
FROM cur_anime
WHERE year IS NOT NULL 
    AND year >= 1990
GROUP BY year
ORDER BY year;

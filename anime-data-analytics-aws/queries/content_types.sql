-- Content Type Breakdown
-- Shows distribution of anime by type (TV, Movie, OVA, etc.)
-- Use with: Pie chart or donut visualization

SELECT 
    type,
    COUNT(*) AS count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM cur_anime
WHERE type IS NOT NULL
GROUP BY type
ORDER BY count DESC;

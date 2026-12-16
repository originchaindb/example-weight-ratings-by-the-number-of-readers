-- Weight ratings by the number of readers
-- Run each statement separately in a fresh development database.

CREATE TABLE unishop.reviews (id TEXT PRIMARY KEY, stars BIGINT, votes BIGINT);

INSERT INTO unishop.reviews VALUES ('SeriesA', 5, 1), ('SeriesB', 3, 9);

SELECT AVG(stars) AS simple_mean
FROM unishop.reviews;

SELECT SUM(stars * votes) AS points, SUM(votes) AS readers
FROM unishop.reviews;

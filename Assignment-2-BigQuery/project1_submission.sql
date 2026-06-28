-- ===========================================================================
-- Big Data - Assignment 2
-- Google BigQuery : NCAA Basketball public dataset
-- Name     : Kollipara Sai Teja
-- Roll No. : G25AI1025
--
-- Dataset  : `bigquery-public-data.ncaa_basketball`
-- Notes    : All table names are wrapped in backticks. Each query is followed by
--            the expected answer (from the assignment hand-out) so the output can
--            be checked after running in the BigQuery console.
-- ===========================================================================


-- ---------------------------------------------------------------------------
-- Q1 (1 pt) Name and capacity of Stanford's NCAA basketball team venue.
-- Expected: Maples Pavilion | 7392
-- ---------------------------------------------------------------------------
SELECT venue_name, venue_capacity
FROM `bigquery-public-data.ncaa_basketball.mbb_teams`
WHERE market = 'Stanford';


-- ---------------------------------------------------------------------------
-- Q2 (1 pt) How many games were played at Maples Pavilion in the 2013 season?
-- Expected: 16
-- ---------------------------------------------------------------------------
SELECT COUNT(*) AS games_at_maples_pavilion
FROM `bigquery-public-data.ncaa_basketball.mbb_games_sr`
WHERE venue_name = 'Maples Pavilion'
  AND season = 2013;


-- ---------------------------------------------------------------------------
-- Q3 (1 pt) Teams with the maximum possible red intensity (#FF....) in their
--           color. Output (market, color), ordered alphabetically by market.
--           Hex form is #AABBCC; red intensity is the AA part. Max red = FF.
--           Compare case-insensitively but keep the original colour text.
-- Expected: Idaho State #ff7800, Morehead State #ffc300, North Carolina A&T
--           #ffb82b, Northern Colorado #ffb500, Oklahoma State #FF6600,
--           Pacific #ff6900, South Dakota #ff2310, Syracuse #ff5113,
--           Tennessee-Martin #ff6900
-- ---------------------------------------------------------------------------
SELECT market, color
FROM `bigquery-public-data.ncaa_basketball.team_colors`
WHERE UPPER(SUBSTR(color, 2, 2)) = 'FF'
ORDER BY market;


-- ---------------------------------------------------------------------------
-- Q4 (1 pt) How many HOME games has Stanford won in seasons 2013-2017
--           (inclusive)? Give (#games won, avg Stanford score, avg opponent
--           score). Round decimals to 2 places.
-- Expected: 71 | ~78.04-78.07 | ~64.13-64.21 (any of the listed variants ok)
-- ---------------------------------------------------------------------------
SELECT COUNT(*)                       AS number,
       ROUND(AVG(points), 2)          AS avg_stanford,
       ROUND(AVG(opp_points), 2)      AS avg_opponent
FROM `bigquery-public-data.ncaa_basketball.mbb_teams_games_sr`
WHERE market = 'Stanford'
  AND home_team = TRUE
  AND points > opp_points
  AND season BETWEEN 2013 AND 2017;


-- ---------------------------------------------------------------------------
-- Q5 (2 pts) How many players have been on a team based in the same city where
--            they were born? Use only birth city + state (ignore country).
--            "team based in city" = the team's venue city/state (mbb_teams).
-- Expected: 606
-- ---------------------------------------------------------------------------
SELECT COUNT(DISTINCT p.player_id) AS num_players
FROM `bigquery-public-data.ncaa_basketball.mbb_players_games_sr` AS p
JOIN `bigquery-public-data.ncaa_basketball.mbb_teams` AS t
  ON p.team_id = t.id
WHERE p.birthplace_city  = t.venue_city
  AND p.birthplace_state = t.venue_state
  AND p.birthplace_city  IS NOT NULL
  AND p.birthplace_state IS NOT NULL;


-- ---------------------------------------------------------------------------
-- Q6 (2 pts) Biggest margin of victory in the historical tournament data.
--            Output winning team name, losing team name, winning pts, losing
--            pts, and the win margin.
-- Expected: Jayhawks | Panthers | 110 | 52 | 58
-- ---------------------------------------------------------------------------
SELECT win_name,
       lose_name,
       win_pts,
       lose_pts,
       (win_pts - lose_pts) AS margin
FROM `bigquery-public-data.ncaa_basketball.mbb_historical_tournament_games`
ORDER BY margin DESC
LIMIT 1;


-- ---------------------------------------------------------------------------
-- Q7 (3 pts) What percentage of historical tournament games are upsets?
--            Upset: a team with seed A beats a team with seed B where A > B
--            (the worse-seeded team wins). Round to 2 decimals.
-- Expected: 27.26
-- ---------------------------------------------------------------------------
SELECT ROUND(100 * COUNTIF(win_seed > lose_seed) / COUNT(*), 2) AS upset_percentage
FROM `bigquery-public-data.ncaa_basketball.mbb_historical_tournament_games`;


-- ---------------------------------------------------------------------------
-- Q8 (3 pts) Pairs of teams that are (1) based in the same state and (2) have
--            the same team color. Output (teamA, teamB, state) with the
--            alphabetically-first name on the left, ordered by the first column.
-- Expected: Bearcats | Norse | KY
--           Cougars  | Red Raiders | TX
--           Razorbacks | Red Wolves | AR
-- ---------------------------------------------------------------------------
SELECT LEAST(c1.name, c2.name)    AS teamA,
       GREATEST(c1.name, c2.name) AS teamB,
       t1.venue_state             AS state
FROM `bigquery-public-data.ncaa_basketball.team_colors` AS c1
JOIN `bigquery-public-data.ncaa_basketball.team_colors` AS c2
  ON c1.color = c2.color
 AND c1.id < c2.id
JOIN `bigquery-public-data.ncaa_basketball.mbb_teams` AS t1 ON t1.id = c1.id
JOIN `bigquery-public-data.ncaa_basketball.mbb_teams` AS t2 ON t2.id = c2.id
WHERE t1.venue_state = t2.venue_state
ORDER BY teamA;


-- ---------------------------------------------------------------------------
-- Q9 (3 pts) Three geographical locations (city, state, country) that "made"
--            the most points for Stanford in seasons 2013-2017, and how many
--            points. A location makes points for a team when a player born
--            there scores for that team. Do NOT use the birth_place column.
-- Expected: Phoenix     | AZ | USA | 2223
--           Minneapolis | MN | USA | 1427
--           Rock Island | IL | USA | 1399
-- ---------------------------------------------------------------------------
SELECT p.birthplace_city    AS city,
       p.birthplace_state   AS state,
       p.birthplace_country AS country,
       SUM(p.points)        AS total_points
FROM `bigquery-public-data.ncaa_basketball.mbb_players_games_sr` AS p
WHERE p.team_market = 'Stanford'
  AND p.season BETWEEN 2013 AND 2017
  AND p.birthplace_city IS NOT NULL
GROUP BY city, state, country
ORDER BY total_points DESC
LIMIT 3;


-- ---------------------------------------------------------------------------
-- Q10 (4 pts) Since the 2013 season (inclusive), which teams have had more than
--             5 players score 15+ points in the FIRST half (period 1) in a
--             single game? (Players need not be from the same game; each player
--             counted once.) Output top 5 team markets and the player count,
--             most to least, ties broken by market alphabetically.
-- Expected: Kentucky 14, Oregon 14, UCLA 14, Duke 13, Marquette 13
-- ---------------------------------------------------------------------------
WITH half_scores AS (
  SELECT team_market,
         player_id,
         game_id,
         SUM(points_scored) AS pts
  FROM `bigquery-public-data.ncaa_basketball.mbb_pbp_sr`
  WHERE season >= 2013
    AND period = 1
    AND points_scored IS NOT NULL
  GROUP BY team_market, player_id, game_id
),
qualifying_players AS (
  SELECT DISTINCT team_market, player_id
  FROM half_scores
  WHERE pts >= 15
)
SELECT team_market,
       COUNT(*) AS num_players
FROM qualifying_players
GROUP BY team_market
HAVING COUNT(*) > 5
ORDER BY num_players DESC, team_market ASC
LIMIT 5;


-- ---------------------------------------------------------------------------
-- Q11 (4 pts) Team X is a "top performer" in season Y if no other team had more
--             wins than X that season. Which five teams (by market) were top
--             performers in the most seasons between 1900 and 2000 (inclusive)?
--             Output market and the count; ties broken alphabetically by
--             market. Ignore NULL markets in the final output only.
-- Expected: University of California, Los Angeles 6
--           University of Kentucky 6
--           Texas Southern University 5
--           University of Pennsylvania 5
--           Western Kentucky University 5
-- ---------------------------------------------------------------------------
WITH season_max AS (
  SELECT season, MAX(wins) AS max_wins
  FROM `bigquery-public-data.ncaa_basketball.mbb_historical_teams_seasons`
  WHERE season BETWEEN 1900 AND 2000
  GROUP BY season
),
top_performers AS (
  SELECT s.season, s.market
  FROM `bigquery-public-data.ncaa_basketball.mbb_historical_teams_seasons` AS s
  JOIN season_max AS m
    ON s.season = m.season
   AND s.wins  = m.max_wins
  WHERE s.season BETWEEN 1900 AND 2000
)
SELECT market AS team_market,
       COUNT(*) AS top_performer_count
FROM top_performers
WHERE market IS NOT NULL
GROUP BY market
ORDER BY top_performer_count DESC, team_market ASC
LIMIT 5;

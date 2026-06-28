---
title: "Big Data — Assignment 2"
subtitle: "Google BigQuery — NCAA Basketball Dataset"
author: "Kollipara Sai Teja  (Roll No. G25AI1025)"
date: ""
geometry: margin=2.2cm
fontsize: 11pt
---

# Overview

This assignment uses Google **BigQuery** and the public dataset
`bigquery-public-data.ncaa_basketball`. For every question the plain-English
problem, the standard-SQL query, and the **expected answer** (from the
assignment hand-out) are given. Run each query in the BigQuery console and paste
a full-screen screenshot of the output in the space provided.

> **How to run:** BigQuery Studio → *Compose new query* → paste the SQL → *Run* →
> screenshot the whole screen (query + results). All table names are wrapped in
> backticks as required.

\newpage

# Q1 — Stanford's venue name and capacity  *(1 pt)*

```sql
SELECT venue_name, venue_capacity
FROM `bigquery-public-data.ncaa_basketball.mbb_teams`
WHERE market = 'Stanford';
```

**Expected:** Maples Pavilion — 7392

*Screenshot:*

\vspace{3cm}

# Q2 — Games at Maples Pavilion in the 2013 season  *(1 pt)*

```sql
SELECT COUNT(*) AS games_at_maples_pavilion
FROM `bigquery-public-data.ncaa_basketball.mbb_games_sr`
WHERE venue_name = 'Maples Pavilion'
  AND season = 2013;
```

**Expected:** 16

*Screenshot:*

\vspace{3cm}

\newpage

# Q3 — Teams with maximum red intensity in their colour  *(1 pt)*

Hex colours have the form `#AABBCC`; the red component is `AA`, so maximum red is
`FF`. The comparison is case-insensitive but the original colour text is kept.

```sql
SELECT market, color
FROM `bigquery-public-data.ncaa_basketball.team_colors`
WHERE UPPER(SUBSTR(color, 2, 2)) = 'FF'
ORDER BY market;
```

**Expected (9 rows):** Idaho State `#ff7800`, Morehead State `#ffc300`,
North Carolina A&T `#ffb82b`, Northern Colorado `#ffb500`,
Oklahoma State `#FF6600`, Pacific `#ff6900`, South Dakota `#ff2310`,
Syracuse `#ff5113`, Tennessee-Martin `#ff6900`.

*Screenshot:*

\vspace{3cm}

# Q4 — Stanford home wins, seasons 2013–2017  *(1 pt)*

```sql
SELECT COUNT(*)                  AS number,
       ROUND(AVG(points), 2)     AS avg_stanford,
       ROUND(AVG(opp_points), 2) AS avg_opponent
FROM `bigquery-public-data.ncaa_basketball.mbb_teams_games_sr`
WHERE market = 'Stanford'
  AND home_team = TRUE
  AND points > opp_points
  AND season BETWEEN 2013 AND 2017;
```

**Expected:** 71 games — avg Stanford ≈ 78.04–78.07, avg opponent ≈ 64.13–64.21
(any of the hand-out variants is acceptable).

*Screenshot:*

\vspace{3cm}

\newpage

# Q5 — Players on a team in their birth city  *(2 pts)*

Counts players whose birth city **and** state equal the team's venue city/state.

```sql
SELECT COUNT(DISTINCT p.player_id) AS num_players
FROM `bigquery-public-data.ncaa_basketball.mbb_players_games_sr` AS p
JOIN `bigquery-public-data.ncaa_basketball.mbb_teams` AS t
  ON p.team_id = t.id
WHERE p.birthplace_city  = t.venue_city
  AND p.birthplace_state = t.venue_state
  AND p.birthplace_city  IS NOT NULL
  AND p.birthplace_state IS NOT NULL;
```

**Expected:** 606

*Screenshot:*

\vspace{3cm}

# Q6 — Biggest margin of victory in historical tournament data  *(2 pts)*

```sql
SELECT win_name,
       lose_name,
       win_pts,
       lose_pts,
       (win_pts - lose_pts) AS margin
FROM `bigquery-public-data.ncaa_basketball.mbb_historical_tournament_games`
ORDER BY margin DESC
LIMIT 1;
```

**Expected:** Jayhawks — Panthers — 110 — 52 — 58

*Screenshot:*

\vspace{3cm}

\newpage

# Q7 — Percentage of historical tournament games that are upsets  *(3 pts)*

An upset is when a team with seed A beats a team with seed B and A > B (the
worse-seeded team wins).

```sql
SELECT ROUND(100 * COUNTIF(win_seed > lose_seed) / COUNT(*), 2) AS upset_percentage
FROM `bigquery-public-data.ncaa_basketball.mbb_historical_tournament_games`;
```

**Expected:** 27.26

*Screenshot:*

\vspace{3cm}

# Q8 — Same-state teams that share a colour  *(3 pts)*

```sql
SELECT LEAST(c1.name, c2.name)    AS teamA,
       GREATEST(c1.name, c2.name) AS teamB,
       t1.venue_state             AS state
FROM `bigquery-public-data.ncaa_basketball.team_colors` AS c1
JOIN `bigquery-public-data.ncaa_basketball.team_colors` AS c2
  ON c1.color = c2.color AND c1.id < c2.id
JOIN `bigquery-public-data.ncaa_basketball.mbb_teams` AS t1 ON t1.id = c1.id
JOIN `bigquery-public-data.ncaa_basketball.mbb_teams` AS t2 ON t2.id = c2.id
WHERE t1.venue_state = t2.venue_state
ORDER BY teamA;
```

**Expected:** Bearcats — Norse — KY; Cougars — Red Raiders — TX;
Razorbacks — Red Wolves — AR.

*Screenshot:*

\vspace{3cm}

\newpage

# Q9 — Top 3 birthplace locations by points for Stanford (2013–2017)  *(3 pts)*

A location "makes" points for a team when a player born there scores for that
team. The `birth_place` column is intentionally **not** used.

```sql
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
```

**Expected:** Phoenix/AZ/USA — 2223; Minneapolis/MN/USA — 1427;
Rock Island/IL/USA — 1399.

*Screenshot:*

\vspace{3cm}

# Q10 — Teams with > 5 players scoring 15+ in the first half (since 2013)  *(4 pts)*

```sql
WITH half_scores AS (
  SELECT team_market, player_id, game_id, SUM(points_scored) AS pts
  FROM `bigquery-public-data.ncaa_basketball.mbb_pbp_sr`
  WHERE season >= 2013 AND period = 1 AND points_scored IS NOT NULL
  GROUP BY team_market, player_id, game_id
),
qualifying_players AS (
  SELECT DISTINCT team_market, player_id
  FROM half_scores
  WHERE pts >= 15
)
SELECT team_market, COUNT(*) AS num_players
FROM qualifying_players
GROUP BY team_market
HAVING COUNT(*) > 5
ORDER BY num_players DESC, team_market ASC
LIMIT 5;
```

**Expected:** Kentucky 14, Oregon 14, UCLA 14, Duke 13, Marquette 13.

*Screenshot:*

\vspace{3cm}

\newpage

# Q11 — Most-frequent top performers, 1900–2000  *(4 pts)*

Team X is a top performer in a season if no other team had more wins that season.

```sql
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
    ON s.season = m.season AND s.wins = m.max_wins
  WHERE s.season BETWEEN 1900 AND 2000
)
SELECT market AS team_market, COUNT(*) AS top_performer_count
FROM top_performers
WHERE market IS NOT NULL
GROUP BY market
ORDER BY top_performer_count DESC, team_market ASC
LIMIT 5;
```

**Expected:** University of California, Los Angeles 6; University of Kentucky 6;
Texas Southern University 5; University of Pennsylvania 5;
Western Kentucky University 5.

*Screenshot:*

\vspace{3cm}

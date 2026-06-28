---
title: "Big Data — Assignment 1"
subtitle: "Music Recommendation System using SQLite"
author: "Kollipara Sai Teja  (Roll No. G25AI1025)"
date: ""
geometry: margin=2.2cm
fontsize: 11pt
---

# Overview

This assignment builds a small music-streaming database in **SQLite** with four
tables — `Users`, `Songs`, `Listens`, and `Recommendations` — loads sample data,
runs a set of SQL exploration queries, and then implements a simple
collaborative-filtering recommender. The graded portion (Tasks 1–5) inserts the
generated recommendations into the `Recommendations` table, produces the
recommendations for **Minnie**, recomputes them on the basis of **listen time**,
and compares the two approaches.

All code was executed end-to-end; the outputs shown below are the actual results
produced by the program.

# 1. Schema

```sql
CREATE TABLE Users (
    user_id INTEGER PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    email   VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE Songs (
    song_id INTEGER PRIMARY KEY,
    title   VARCHAR(100) NOT NULL,
    artist  VARCHAR(100) NOT NULL,
    genre   VARCHAR(100)
);

CREATE TABLE Listens (
    listen_id   INTEGER PRIMARY KEY,
    user_id     INTEGER NOT NULL,
    song_id     INTEGER NOT NULL,
    rating      FLOAT,
    listen_time TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (song_id) REFERENCES Songs(song_id)
);

CREATE TABLE Recommendations (
    recommendation_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    recommendation_time TIMESTAMP,
    user_id             INTEGER NOT NULL,
    song_id             INTEGER NOT NULL,
    method              VARCHAR(20),
    FOREIGN KEY (user_id) REFERENCES Users(user_id),
    FOREIGN KEY (song_id) REFERENCES Songs(song_id)
);
```

# 2. Sample data

**Users**

| user_id | name   | email              |
|--------:|--------|--------------------|
| 1 | Mickey | mickey@example.com |
| 2 | Minnie | minnie@example.com |
| 3 | Daffy  | daffy@example.com  |
| 4 | Pluto  | pluto@example.com  |

**Songs**

| song_id | title | artist | genre |
|--:|--------------------|--------------|---------|
| 1 | Evermore | Taylor Swift | Pop |
| 2 | Willow | Taylor Swift | Pop |
| 3 | Shape of You | Ed Sheeran | Rock |
| 4 | Photograph | Ed Sheeran | Rock |
| 5 | Shivers | Ed Sheeran | Rock |
| 6 | Yesterday | Beatles | Classic |
| 7 | Yellow Submarine | Beatles | Classic |
| 8 | Hey Jude | Beatles | Classic |
| 9 | Bad Blood | Taylor Swift | Rock |
| 10 | DJ Mix | DJ | NULL |

**Listens**

| listen_id | user_id | song_id | rating | listen_time |
|--:|--:|--:|--:|---------------------|
| 1 | 1 | 1 | 4.5 | 2024-08-30 14:35:00 |
| 2 | 1 | 2 | 4.2 | NULL |
| 3 | 1 | 6 | 3.9 | 2024-08-29 10:15:00 |
| 4 | 2 | 2 | 4.7 | NULL |
| 5 | 2 | 7 | 4.6 | 2024-08-28 09:20:00 |
| 6 | 2 | 8 | 3.9 | 2024-08-27 16:45:00 |
| 7 | 3 | 1 | 2.9 | NULL |
| 8 | 3 | 2 | 4.9 | 2024-08-26 12:30:00 |
| 9 | 3 | 6 | NULL | NULL |

# 3. Exploration queries

**Distinct genres**

```sql
SELECT DISTINCT genre FROM Songs;
```

Result: `Pop`, `Rock`, `Classic`, `NULL`.

**Number of songs by every artist per genre**

```sql
SELECT artist, genre, COUNT(*) AS num_songs
FROM Songs GROUP BY artist, genre;
```

| artist | genre | num_songs |
|--------------|---------|--:|
| Beatles | Classic | 3 |
| DJ | NULL | 1 |
| Ed Sheeran | Rock | 3 |
| Taylor Swift | Pop | 2 |
| Taylor Swift | Rock | 1 |

**Average rating of every song**

```sql
SELECT Songs.song_id, Songs.title, Songs.artist,
       ROUND(AVG(Listens.rating), 2) AS avg_rating
FROM Songs JOIN Listens ON Songs.song_id = Listens.song_id
GROUP BY Songs.song_id, Songs.title, Songs.artist;
```

| song_id | title | artist | avg_rating |
|--:|-----------|--------------|--:|
| 1 | Evermore | Taylor Swift | 3.7 |
| 2 | Willow | Taylor Swift | 4.6 |
| 6 | Yesterday | Beatles | 3.9 |
| 7 | Yellow Submarine | Beatles | 4.6 |
| 8 | Hey Jude | Beatles | 3.9 |

**Popular songs (by number of listens)**

```sql
SELECT Songs.song_id, Songs.title, Songs.artist,
       COUNT(Listens.song_id) AS num_listens
FROM Songs JOIN Listens ON Songs.song_id = Listens.song_id
GROUP BY Songs.song_id, Songs.title, Songs.artist
ORDER BY num_listens DESC;
```

| song_id | title | artist | num_listens |
|--:|-----------|--------------|--:|
| 2 | Willow | Taylor Swift | 3 |
| 1 | Evermore | Taylor Swift | 2 |
| 6 | Yesterday | Beatles | 2 |
| 7 | Yellow Submarine | Beatles | 1 |
| 8 | Hey Jude | Beatles | 1 |

# 4. Recommendation logic (static)

The recommender finds **song pairs shared by more than one user**, then
recommends the second song of a pair to every user who listened to the first
song but not the second. The *static* version treats every row in `Listens` as
an interaction.

```sql
WITH song_similarity AS (
    SELECT u1.song_id AS song1, u2.song_id AS song2, COUNT(*) AS common_users
    FROM Listens u1
    JOIN Listens u2 ON u1.user_id = u2.user_id AND u1.song_id != u2.song_id
    GROUP BY u1.song_id, u2.song_id
    HAVING COUNT(*) > 1
),
recs AS (
    SELECT DISTINCT L.user_id AS user_id, ss.song2 AS song_id
    FROM song_similarity ss
    JOIN Listens L ON L.song_id = ss.song1
    WHERE ss.song2 NOT IN (SELECT song_id FROM Listens t WHERE t.user_id = L.user_id)
)
SELECT user_id, song_id FROM recs ORDER BY user_id, song_id;
```

**Song-similarity pairs (shared by > 1 user)**

| song1 | song2 | common_users |
|--:|--:|--:|
| 1 | 2 | 2 |
| 1 | 6 | 2 |
| 2 | 1 | 2 |
| 2 | 6 | 2 |
| 6 | 1 | 2 |
| 6 | 2 | 2 |

# 5. Graded tasks

## Task 1 — Insert recommendations into the Recommendations table

The static recommendations (user_id, song_id) are `(2, 1)` and `(2, 6)`. After
inserting them with `method = 'static'`:

| recommendation_id | user_id | song_id | method |
|--:|--:|--:|--------|
| 1 | 2 | 1 | static |
| 2 | 2 | 6 | static |

## Task 2 — Recommendations for Minnie

```sql
SELECT u.name AS user, s.song_id, s.title, s.artist
FROM Recommendations r
JOIN Users u ON u.user_id = r.user_id
JOIN Songs s ON s.song_id = r.song_id
WHERE u.name = 'Minnie' AND r.method = 'static'
ORDER BY s.song_id;
```

| user | song_id | title | artist |
|--------|--:|-----------|--------------|
| Minnie | 1 | Evermore | Taylor Swift |
| Minnie | 6 | Yesterday | Beatles |

Minnie shares the song *Willow* with Mickey and Daffy, who in turn listened to
*Evermore* and *Yesterday*; those two songs are therefore recommended to her.

## Task 3 — Recompute recommendations on the basis of listen time

Only rows that were **actually played** (`listen_time IS NOT NULL`) are treated
as real interactions.

```sql
WITH played AS (
    SELECT user_id, song_id FROM Listens WHERE listen_time IS NOT NULL
),
song_similarity AS (
    SELECT p1.song_id AS song1, p2.song_id AS song2, COUNT(*) AS common_users
    FROM played p1
    JOIN played p2 ON p1.user_id = p2.user_id AND p1.song_id != p2.song_id
    GROUP BY p1.song_id, p2.song_id
    HAVING COUNT(*) > 1
),
recs AS (
    SELECT DISTINCT pl.user_id AS user_id, ss.song2 AS song_id
    FROM song_similarity ss
    JOIN played pl ON pl.song_id = ss.song1
    WHERE ss.song2 NOT IN (SELECT song_id FROM played t WHERE t.user_id = pl.user_id)
)
SELECT user_id, song_id FROM recs ORDER BY user_id, song_id;
```

After keeping only played songs the per-user sets become Mickey `{1, 6}`,
Minnie `{7, 8}`, Daffy `{2}`. No pair of songs is shared by more than one user,
so the similarity set is empty.

## Task 4 — New (listen-time based) recommendations

The listen-time query returns **no rows** — no recommendations are produced for
any user, including Minnie.

| method | num_recommendations |
|------------|--:|
| static | 2 |
| listen_time | 0 |

## Task 5 — Difference between the two methods

| | Static method (Task 2) | Listen-time method (Task 4) |
|---|---|---|
| Interactions used | every row in `Listens` | only rows with `listen_time IS NOT NULL` |
| Recommendations for Minnie | Evermore (1), Yesterday (6) | *none* |

The **static** method counts every `Listens` row as an interaction, including
rows whose `listen_time` is `NULL` (songs that were queued or rated but never
actually played). Under this method Mickey and Daffy share the song set
{Evermore, Willow, Yesterday}; because Minnie also listened to Willow, she is
recommended Evermore and Yesterday.

The **listen-time** method keeps only songs that were genuinely played. After
that filter no pair of songs is shared by more than one user, so the similarity
set is empty and no recommendations are produced.

**Conclusion.** The static method over-estimates user similarity by treating
un-played entries as real listens, which inflates the recommendations. The
listen-time method is stricter and more faithful to actual behaviour but, on
this small dataset, is too sparse to recommend anything. A production system
usually blends the two — real plays as the primary signal, with weaker signals
(ratings, saved/queued songs) as a fallback when play history is sparse.

"""
Big Data - Assignment 1
Music Recommendation System using SQLite
Name      : Kollipara Sai Teja
Roll No.  : G25AI1025

This script builds a small music-streaming schema (Users, Songs, Listens,
Recommendations), loads sample data, runs a set of SQL exploration queries,
and then completes the graded tasks:

  1. Insert collaborative-filtering recommendations into the Recommendations table.
  2. Generate the recommendations for Minnie.
  3. Re-do recommendation generation on the basis of listen time.
  4. Generate the new (listen-time based) recommendations.
  5. Compare the listen-time based method with the static method of step 2.

Standard-library `sqlite3` is used so the script runs anywhere without extra
packages.
"""

import sqlite3

DB_NAME = "music_streaming_1.db"


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def run_sql(conn, caption, query):
    """Execute a SELECT and pretty-print the result as a simple text table."""
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description] if cur.description else []
    print("\n" + "=" * 70)
    print(caption)
    print("-" * 70)
    if cols:
        print(" | ".join(str(c) for c in cols))
        print("-" * 70)
    if not rows:
        print("(no rows)")
    for r in rows:
        print(" | ".join("NULL" if v is None else str(v) for v in r))
    print("=" * 70)
    return rows


def exec_sql(conn, query):
    cur = conn.cursor()
    cur.execute(query)
    conn.commit()


# --------------------------------------------------------------------------- #
# Schema
# --------------------------------------------------------------------------- #
def create_schema(conn):
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY,
            name    VARCHAR(100) NOT NULL,
            email   VARCHAR(100) NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS Songs (
            song_id INTEGER PRIMARY KEY,
            title   VARCHAR(100) NOT NULL,
            artist  VARCHAR(100) NOT NULL,
            genre   VARCHAR(100)
        );

        CREATE TABLE IF NOT EXISTS Listens (
            listen_id   INTEGER PRIMARY KEY,
            user_id     INTEGER NOT NULL,
            song_id     INTEGER NOT NULL,
            rating      FLOAT,
            listen_time TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES Users(user_id),
            FOREIGN KEY (song_id) REFERENCES Songs(song_id)
        );

        CREATE TABLE IF NOT EXISTS Recommendations (
            recommendation_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            recommendation_time TIMESTAMP,
            user_id             INTEGER NOT NULL,
            song_id             INTEGER NOT NULL,
            method              VARCHAR(20),
            FOREIGN KEY (user_id) REFERENCES Users(user_id),
            FOREIGN KEY (song_id) REFERENCES Songs(song_id)
        );
        """
    )
    conn.commit()


def load_data(conn):
    cur = conn.cursor()
    for t in ("Recommendations", "Listens", "Songs", "Users"):
        cur.execute(f"DELETE FROM {t};")

    cur.execute(
        """
        INSERT INTO Users (user_id, name, email) VALUES
            (1, 'Mickey', 'mickey@example.com'),
            (2, 'Minnie', 'minnie@example.com'),
            (3, 'Daffy',  'daffy@example.com'),
            (4, 'Pluto',  'pluto@example.com');
        """
    )

    cur.execute(
        """
        INSERT INTO Songs (song_id, title, artist, genre) VALUES
            (1,  'Evermore',         'Taylor Swift', 'Pop'),
            (2,  'Willow',           'Taylor Swift', 'Pop'),
            (3,  'Shape of You',     'Ed Sheeran',   'Rock'),
            (4,  'Photograph',       'Ed Sheeran',   'Rock'),
            (5,  'Shivers',          'Ed Sheeran',   'Rock'),
            (6,  'Yesterday',        'Beatles',      'Classic'),
            (7,  'Yellow Submarine', 'Beatles',      'Classic'),
            (8,  'Hey Jude',         'Beatles',      'Classic'),
            (9,  'Bad Blood',        'Taylor Swift', 'Rock'),
            (10, 'DJ Mix',           'DJ',           NULL);
        """
    )

    cur.execute(
        """
        INSERT INTO Listens (listen_id, user_id, song_id, rating, listen_time) VALUES
            (1, 1, 1, 4.5, '2024-08-30 14:35:00'),
            (2, 1, 2, 4.2, NULL),
            (3, 1, 6, 3.9, '2024-08-29 10:15:00'),
            (4, 2, 2, 4.7, NULL),
            (5, 2, 7, 4.6, '2024-08-28 09:20:00'),
            (6, 2, 8, 3.9, '2024-08-27 16:45:00'),
            (7, 3, 1, 2.9, NULL),
            (8, 3, 2, 4.9, '2024-08-26 12:30:00'),
            (9, 3, 6, NULL, NULL);
        """
    )
    conn.commit()


# --------------------------------------------------------------------------- #
# Exploration queries (mirror of the class notebook)
# --------------------------------------------------------------------------- #
def exploration_queries(conn):
    run_sql(conn, "Users", "SELECT * FROM Users;")
    run_sql(conn, "Songs", "SELECT * FROM Songs;")
    run_sql(conn, "Listens", "SELECT * FROM Listens;")

    run_sql(conn, "Classic genre songs",
            "SELECT title, artist FROM Songs WHERE genre = 'Classic';")

    run_sql(conn, "Classic songs whose title starts with 'Ye'",
            "SELECT title, artist FROM Songs WHERE genre='Classic' AND title LIKE 'Ye%';")

    run_sql(conn, "Distinct genres",
            "SELECT DISTINCT genre FROM Songs;")

    run_sql(conn, "Number of songs by Taylor Swift per genre",
            """SELECT artist, genre, COUNT(*) AS num_songs FROM Songs
               WHERE artist='Taylor Swift' GROUP BY artist, genre;""")

    run_sql(conn, "Number of songs by every artist per genre",
            "SELECT artist, genre, COUNT(*) AS num_songs FROM Songs GROUP BY artist, genre;")

    run_sql(conn, "One large joined table (Songs + Listens + Users)",
            """SELECT Songs.title, Songs.artist, Users.name, Listens.rating, Listens.listen_time
               FROM Songs
               LEFT JOIN Listens ON Songs.song_id = Listens.song_id
               LEFT JOIN Users   ON Listens.user_id = Users.user_id;""")

    run_sql(conn, "Highly rated songs (rating > 4.6)",
            """SELECT Songs.song_id, Songs.title, Songs.artist, Listens.rating
               FROM Songs JOIN Listens ON Songs.song_id = Listens.song_id
               WHERE Listens.rating > 4.6;""")

    run_sql(conn, "Average rating of every song",
            """SELECT Songs.song_id, Songs.title, Songs.artist,
                      ROUND(AVG(Listens.rating), 2) AS avg_rating
               FROM Songs JOIN Listens ON Songs.song_id = Listens.song_id
               GROUP BY Songs.song_id, Songs.title, Songs.artist;""")

    run_sql(conn, "Popular songs (by number of listens)",
            """SELECT Songs.song_id, Songs.title, Songs.artist,
                      COUNT(Listens.song_id) AS num_listens
               FROM Songs JOIN Listens ON Songs.song_id = Listens.song_id
               GROUP BY Songs.song_id, Songs.title, Songs.artist
               ORDER BY num_listens DESC;""")

    run_sql(conn, "Songs by Ed Sheeran and Taylor Swift",
            "SELECT title, artist FROM Songs WHERE artist IN ('Ed Sheeran','Taylor Swift');")

    run_sql(conn, "Songs in Pop or Rock (UNION)",
            """SELECT title, artist FROM Songs WHERE genre='Pop'
               UNION
               SELECT title, artist FROM Songs WHERE genre='Rock';""")


# --------------------------------------------------------------------------- #
# Recommendation logic
# --------------------------------------------------------------------------- #
# Static collaborative filtering: uses EVERY row in Listens (a row is treated as
# an interaction regardless of whether the song was actually played).
STATIC_RECS_CTE = """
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
    WHERE ss.song2 NOT IN (
        SELECT song_id FROM Listens t WHERE t.user_id = L.user_id
    )
)
SELECT user_id, song_id FROM recs ORDER BY user_id, song_id
"""

# Listen-time based collaborative filtering: only rows that were ACTUALLY played
# (listen_time IS NOT NULL) are considered real interactions.
TIME_RECS_CTE = """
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
    WHERE ss.song2 NOT IN (
        SELECT song_id FROM played t WHERE t.user_id = pl.user_id
    )
)
SELECT user_id, song_id FROM recs ORDER BY user_id, song_id
"""


def task1_insert_static_recs(conn):
    """Task 1: compute static recommendations and insert them into Recommendations."""
    run_sql(conn, "TASK 1a - Song similarity pairs (shared by > 1 user, all listens)",
            """SELECT u1.song_id AS song1, u2.song_id AS song2, COUNT(*) AS common_users
               FROM Listens u1
               JOIN Listens u2 ON u1.user_id=u2.user_id AND u1.song_id != u2.song_id
               GROUP BY u1.song_id, u2.song_id
               HAVING COUNT(*) > 1
               ORDER BY song1, song2;""")

    rows = run_sql(conn, "TASK 1b - Static recommendations (user_id, song_id)",
                   STATIC_RECS_CTE)

    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO Recommendations (recommendation_time, user_id, song_id, method) "
        "VALUES (datetime('now'), ?, ?, 'static');",
        rows,
    )
    conn.commit()

    run_sql(conn, "TASK 1c - Recommendations table after inserting static recs",
            """SELECT recommendation_id, user_id, song_id, method
               FROM Recommendations WHERE method='static' ORDER BY user_id, song_id;""")


def task2_recs_for_minnie(conn):
    """Task 2: the recommendations generated for Minnie (static method)."""
    run_sql(conn, "TASK 2 - Recommendations for Minnie (static method)",
            """SELECT u.name AS user, s.song_id, s.title, s.artist
               FROM Recommendations r
               JOIN Users u ON u.user_id = r.user_id
               JOIN Songs s ON s.song_id = r.song_id
               WHERE u.name = 'Minnie' AND r.method = 'static'
               ORDER BY s.song_id;""")


def task3_4_listen_time_recs(conn):
    """Task 3 & 4: recompute recommendations on the basis of listen time, insert them."""
    run_sql(conn, "TASK 3a - Song similarity using only actually-played listens",
            """WITH played AS (SELECT user_id, song_id FROM Listens WHERE listen_time IS NOT NULL)
               SELECT p1.song_id AS song1, p2.song_id AS song2, COUNT(*) AS common_users
               FROM played p1
               JOIN played p2 ON p1.user_id=p2.user_id AND p1.song_id != p2.song_id
               GROUP BY p1.song_id, p2.song_id
               HAVING COUNT(*) > 1
               ORDER BY song1, song2;""")

    rows = run_sql(conn, "TASK 4a - Listen-time based recommendations (user_id, song_id)",
                   TIME_RECS_CTE)

    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO Recommendations (recommendation_time, user_id, song_id, method) "
        "VALUES (datetime('now'), ?, ?, 'listen_time');",
        rows,
    )
    conn.commit()

    run_sql(conn, "TASK 4b - Listen-time based recommendations for Minnie",
            """SELECT u.name AS user, s.song_id, s.title, s.artist
               FROM Recommendations r
               JOIN Users u ON u.user_id = r.user_id
               JOIN Songs s ON s.song_id = r.song_id
               WHERE u.name='Minnie' AND r.method='listen_time'
               ORDER BY s.song_id;""")


def task5_compare(conn):
    """Task 5: compare both methods side by side."""
    run_sql(conn, "TASK 5 - Side-by-side count of recommendations per method",
            """SELECT method, COUNT(*) AS num_recommendations
               FROM Recommendations GROUP BY method;""")

    print(
        "\nTASK 5 - Discussion\n" + "-" * 70 + "\n"
        "The STATIC method counts every row in Listens as an interaction, even\n"
        "rows whose listen_time is NULL (songs that were queued / rated but never\n"
        "actually played). Under this method Mickey and Daffy both appear to share\n"
        "the same set of songs {Evermore, Willow, Yesterday}, so Minnie - who has\n"
        "Willow in common with them - is recommended Evermore (1) and Yesterday (6).\n\n"
        "The LISTEN-TIME method keeps only rows that were actually played\n"
        "(listen_time IS NOT NULL). After that filter no pair of songs is shared by\n"
        "more than one user, so the song-similarity set is empty and NO\n"
        "recommendations are produced for any user, including Minnie.\n\n"
        "Difference: the static method over-estimates similarity because it treats\n"
        "un-played entries as genuine listens, which inflates the recommendations.\n"
        "The listen-time method is stricter and more faithful to real behaviour, but\n"
        "on this small dataset it is too sparse to recommend anything. In practice a\n"
        "good system blends both: use real plays as the primary signal and fall back\n"
        "to weaker signals (ratings, queued songs) only when play data is sparse."
    )


def main():
    conn = sqlite3.connect(DB_NAME)
    try:
        create_schema(conn)
        load_data(conn)
        exploration_queries(conn)
        task1_insert_static_recs(conn)
        task2_recs_for_minnie(conn)
        task3_4_listen_time_recs(conn)
        task5_compare(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()

# Big Data — Assignments

**Name:** Kollipara Sai Teja
**Roll No.:** G25AI1025

This repository contains my submissions for the Big Data course. Each assignment
lives in its own folder with the code, a runnable script/notebook, and a report
(PDF) intended for submission.

| # | Topic | System | Folder |
|---|-------|--------|--------|
| 1 | Music recommendation (SQL fundamentals + collaborative filtering) | SQLite | [`Assignment-1-SQLite`](Assignment-1-SQLite) |
| 2 | NCAA Basketball analytics (11 SQL queries) | Google BigQuery | [`Assignment-2-BigQuery`](Assignment-2-BigQuery) |

More assignments will be added here as the course progresses.

## Assignment 1 — SQLite
A small music-streaming schema (`Users`, `Songs`, `Listens`, `Recommendations`)
with sample data, exploration queries, and a collaborative-filtering recommender.
The graded tasks insert recommendations, generate them for a specific user,
recompute them on the basis of listen time, and compare the two methods.

- `music_recommendation.py` — runnable, dependency-free Python (standard-library `sqlite3`).
- `music_recommendation.ipynb` — Colab/Jupyter notebook version.
- `Assignment1_Report.pdf` — written report with queries and outputs.

Run it:
```bash
cd Assignment-1-SQLite
python3 music_recommendation.py
```

## Assignment 2 — Google BigQuery
Eleven standard-SQL queries over `bigquery-public-data.ncaa_basketball`.

- `project1_submission.sql` — all queries with the expected answers as comments.
- `Assignment2_Report.pdf` — report with each question, its query, and expected answer.

Run each query in the BigQuery console (BigQuery Studio → *Compose new query*).

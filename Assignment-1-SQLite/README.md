# Assignment 1 — Music Recommendation System (SQLite)

**Name:** Kollipara Sai Teja · **Roll No.:** G25AI1025

## Contents
- `music_recommendation.py` — runnable Python script (uses standard-library `sqlite3`, no installs needed).
- `music_recommendation.ipynb` — notebook version for Google Colab / Jupyter.
- `Assignment1_Report.pdf` — report with schema, queries, outputs, and the Task 1–5 answers.

## What it does
1. Creates `Users`, `Songs`, `Listens`, `Recommendations`.
2. Loads sample data and runs exploration queries (filters, `GROUP BY`, joins, `UNION`, aggregates).
3. **Task 1:** computes collaborative-filtering recommendations and inserts them into `Recommendations`.
4. **Task 2:** generates the recommendations for Minnie.
5. **Task 3 & 4:** recomputes and inserts recommendations using only actually-played listens (`listen_time IS NOT NULL`).
6. **Task 5:** compares the static and listen-time based methods.

## Run
```bash
python3 music_recommendation.py
```
In Colab, open the notebook and run all cells (the first cell installs `pysqlite3`).

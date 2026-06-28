# Assignment 2 — NCAA Basketball Analytics (Google BigQuery)

**Name:** Kollipara Sai Teja · **Roll No.:** G25AI1025

## Contents
- `project1_submission.sql` — all 11 standard-SQL queries, each followed by the expected answer as a comment.
- `Assignment2_Report.pdf` — report with each question, its query, and the expected answer, plus space to paste output screenshots.

## Dataset
`bigquery-public-data.ncaa_basketball` (a Google public dataset; table names are wrapped in backticks).

## How to run
1. Open **BigQuery Studio** → *Compose new query*.
2. Paste a query from `project1_submission.sql` and click **Run**.
3. Take a full-screen screenshot of the query + result and place it under the
   matching question in the report for submission.

## Questions covered
1. Stanford's venue name and capacity
2. Games at Maples Pavilion in 2013
3. Teams with maximum red intensity in their colour
4. Stanford home wins, 2013–2017
5. Players on a team based in their birth city
6. Biggest margin of victory in historical tournament data
7. Percentage of historical tournament games that are upsets
8. Same-state teams that share a colour
9. Top 3 birthplace locations by points for Stanford (2013–2017)
10. Teams with > 5 players scoring 15+ in the first half (since 2013)
11. Most-frequent top performers, 1900–2000

> The queries are written against the documented NCAA schema. If a column name
> differs in the live dataset, BigQuery's schema panel/autocomplete will show the
> exact name — adjust and re-run. Outputs can be checked against the expected
> answers in each file.

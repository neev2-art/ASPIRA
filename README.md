# Aspira
*Understand yourself. Explore careers. Build your path.*

A career guidance website for school students (Class 3-12), college students and working professionals, built in Python (Streamlit).

## What it includes
- Sign up with email or Google. Every user gets a unique ID such as `AS-9F3A21BC`.
- Early-access limit (default 100 users) with a waiting list for everyone after that.
- Three themed looks (School, College, Professional), larger text for younger classes, readable on phones in light or dark mode.
- 432 games (24 fields x 18 game types) in 10 levels, plus 12 classic games. New questions every play.
- Career matches with reasons, career-specific test, roadmaps, compare careers, search, study notes, competitive exams by eligibility.
- Friends-only leaderboard and daily battles, XP, streaks, badges.
- Request form for missing careers, an Admin page (requests, statistics, CSV export of users and game history), a privacy page, download/delete my data.

## Files
| File | What it does |
|---|---|
| app.py | All screens, login, registration, privacy page |
| db.py | Database: SQLite by default, Postgres (Supabase) when `DATABASE_URL` is set |
| games.py / gamelab.py | Classic games / the game generator (add a field by adding one entry) |
| careers_data.py | Careers, exams, interest tags |
| ai.py | Career matching and chat |
| dsa.py | Trie search and top-K heap |
| themes.py | Colours, fonts and layout for each user type |
| requirements.txt | Libraries the server installs |
| LICENSE | Ownership notice. Put your real name in it |
| .streamlit/config.toml | Basic settings |
| .streamlit/secrets.toml.example | Template for your private settings (never upload real keys) |
| .gitignore | Keeps secrets and local databases out of GitHub |

## Run on your own computer
    pip install -r requirements.txt
    streamlit run app.py

## Update the live site
Edit or upload files in your GitHub repository and commit. Streamlit redeploys within a minute or two.

## Tested
All pages, game generation, email login, search, request/admin flow, early-access limit and waiting list, privacy page, on SQLite and on a real Postgres server (several users at once). Not testable without your accounts: Google sign-in and the live Supabase service. Question banks are modest; add more in `gamelab.py` and `games.py`. Always check exam details on official websites.

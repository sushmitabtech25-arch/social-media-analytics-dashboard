# Social Media Analytics Dashboard

A multi-page Flask app: users register/log in, add social media accounts
(Instagram, Twitter/X, YouTube, etc.), upload CSV exports of daily metrics,
and view charted analytics per account.

## 1. Setup

```bash
cd social_dashboard
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Run

```bash
python app.py
```

Visit **http://127.0.0.1:5000**. The SQLite database (`dashboard.db`) and
tables are created automatically on first run.

## 3. Try it out

1. Register an account, then log in.
2. Add a social account (e.g. Platform: Instagram, Name: @yourbrand).
3. Click **Upload CSV** and use `sample_data/sample_instagram_metrics.csv`
   to see the charts populate immediately.
4. Click **View** to see the account's dashboard: follower growth,
   engagement breakdown, and engagement rate over time.

## 4. CSV format

```
date,followers,likes,comments,shares,impressions,posts_count
2026-06-01,10200,850,120,40,15000,1
```

- `date` is required; every other column is optional and defaults to 0.
- Re-uploading a CSV with a date that already exists **updates** that row
  instead of duplicating it — so you can drop in daily exports repeatedly.

## 5. Project structure

```
social_dashboard/
├── app.py              # App factory + entry point
├── config.py           # Config (secret key, DB URI, upload settings)
├── extensions.py        # Shared db / login_manager instances
├── models.py            # User, SocialAccount, Metric (SQLAlchemy)
├── forms.py              # WTForms: register, login, add account, upload
├── auth.py                # Blueprint: register / login / logout
├── dashboard.py            # Blueprint: account list, detail, JSON APIs
├── upload.py                # Blueprint: CSV upload + parsing logic
├── templates/                # Jinja2 templates
├── static/css/style.css        # Styling
├── sample_data/                 # Example CSV to test with
└── uploads/                      # Temp storage during CSV processing
```

## 6. Where to go from here

- **Real API data**: replace the CSV upload flow with scheduled pulls from
  the Instagram Graph API, X API v2, YouTube Data API, etc. — write a
  `sync.py` module per platform that populates the same `Metric` table,
  and everything else (charts, dashboards) keeps working unchanged.
- **Background jobs**: use Celery + Redis or APScheduler if you add live
  API polling, so requests don't block on external calls.
- **Deployment**: switch `SQLALCHEMY_DATABASE_URI` to Postgres, set a real
  `SECRET_KEY` env var, and run behind Gunicorn + Nginx (`gunicorn app:app`).
- **Export/reporting**: add a route that renders `account_detail` stats to
  PDF (e.g. with WeasyPrint) for shareable weekly reports.
- **Team accounts**: add an `Organization` model and a many-to-many between
  users and accounts if multiple teammates need to see the same dashboards.

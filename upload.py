import os
from datetime import datetime

import pandas as pd
from flask import Blueprint, render_template, redirect, url_for, flash, current_app, abort
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from extensions import db
from models import SocialAccount, Metric
from forms import UploadCSVForm

upload_bp = Blueprint("upload", __name__)

# Columns we expect in the uploaded CSV (date is mandatory, rest default to 0 if missing)
REQUIRED_COLUMNS = {"date"}
OPTIONAL_COLUMNS = {"followers", "likes", "comments", "shares", "impressions", "posts_count"}


def _get_owned_account_or_404(account_id):
    account = SocialAccount.query.get_or_404(account_id)
    if account.user_id != current_user.id:
        abort(403)
    return account


@upload_bp.route("/accounts/<int:account_id>/upload", methods=["GET", "POST"])
@login_required
def upload_csv(account_id):
    account = _get_owned_account_or_404(account_id)
    form = UploadCSVForm()

    if form.validate_on_submit():
        file = form.csv_file.data
        filename = secure_filename(file.filename)
        save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        file.save(save_path)

        try:
            rows_added, rows_updated = _process_csv(save_path, account.id)
            flash(
                f"Import complete: {rows_added} new rows added, {rows_updated} rows updated.",
                "success",
            )
        except ValueError as e:
            flash(f"Import failed: {e}", "danger")
        finally:
            # Clean up the uploaded file after processing
            if os.path.exists(save_path):
                os.remove(save_path)

        return redirect(url_for("dashboard.account_detail", account_id=account.id))

    return render_template("upload.html", form=form, account=account)


def _process_csv(filepath, account_id):
    """Parse the CSV and upsert Metric rows for the given account.

    Expected columns (case-insensitive): date, followers, likes, comments,
    shares, impressions, posts_count. Only 'date' is required; missing
    optional columns default to 0.
    """
    df = pd.read_csv(filepath)
    df.columns = [c.strip().lower() for c in df.columns]

    missing_required = REQUIRED_COLUMNS - set(df.columns)
    if missing_required:
        raise ValueError(f"CSV is missing required column(s): {', '.join(missing_required)}")

    for col in OPTIONAL_COLUMNS:
        if col not in df.columns:
            df[col] = 0

    rows_added = 0
    rows_updated = 0

    for _, row in df.iterrows():
        try:
            row_date = pd.to_datetime(row["date"]).date()
        except Exception:
            raise ValueError(f"Could not parse date value: {row['date']!r}")

        existing = Metric.query.filter_by(account_id=account_id, date=row_date).first()
        if existing is None:
            existing = Metric(account_id=account_id, date=row_date)
            db.session.add(existing)
            rows_added += 1
        else:
            rows_updated += 1

        existing.followers = int(row.get("followers", 0) or 0)
        existing.likes = int(row.get("likes", 0) or 0)
        existing.comments = int(row.get("comments", 0) or 0)
        existing.shares = int(row.get("shares", 0) or 0)
        existing.impressions = int(row.get("impressions", 0) or 0)
        existing.posts_count = int(row.get("posts_count", 0) or 0)

    db.session.commit()
    return rows_added, rows_updated

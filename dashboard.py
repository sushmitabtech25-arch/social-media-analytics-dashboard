from flask import Blueprint, render_template, redirect, url_for, flash, jsonify, abort
from flask_login import login_required, current_user

from extensions import db
from models import SocialAccount, Metric
from forms import SocialAccountForm

dashboard_bp = Blueprint("dashboard", __name__)


def _get_owned_account_or_404(account_id):
    account = SocialAccount.query.get_or_404(account_id)
    if account.user_id != current_user.id:
        abort(403)
    return account


@dashboard_bp.route("/")
@login_required
def account_list():
    accounts = SocialAccount.query.filter_by(user_id=current_user.id).all()
    form = SocialAccountForm()

    # Quick summary per account (latest metric row, if any)
    summaries = []
    for acc in accounts:
        latest = (
            Metric.query.filter_by(account_id=acc.id)
            .order_by(Metric.date.desc())
            .first()
        )
        summaries.append({"account": acc, "latest": latest})

    return render_template("account_list.html", summaries=summaries, form=form)


@dashboard_bp.route("/accounts/add", methods=["POST"])
@login_required
def add_account():
    form = SocialAccountForm()
    if form.validate_on_submit():
        account = SocialAccount(
            user_id=current_user.id,
            platform=form.platform.data,
            account_name=form.account_name.data,
        )
        db.session.add(account)
        db.session.commit()
        flash(f"Added {account.platform} account '{account.account_name}'.", "success")
    else:
        flash("Please fill out the account form correctly.", "danger")
    return redirect(url_for("dashboard.account_list"))


@dashboard_bp.route("/accounts/<int:account_id>/delete", methods=["POST"])
@login_required
def delete_account(account_id):
    account = _get_owned_account_or_404(account_id)
    db.session.delete(account)
    db.session.commit()
    flash("Account and its data were deleted.", "info")
    return redirect(url_for("dashboard.account_list"))


@dashboard_bp.route("/accounts/<int:account_id>")
@login_required
def account_detail(account_id):
    account = _get_owned_account_or_404(account_id)
    metrics = Metric.query.filter_by(account_id=account.id).order_by(Metric.date).all()

    if metrics:
        total_likes = sum(m.likes for m in metrics)
        total_comments = sum(m.comments for m in metrics)
        total_shares = sum(m.shares for m in metrics)
        total_impressions = sum(m.impressions for m in metrics)
        total_posts = sum(m.posts_count for m in metrics)
        latest_followers = metrics[-1].followers
        avg_engagement = round(sum(m.engagement_rate for m in metrics) / len(metrics), 2)
    else:
        total_likes = total_comments = total_shares = total_impressions = total_posts = 0
        latest_followers = 0
        avg_engagement = 0.0

    stats = {
        "latest_followers": latest_followers,
        "total_likes": total_likes,
        "total_comments": total_comments,
        "total_shares": total_shares,
        "total_impressions": total_impressions,
        "total_posts": total_posts,
        "avg_engagement": avg_engagement,
        "days_tracked": len(metrics),
    }

    return render_template("account_detail.html", account=account, stats=stats, has_data=bool(metrics))


@dashboard_bp.route("/accounts/<int:account_id>/data.json")
@login_required
def account_data_json(account_id):
    """JSON endpoint consumed by Chart.js on the account_detail page."""
    account = _get_owned_account_or_404(account_id)
    metrics = Metric.query.filter_by(account_id=account.id).order_by(Metric.date).all()

    payload = {
        "labels": [m.date.isoformat() for m in metrics],
        "followers": [m.followers for m in metrics],
        "likes": [m.likes for m in metrics],
        "comments": [m.comments for m in metrics],
        "shares": [m.shares for m in metrics],
        "impressions": [m.impressions for m in metrics],
        "engagement_rate": [m.engagement_rate for m in metrics],
    }
    return jsonify(payload)


@dashboard_bp.route("/overview.json")
@login_required
def overview_json():
    """Platform breakdown (total latest followers per platform) for the pie chart
    on the account list page."""
    accounts = SocialAccount.query.filter_by(user_id=current_user.id).all()
    labels, values = [], []
    for acc in accounts:
        latest = (
            Metric.query.filter_by(account_id=acc.id)
            .order_by(Metric.date.desc())
            .first()
        )
        labels.append(f"{acc.platform}: {acc.account_name}")
        values.append(latest.followers if latest else 0)
    return jsonify({"labels": labels, "values": values})

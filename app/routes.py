from flask import Blueprint, render_template, request, redirect, url_for, flash
from .models import db, Asset, Defect


bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    return redirect(url_for("main.inventory"))


@bp.route("/inventory")
def inventory():
    assets = Asset.query.order_by(Asset.id.asc()).all()
    return render_template("inventory.html", assets=assets)


@bp.route("/in-use")
def in_use():
    assets = Asset.query.filter_by(status="in_use").order_by(Asset.id.asc()).all()
    return render_template("in_use.html", assets=assets)


@bp.route("/assets/<int:asset_id>")
def asset_detail(asset_id: int):
    asset = Asset.query.get_or_404(asset_id)
    defects = (
        Defect.query.filter_by(asset_id=asset.id)
        .order_by(Defect.reported_at.desc())
        .all()
    )
    return render_template("asset_detail.html", asset=asset, defects=defects)


@bp.route("/assets/<int:asset_id>/defects", methods=["POST"])
def create_defect(asset_id: int):
    asset = Asset.query.get_or_404(asset_id)
    if asset.status != "in_use":
        flash("Defects can only be raised for assets currently in use.", "warning")
        return redirect(url_for("main.asset_detail", asset_id=asset.id))

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    severity = request.form.get("severity", "medium").strip().lower()
    reported_by = request.form.get("reported_by", "").strip() or None

    if not title:
        flash("Title is required.", "danger")
        return redirect(url_for("main.asset_detail", asset_id=asset.id))

    if severity not in {"low", "medium", "high", "critical"}:
        flash("Invalid severity.", "danger")
        return redirect(url_for("main.asset_detail", asset_id=asset.id))

    defect = Defect(
        asset_id=asset.id,
        title=title,
        description=description or None,
        severity=severity,
        status="open",
        reported_by=reported_by,
    )
    db.session.add(defect)
    db.session.commit()

    flash("Defect reported successfully.", "success")
    return redirect(url_for("main.asset_detail", asset_id=asset.id))

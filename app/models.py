from __future__ import annotations
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


db = SQLAlchemy()


class Asset(db.Model):
    __tablename__ = "assets"

    id = db.Column(db.Integer, primary_key=True)
    asset_tag = db.Column(db.String(64), unique=True, nullable=False)
    asset_type = db.Column(db.String(64), nullable=False)  # e.g. Locomotive, Coach, Wagon
    status = db.Column(
        db.String(32), nullable=False, default="available"
    )  # available | in_use | maintenance | retired
    location = db.Column(db.String(128), nullable=True)

    defects = db.relationship("Defect", backref="asset", lazy=True, cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Asset {self.asset_tag} ({self.asset_type}) status={self.status}>"


class Defect(db.Model):
    __tablename__ = "defects"

    id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.Integer, db.ForeignKey("assets.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    severity = db.Column(db.String(16), nullable=False, default="medium")  # low|medium|high|critical
    status = db.Column(db.String(16), nullable=False, default="open")  # open|closed
    reported_by = db.Column(db.String(64), nullable=True)
    reported_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self) -> str:
        return f"<Defect {self.id} asset={self.asset_id} severity={self.severity} status={self.status}>"


def seed_initial_data() -> None:
    """Seed initial sample data on first run if the database is empty."""
    if Asset.query.first() is not None:
        return

    sample_assets = [
        Asset(asset_tag="LOCO-1001", asset_type="Locomotive", status="available", location="Yard A"),
        Asset(asset_tag="LOCO-1002", asset_type="Locomotive", status="in_use", location="Line 3"),
        Asset(asset_tag="COACH-2001", asset_type="Coach", status="in_use", location="Line 1"),
        Asset(asset_tag="COACH-2002", asset_type="Coach", status="maintenance", location="Workshop"),
        Asset(asset_tag="WAGON-3001", asset_type="Wagon", status="available", location="Depot"),
        Asset(asset_tag="WAGON-3002", asset_type="Wagon", status="in_use", location="Line 2"),
    ]

    db.session.add_all(sample_assets)
    db.session.commit()

    # Add a couple of sample defects for an in-use asset
    in_use_asset = Asset.query.filter_by(status="in_use").first()
    if in_use_asset:
        db.session.add_all(
            [
                Defect(
                    asset_id=in_use_asset.id,
                    title="Brake noise",
                    description="Squealing noise under moderate braking.",
                    severity="medium",
                    status="open",
                    reported_by="inspector.alvarez",
                ),
                Defect(
                    asset_id=in_use_asset.id,
                    title="Door sensor intermittent",
                    description="Passenger door sensor intermittently fails to detect closure.",
                    severity="high",
                    status="open",
                    reported_by="op.chen",
                ),
            ]
        )
        db.session.commit()

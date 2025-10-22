from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # track, rolling_stock, signaling
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(String, nullable=True)  # optional human-readable location

    defects = relationship("Defect", back_populates="asset")


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # track_maintainer, rolling_stock_tech, signal_engineer
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    availability = Column(Boolean, default=True)

    assignments = relationship("Defect", back_populates="assigned_staff")


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # spare_part, tool, consumable
    quantity = Column(Integer, nullable=False, default=0)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location = Column(String, nullable=True)


class Defect(Base):
    __tablename__ = "defects"

    id = Column(Integer, primary_key=True, index=True)
    asset_id = Column(Integer, ForeignKey("assets.id"), nullable=False)
    description = Column(String, nullable=False)
    severity = Column(String, nullable=False)  # low, medium, high, critical
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    status = Column(String, default="open")  # open, assigned, in_progress, resolved, closed

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    assigned_staff_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    assigned_inventory_id = Column(Integer, ForeignKey("inventory.id"), nullable=True)

    asset = relationship("Asset", back_populates="defects")
    assigned_staff = relationship("Staff", back_populates="assignments")
    assigned_inventory = relationship("Inventory")

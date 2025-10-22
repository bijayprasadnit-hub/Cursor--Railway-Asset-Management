from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, ConfigDict


AssetType = Literal["track", "rolling_stock", "signaling"]
SeverityType = Literal["low", "medium", "high", "critical"]
StaffRole = Literal["track_maintainer", "rolling_stock_tech", "signal_engineer"]
InventoryCategory = Literal["spare_part", "tool", "consumable"]


class AssetBase(BaseModel):
    name: str
    type: AssetType
    latitude: float
    longitude: float
    location: str | None = None


class AssetCreate(AssetBase):
    pass


class AssetRead(AssetBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class StaffBase(BaseModel):
    name: str
    role: StaffRole
    latitude: float
    longitude: float
    availability: bool = True


class StaffCreate(StaffBase):
    pass


class StaffRead(StaffBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class InventoryBase(BaseModel):
    name: str
    category: InventoryCategory
    quantity: int = Field(ge=0)
    latitude: float
    longitude: float
    location: str | None = None


class InventoryCreate(InventoryBase):
    pass


class InventoryRead(InventoryBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class DefectBase(BaseModel):
    asset_id: int
    description: str
    severity: SeverityType
    latitude: float
    longitude: float


class DefectCreate(DefectBase):
    pass


class DefectRead(BaseModel):
    id: int
    asset_id: int
    description: str
    severity: SeverityType
    latitude: float
    longitude: float
    status: str
    created_at: datetime
    updated_at: datetime
    assigned_staff_id: int | None
    assigned_inventory_id: int | None

    model_config = ConfigDict(from_attributes=True)

from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.models import Asset, Staff, Inventory, Defect
from app.utils.geo import haversine_km


ROLE_MAP = {
    "track": "track_maintainer",
    "rolling_stock": "rolling_stock_tech",
    "signaling": "signal_engineer",
}


def find_nearest_available_staff(
    session: Session,
    required_role: Optional[str],
    origin_latitude: float,
    origin_longitude: float,
) -> Optional[Staff]:
    if not required_role:
        return None
    candidates = (
        session.query(Staff)
        .filter(Staff.role == required_role, Staff.availability == True)
        .all()
    )
    if not candidates:
        return None
    candidates.sort(
        key=lambda s: haversine_km(
            origin_latitude,
            origin_longitude,
            s.latitude,
            s.longitude,
        )
    )
    return candidates[0]


def find_nearest_inventory(
    session: Session,
    origin_latitude: float,
    origin_longitude: float,
) -> Optional[Inventory]:
    # Simplified: any inventory with quantity > 0
    candidates = session.query(Inventory).filter(Inventory.quantity > 0).all()
    if not candidates:
        return None
    candidates.sort(
        key=lambda i: haversine_km(
            origin_latitude,
            origin_longitude,
            i.latitude,
            i.longitude,
        )
    )
    return candidates[0]


def auto_assign(session: Session, defect: Defect) -> Defect:
    asset = session.get(Asset, defect.asset_id)
    required_role = ROLE_MAP.get(asset.type) if asset else None

    staff = find_nearest_available_staff(
        session,
        required_role,
        defect.latitude,
        defect.longitude,
    )
    inventory = find_nearest_inventory(
        session,
        defect.latitude,
        defect.longitude,
    )

    if staff:
        defect.assigned_staff_id = staff.id
        # Optionally we could mark staff as unavailable
        staff.availability = False

    if inventory:
        defect.assigned_inventory_id = inventory.id
        # Reserve one unit
        if inventory.quantity > 0:
            inventory.quantity -= 1

    if staff or inventory:
        defect.status = "assigned"

    session.add(defect)
    session.commit()
    session.refresh(defect)
    return defect

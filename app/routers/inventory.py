from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Inventory
from app.schemas import InventoryCreate, InventoryRead

router = APIRouter()


@router.post("/", response_model=InventoryRead)
def create_inventory(payload: InventoryCreate, db: Session = Depends(get_db)):
    item = Inventory(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/", response_model=List[InventoryRead])
def list_inventory(db: Session = Depends(get_db)):
    return db.query(Inventory).all()


@router.get("/{inventory_id}", response_model=InventoryRead)
def get_inventory(inventory_id: int, db: Session = Depends(get_db)):
    item = db.get(Inventory, inventory_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory not found")
    return item


@router.put("/{inventory_id}", response_model=InventoryRead)
def update_inventory(inventory_id: int, payload: InventoryCreate, db: Session = Depends(get_db)):
    item = db.get(Inventory, inventory_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory not found")
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{inventory_id}")
def delete_inventory(inventory_id: int, db: Session = Depends(get_db)):
    item = db.get(Inventory, inventory_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inventory not found")
    db.delete(item)
    db.commit()
    return {"ok": True}

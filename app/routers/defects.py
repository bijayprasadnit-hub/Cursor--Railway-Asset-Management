from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Defect
from app.schemas import DefectCreate, DefectRead
from app.services.assignment import auto_assign

router = APIRouter()


@router.post("/", response_model=DefectRead)
def create_defect(payload: DefectCreate, db: Session = Depends(get_db)):
    defect = Defect(**payload.model_dump(), status="open")
    db.add(defect)
    db.commit()
    db.refresh(defect)

    # auto-assign based on defect location and asset type
    defect = auto_assign(db, defect)
    return defect


@router.get("/", response_model=List[DefectRead])
def list_defects(db: Session = Depends(get_db)):
    return db.query(Defect).all()


@router.get("/{defect_id}", response_model=DefectRead)
def get_defect(defect_id: int, db: Session = Depends(get_db)):
    defect = db.get(Defect, defect_id)
    if not defect:
        raise HTTPException(status_code=404, detail="Defect not found")
    return defect


@router.put("/{defect_id}", response_model=DefectRead)
def update_defect(
    defect_id: int,
    description: Optional[str] = Query(None, min_length=1, max_length=2000),
    severity: Optional[str] = Query(None, pattern="^(low|medium|high|critical)$"),
    status: Optional[str] = Query(None, pattern="^(open|assigned|in_progress|resolved|closed)$"),
    db: Session = Depends(get_db),
):
    defect = db.get(Defect, defect_id)
    if not defect:
        raise HTTPException(status_code=404, detail="Defect not found")

    if description is not None:
        defect.description = description
    if severity is not None:
        defect.severity = severity
    if status is not None:
        defect.status = status

    db.add(defect)
    db.commit()
    db.refresh(defect)
    return defect


@router.post("/{defect_id}/reassign", response_model=DefectRead)
def reassign_defect(defect_id: int, db: Session = Depends(get_db)):
    defect = db.get(Defect, defect_id)
    if not defect:
        raise HTTPException(status_code=404, detail="Defect not found")
    defect = auto_assign(db, defect)
    return defect

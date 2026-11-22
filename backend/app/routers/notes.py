from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current _user_id
from app.schemas.note import NoteCreate, NoteRead
from app.services import note_service

router = APIRouter(prefix="/notes", tags=["notes"])

@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(
	data: NoteCreate,
	db: Session = Depends(get_db),
	user_id: int Depends (get_current_user_id),
):
	return note_service.create_note(db,data,user_id)

@router.get("/{note_id}", response_model=NoteRead)
def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    note = note_service.get_note(db, note_id, user_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

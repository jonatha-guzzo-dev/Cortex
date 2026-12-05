from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user_id
from app.services import note_service
from app.schemas.note import NoteCreate, NoteList, NoteRead, NoteUpdate

router = APIRouter(prefix="/notes", tags=["notes"])

@router.post("", response_model=NoteRead, status_code=status.HTTP_201_CREATED)
def create_note(
	data: NoteCreate,
	db: Session = Depends(get_db),
	user_id: int = Depends(get_current_user_id),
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


@router.get("", response_model=NoteList)
def list_notes(
     limit: int = Query(10,ge=1,le=100),
     offset: int =Query(0,ge=0),
     q:str | None = Query(None, description="Search in title"),
     db: Session = Depends(get_db),
     user_id: int = Depends(get_current_user_id),
):
     items, total=note_service.list_notes(db, user_id, limit, offset, q)
     return NoteList(items=items, total=total, limit=limit, offset=offset)


@router.patch("/{note_id}", response_model=NoteRead)
def update_note(
    note_id: int,
    data: NoteUpdate,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    note = note_service.get_note(db, note_id, user_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note_service.update_note(db, note, data)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    note = note_service.get_note(db, note_id, user_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    note_service.delete_note(db, note)



def get_note_or_404(db: Session, note_id: int, user_id: int):
        note = note_service.get_note(db, note_id, user_id)
        if note is None:
            raise HTTPException(status_code=404, detail="Note not found")
            return note





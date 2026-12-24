from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.services import tag_service
from app.models.tag import Tag
from app.models.note import Note
from app.schemas.note import NoteCreate, NoteUpdate



def get_noe(db: Session, note_id: int, user_id:int)-> Note | None:
    return db.scalar(
        select(Note).where(Note.id==note_id, Note.user_id==user_id)
    )

def list_notes(
    db: Session, user_id:int, limit: int, offset:int, q:str| None= None, tag: str| None= None
)->tuple[list[Note], int]:
    stmt=select(Note).where(Note.user_id==user_id)
    if q:
        stmt=stmt.where(Note.title.ilike(f"%{q}%"))
    total=db.scalar(select(func.count()).select_from(stmt.subquery()))
    items=db.scalar(
        stmt.order_by(Note.created_at.desc()).limit(limit).offset(offset)
    ).all()
    return list (items), total or 0


def delete_note(db: Session, note: Note)->None:
    db.delete(note)
    db.commit

def create_note(db: Session, data: NoteCreate, user_id: int) -> Note:
    note = Note(**data.model_dump(ex
                                  clude={"tags"}), user_id=user_id)
    note.tags = tag_service.get_or_create_many(db, user_id, data.tags)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def update_note(db: Session, note: Note, data: NoteUpdate) -> Note:
    changes = data.model_dump(exclude_unset=True)
    tag_names = changes.pop("tags", None)
    for field, value in changes.items():
        setattr(note, field, value)
    if tag_names is not None:
        note.tags = tag_service.get_or_create_many(db, note.user_id, tag_names)
    db.commit()
    db.refresh(note)
    return note
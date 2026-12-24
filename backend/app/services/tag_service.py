from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tag import Tag


def list_tags(db: Session, user_id: int) -> list[Tag]:
    return list(db.scalars(select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)))


def get_by_name(db: Session, user_id: int, name: str) -> Tag | None:
    return db.scalar(select(Tag).where(Tag.user_id == user_id, Tag.name == name))


def get_tag(db: Session, tag_id: int, user_id: int) -> Tag | None:
    return db.scalar(select(Tag).where(Tag.id == tag_id, Tag.user_id == user_id))


def create_tag(db: Session, user_id: int, name: str) -> Tag:
    tag = Tag(name=name, user_id=user_id)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def delete_tag(db: Session, tag: Tag) -> None:
    db.delete(tag)
    db.commit()


def get_or_create_many(db: Session, user_id: int, names: list[str]) -> list[Tag]:
    tags = []
    for name in dict.fromkeys(n.strip().lower() for n in names if n.strip()):
        tag = get_by_name(db, user_id, name)
        if tag is None:
            tag = Tag(name=name, user_id=user_id)
            db.add(tag)
        tags.append(tag)
    return tags
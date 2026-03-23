from sqlalchemy.orm import Session
import models, schemas, auth

def create_user(db: Session, user: schemas.UserCreate):
    hashed = auth.hash_password(user.password)
    db_user = models.User(email=user.email, password=hashed)

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def login_user(db: Session, email: str, password: str):
    user = db.query(models.User).filter(models.User.email == email).first()

    if not user or not auth.verify_password(password, user.password):
        return None

    return user


def create_note(db: Session, note: schemas.NoteCreate, user_id: int):
    new_note = models.Note(title=note.title, content=note.content, user_id=user_id)

    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


def get_notes(db: Session, user_id: int):
    return db.query(models.Note).filter(models.Note.user_id == user_id).all()
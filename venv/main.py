from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, Base, SessionLocal
import models, schemas, crud, auth
from fastapi.security import OAuth2PasswordBearer
from jose import jwt

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        user_id = payload.get("user_id")
        return db.query(models.User).get(user_id)
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/signup")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    return crud.create_user(db, user)

@app.post("/login")
def login(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.login_user(db, user.email, user.password)

    if not db_user:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    token = auth.create_token({"user_id": db_user.id})
    return {"access_token": token}

@app.post("/notes")
def create_note(note: schemas.NoteCreate,
                db: Session = Depends(get_db),
                current_user=Depends(get_current_user)):
    return crud.create_note(db, note, current_user.id)

@app.get("/notes")
def get_notes(db: Session = Depends(get_db),
              current_user=Depends(get_current_user)):
    return crud.get_notes(db, current_user.id)
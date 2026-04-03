from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from pydantic import BaseModel
from typing import List


SQLALCHEMY_DATABASE_URL = "sqlite:///./items.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ItemModel(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)

Base.metadata.create_all(bind=engine)



USERS_DB = {
    "admin_alim": {"username": "admin_alim", "password": "password123", "role": "admin"},
    "user_biasa": {"username": "user_biasa", "password": "password123", "role": "user"}
}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class ItemResponse(BaseModel):
    id: int
    name: str
    description: str | None = None
    class Config:
        from_attributes = True


def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def get_current_user(token: str = Depends(oauth2_scheme)):
    user = USERS_DB.get(token) 
    if not user:
        raise HTTPException(status_code=401, detail="Token tidak valid")
    return user

def check_admin_role(user: dict = Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Access Denied: Anda bukan Admin")
    return user


app = FastAPI(title="Tugas Microservice Auth & RBAC")


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = USERS_DB.get(form_data.username)
    if not user or form_data.password != user["password"]:
        raise HTTPException(status_code=400, detail="Username atau password salah")
    
    return {"access_token": user["username"], "token_type": "bearer"}


@app.get("/items/", response_model=List[ItemResponse])
def read_items(db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    return db.query(ItemModel).all()


@app.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db), admin: dict = Depends(check_admin_role)):
    item = db.query(ItemModel).filter(ItemModel.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item tidak ada")
    db.delete(item)
    db.commit()
    return {"message": f"Item {item_id} berhasil dihapus oleh Admin"}
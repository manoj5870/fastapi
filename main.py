from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from auth import hash_password, verify_password
from jwt_token import create_access_token
from database import engine, Base
from databasemodel import get_db
import model
import schemas
from typing import Optional, List
from jwt_token import verify_token
from fastapi.security import OAuth2PasswordBearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")



app = FastAPI()

# Create tables
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)


@app.get("/users")
def root():
    return {"message": "API is running"}
 


@app.get("/users", response_model=List[schemas.UserResponse])
def get_users(
    name: Optional[str] = None,
    email: Optional[str] = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    query = db.query(model.User)

    # filtering
    if name:
        query = query.filter(model.User.name.contains(name))
    if email:
        query = query.filter(model.User.email.contains(email))

    # pagination
    users = query.offset(skip).limit(limit).all()
    return users


# CREATE USER
#@app.post("/users", response_model=schemas.UserResponse)
#def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
  #  db_user = model.User(name=user.name, email=user.email)
   #db.commit()
    #db.refresh(db_user)
    #return db_user

# register 
@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(model.User).filter(model.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = model.User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(model.User).filter(model.User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": db_user.email})
    return {"access_token": token, "token_type": "bearer"}


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    email = payload.get("sub")
    if email is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(model.User).filter(model.User.email == email).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
    # USER BY ID

@app.get("/users/{id}", response_model=schemas.UserResponse)
def get_user_by_id(id: int, db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

@app.put("/users/{id}", response_model=schemas.UserResponse)
def update_user(
    id: int,
    user: schemas.UserUpdate,
    db: Session = Depends(get_db)
):
    db_user = db.query(model.User).filter(model.User.id == id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.name is not None:
        db_user.name = user.name

    if user.email is not None:
        db_user.email = user.email

    db.commit()
    db.refresh(db_user)
    return db_user


# ALL USERS 
@app.get("/users", response_model=List[schemas.UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(model.User).all()
    return users


# DELETE 
#@app.delete("/users/{id}")
#def delete_user(id: int, db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    return {"message": "User deleted successfully"}
# main.py


@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):

    user = db.query(model.User).filter(model.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()


    return {"message": "User deleted successfully"}

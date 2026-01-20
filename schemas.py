from pydantic import BaseModel
from typing import  Optional

class UserCreate(BaseModel):
    name: str
    email: str
    password: str

class UserResponse(UserCreate):
    id: int

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
 

 
class UserLogin(BaseModel):
    email: str
    password: str

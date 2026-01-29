from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "Not found"}},
)

class User(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = None

# Mock database
fake_users_db = [
    {"id": 1, "username": "johndoe", "email": "john@example.com", "full_name": "John Doe"},
    {"id": 2, "username": "janedoe", "email": "jane@example.com", "full_name": "Jane Doe"},
]

@router.get("/", response_model=List[User])
async def read_users():
    return fake_users_db

@router.get("/{user_id}", response_model=User)
async def read_user(user_id: int):
    user = next((u for u in fake_users_db if u["id"] == user_id), None)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/", response_model=User)
async def create_user(user: User):
    if any(u["id"] == user.id for u in fake_users_db):
        raise HTTPException(status_code=400, detail="User ID already exists")
    fake_users_db.append(user.model_dump())
    return user

@router.put("/{user_id}", response_model=User)
async def update_user(user_id: int, user: User):
    index = next((i for i, u in enumerate(fake_users_db) if u["id"] == user_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="User not found")
    fake_users_db[index] = user.model_dump()
    return user

@router.delete("/{user_id}")
async def delete_user(user_id: int):
    global fake_users_db
    fake_users_db = [u for u in fake_users_db if u["id"] != user_id]
    return {"message": "User deleted successfully"}

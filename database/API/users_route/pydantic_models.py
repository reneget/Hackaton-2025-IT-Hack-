import datetime
from typing import Optional

from pydantic import BaseModel, Field


class User(BaseModel):
    user_id: int
    full_name: str
    position: str
    secret_key: str
    is_active: bool
    create_time: datetime.datetime
    kill_time: Optional[datetime.datetime] = None


class User_update(BaseModel):
    full_name: Optional[str] = None
    position: Optional[str] = None
    secret_key: Optional[str] = None
    is_active: Optional[bool] = None
    kill_time: Optional[datetime.datetime] = None


class User_create(BaseModel):
    full_name: str
    position: str
    secret_key: str
    create_time: datetime.datetime = Field(default_factory=datetime.datetime.utcnow)
    kill_time: Optional[datetime.datetime] = None

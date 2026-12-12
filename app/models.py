import db
from sqlalchemy import Integer, Column, JSON, String, ForeignKey
from pydantic import BaseModel, Field


class Detection(db.Base):
    __tablename__= "detection"
    id = Column(Integer, primary_key=True)
    total_objects = Column(Integer)
    object_count = Column(JSON)
    detections = Column(JSON)
    user_id = Column(Integer, ForeignKey("user.id"))


class User(db.Base):
    __tablename__= "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    password = Column(String)


class UserCreate(BaseModel):
    name: str = Field(min_length=3)
    email: str
    password: str = Field(min_length=4)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    password: str


class DetectionItems(BaseModel):
    object_name: str
    confidence: float


class DetectionResponse(BaseModel):
    total_objects: int
    object_count: dict[str, int]
    detections: list[DetectionItems]


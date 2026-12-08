import db
from sqlalchemy import Integer, Column, JSON, String, ForeignKey
from pydantic import BaseModel, Field
from typing import Optional

class Detection(db.Base):
    __tablename__= "detection"
    id = Column(Integer, primary_key=True)
    total_objects = Column(Integer)
    object_count = Column(JSON)
    detections = Column(JSON)
    user_id = ForeignKey("user.id")


class User(db.Base):
    __tablename__= "user"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    password = Column(String)

# note: donot forget to make the validation of the parameters
class UserModel(BaseModel):
    name : str = Field(min_length=3)
    email : str
    password : str = Field(min_length=4)


class DetectionItems(BaseModel):
    object_name: str
    confidence: float


class DetectionResponse(BaseModel):
    total_objects: int
    object_count: dict[str, int]
    detections: list[DetectionItems]


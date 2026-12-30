import cv2 as cv
import numpy as np
from ultralytics import YOLO
from sqlalchemy.orm import Session
import models
from sqlalchemy.exc import SQLAlchemyError

model = YOLO("yolo11n.pt")


#takes name, email and pass for creating a new user and returns the data as an object
def create_user(user:models.UserCreate, db_session:Session):
    try:
        if db_session.query(models.User).filter(models.User.email == user.email).first():
            raise ValueError("The email is used with another user")
        data = models.User(**user.model_dump())
        db_session.add(data)
        db_session.commit()
        db_session.refresh(data)
        return data
    except SQLAlchemyError:
        db_session.rollback()
        raise
    except Exception:
        raise


#takes image as bytes and checks if it is valid and returns it as ndarray
def check_img(img_bytes:bytes) -> np.ndarray:
    img = cv.imdecode(np.frombuffer(img_bytes, np.uint8), cv.IMREAD_COLOR)
    if img is None:
        raise ValueError("Invalid img")
    return img

#takes email and pass and cheks if they are right for the user and returns the id
def check_user(email, password, db_session:Session):
    user = db_session.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise ValueError("User is not exist")
    elif user.password != password:
        raise ValueError("Password incorrect")
    return user.id


#takes the image as ndarray and detect the objects then returns the detections in a list of dicts
def detect_object(img:np.ndarray) -> list[dict]:
    results = model(img)
    if not results or results[0].boxes is None:
        return []
    
    detections = []

    for box in results[0].boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])

        obj = {"object_name":model.names[cls_id],
                     "confidence":round(conf, 3)}

        detections.append(obj)

    return detections


#counting the repetition of the objects and return it as a dict
def count_object(detections:list[dict]) -> dict:
    objs = {}
    for detect in detections:
        objs[detect["object_name"]] = objs.get(detect["object_name"], 0) + 1
    return objs


#adding detections, object counting and user_id in a data dict and return it
def prepare_data(detections:list[dict], object_count:dict, user_id:int) -> dict:
    data = {"total_objects":len(detections),
               "object_count":object_count,
               "detections":detections,
               "user_id":user_id}
    return data


#saving the detection data in the detections table
def save_data(db_session:Session, data_summ:dict):
    try:
        data = models.Detection(**data_summ)
        db_session.add(data)
        db_session.commit()
        db_session.refresh(data)
        return data.id
    except SQLAlchemyError:
        db_session.rollback()
        raise 

#take detection_id and retrun the detection
def get_detection(user_id:int, detection_id:int, db_session:Session):
    data = db_session.query(models.Detection).filter(models.Detection.id == detection_id).first()
    if not data:
        raise ValueError("detection not found")
    elif data.user_id != user_id:
        raise ValueError("detection does not belong to this user")
    return data

#return all detections for a user
def get_detections(user_id:int ,db_session:Session):
    detections = db_session.query(models.Detection).filter(models.Detection.user_id == user_id).all()
    return detections

#الخطوة الجاية انك تفصل الاخطاء و عمليات التحقق
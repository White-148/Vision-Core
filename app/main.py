from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, Form
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
import db
import service
import models

db.Base.metadata.create_all(db.engine)

app = FastAPI()

@app.get("/")
def root():
    return {"Message":"It is working"}


@app.post("/user", response_model=models.UserResponse)
def create_user(user:models.UserCreate, db_session:Session = Depends(db.get_db)):
    try:
        return service.create_user(user, db_session)
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="Database error")
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
    

@app.post("/detect")
async def create_detection(email:str=Form(...), password:str=Form(...), file:UploadFile = File(...), db:Session = Depends(db.get_db)):
    img_bytes = await file.read()

    try:
        user_id = service.check_user(email, password, db)
        img = service.check_img(img_bytes)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))

    detections = service.detect_object(img)
    objects_counted = service.count_object(detections)
    data_summary = service.prepare_data(detections, objects_counted, user_id)

    try:
        data_id = service.save_data(db, data_summary)
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to save detection")
    
    return {"detection_id":data_id}


#donot forget to put From(...)
@app.get("/detect/{detection_id}",
         response_model = models.DetectionResponse)
def get_detection(detection_id:int, email:str, password:str, db:Session = Depends(db.get_db)):
    try:
        user_id = service.check_user(email, password, db)
        data = service.get_detection(user_id ,detection_id, db)
        return data
    except ValueError as err:
        if str(err) == "detection not found" or str(err) == "User is not exist":
            raise HTTPException(status_code=404, detail=str(err))
        else:
            raise HTTPException(status_code=400, detail=str(err))


@app.get("/detections")
def get_detections_usr_id(email:str, password:str, db:Session = Depends(db.get_db)):
    id = service.check_user(email, password, db)
    detections = service.get_detections(id, db)
    return detections
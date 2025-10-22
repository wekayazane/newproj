from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import models, schemas, crud, auth
from app.database import engine, Base, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Inventory API")


@app.post('/signup', response_model=schemas.UserOut)
def signup(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user_in.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    try:
        return crud.create_user(db, user_in)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post('/token')
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = auth.create_access_token(data={"sub": user.username})
    refresh_token = auth.create_refresh_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}



@app.post('/token/refresh')
def refresh_token(refresh_token: dict, db: Session = Depends(get_db)):
    token = refresh_token.get('refresh_token') if isinstance(refresh_token, dict) else None
    if not token:
        raise HTTPException(status_code=400, detail="Missing refresh_token")
    username = auth.verify_refresh_token(token)
    if not username:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    access_token = auth.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post('/items', response_model=schemas.ItemOut)
def create_item(item_in: schemas.ItemCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_item(db, item_in, owner_id=current_user.id)


@app.get('/items', response_model=list[schemas.ItemOut])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.list_items(db, skip=skip, limit=limit)


@app.get('/items/{item_id}', response_model=schemas.ItemOut)
def read_item(item_id: int, db: Session = Depends(get_db)):
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.put('/items/{item_id}', response_model=schemas.ItemOut)
def update_item(item_id: int, item_in: schemas.ItemCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.update_item(db, item_id, item_in.dict(), owner_id=current_user.id)


@app.delete('/items/{item_id}')
def delete_item(item_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    crud.delete_item(db, item_id)
    return {"ok": True}


@app.post('/orders', response_model=schemas.OrderOut)
def create_order(order_in: schemas.OrderCreate, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(get_db)):
    return crud.create_order(db, user_id=current_user.id, order_in=order_in)



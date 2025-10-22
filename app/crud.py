from sqlalchemy.orm import Session
from . import models, schemas, auth
from fastapi import HTTPException, status


def create_user(db: Session, user: schemas.UserCreate):
    hashed = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user:
        return None
    if not auth.verify_password(password, user.hashed_password):
        return None
    return user


def create_item(db: Session, item: schemas.ItemCreate, owner_id: int):
    db_item = models.Item(**item.dict(), owner_id=owner_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def get_item(db: Session, item_id: int):
    return db.query(models.Item).filter(models.Item.id == item_id).first()


def list_items(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Item).offset(skip).limit(limit).all()


def update_item(db: Session, item_id: int, item_data: dict, owner_id: int):
    item = get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    for k, v in item_data.items():
        setattr(item, k, v)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete_item(db: Session, item_id: int):
    item = get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return True


def create_order(db: Session, user_id: int, order_in: schemas.OrderCreate):
    item = get_item(db, order_in.item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item.quantity < order_in.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    total = item.price * order_in.quantity
    db_order = models.Order(user_id=user_id, item_id=item.id, quantity=order_in.quantity, total_price=total)
    item.quantity -= order_in.quantity
    db.add(db_order)
    db.add(item)
    db.commit()
    db.refresh(db_order)
    return db_order

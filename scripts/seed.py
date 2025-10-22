from app.database import SessionLocal, engine, Base
from app import models, crud, auth, schemas


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # create admin user
        if not db.query(models.User).filter(models.User.username == 'admin').first():
            admin = schemas.UserCreate(username='admin', password='Admin123!')
            crud.create_user(db, admin)
        # create sample items
        if not db.query(models.Item).first():
            user = db.query(models.User).filter(models.User.username == 'admin').first()
            crud.create_item(db, schemas.ItemCreate(name='Sample', description='Seed item', price=1.0, quantity=100), owner_id=user.id)
    finally:
        db.close()


if __name__ == '__main__':
    seed()
    print('Seeded DB')

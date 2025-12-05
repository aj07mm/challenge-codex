from app.db.session import engine
from app.db.models import Base
from app.db.seeds.seed_data import seed
from sqlalchemy.orm import Session


def init_db():
    Base.metadata.create_all(bind=engine)
    with Session(engine) as session:
        seed(session)

if __name__ == '__main__':
    init_db()
    print('Database initialized and seeded.')

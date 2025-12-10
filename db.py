from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base

sqlite_path = r"C:\Users\User\AppData\Roaming\DBeaverData\workspace6\.metadata\sample-database-sqlite-1\up"
DATABASE_URL = f"sqlite:///{sqlite_path}"

engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("создано в 'up'")

if __name__ == "__main__":
    create_tables()
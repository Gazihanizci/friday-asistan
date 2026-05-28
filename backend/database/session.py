from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from backend.core.config import settings
from backend.core.logger import logger

# SQLite specifics: check_same_thread=False allows asynchronous web frameworks to access it
connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

try:
    logger.info(f"Veritabanı bağlantısı kuruluyor: {settings.database_url}")
    engine = create_engine(settings.database_url, connect_args=connect_args)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
except Exception as e:
    logger.critical(f"Veritabanı motoru oluşturulurken hata: {e}")
    raise e

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

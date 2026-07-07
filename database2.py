from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Thay đổi thông tin kết nối phù hợp với môi trường MySQL của bạn
DATABASE_URL = "mysql+pymysql://root:123456@localhost:3306/smarthome_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency cung cấp database session cho các API Endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
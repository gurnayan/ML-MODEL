import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from backend.database.models import Base

# Database URL from environment or fallback
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/socialshield")

# Test postgres connection; if not available, fallback seamlessly to sqlite
engine = None
try:
    if DATABASE_URL.startswith("postgresql"):
        # Test connection with short timeout
        test_engine = create_engine(DATABASE_URL, connect_args={"connect_timeout": 2})
        with test_engine.connect() as conn:
            pass
        engine = test_engine
        print(f"[+] Connected to PostgreSQL at {DATABASE_URL.split('@')[-1]}")
    else:
        engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
except Exception as e:
    print(f"[*] PostgreSQL not active ({e}), falling back to SQLite database.")
    SQLITE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "socialshield.db"))
    DATABASE_URL = f"sqlite:///{SQLITE_PATH}"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    print(f"[+] Initialized SQLite at {SQLITE_PATH}")

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    analysis_columns = {
        column["name"] for column in inspect(engine).get_columns("analyses")
    }
    if "user_id" not in analysis_columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE analyses ADD COLUMN user_id INTEGER REFERENCES users(id)")
            )
    print("[+] Database tables initialized.")

# Auto-initialize tables
init_db()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

import os
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import datetime

# Database setup
DB_DIR = "data"
if not os.path.exists(DB_DIR):
    os.makedirs(DB_DIR)

DB_PATH = os.path.join(DB_DIR, "bad_gang.db")
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    skill_category = Column(String) # Professional / Amateur
    skill_level = Column(Integer) # 1-5
    avatar = Column(String, nullable=True)
    guarantor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_owner = Column(Boolean, default=False)

class Gang(Base):
    __tablename__ = "gangs"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    field_price = Column(Float)
    shuttle_price = Column(Float)
    location = Column(String)
    schedule = Column(String)

class GangMember(Base):
    __tablename__ = "gang_members"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    gang_id = Column(Integer, ForeignKey("gangs.id"))
    role = Column(String, default="Member") # Admin / Member

class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    gang_id = Column(Integer, ForeignKey("gangs.id"))
    date = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, default="Open") # Open / Closed
    pricing_type = Column(String) # PerGame / Flat

class CheckIn(Base):
    __tablename__ = "checkins"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class Game(Base):
    __tablename__ = "games"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    court_no = Column(Integer)
    game_type = Column(String) # 1-1, 2-2, 3-3
    shuttles_used = Column(Integer, default=0)
    status = Column(String, default="Playing") # Playing / Finished
    start_time = Column(DateTime, default=datetime.datetime.utcnow)
    end_time = Column(DateTime, nullable=True)

class GamePlayer(Base):
    __tablename__ = "game_players"
    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    team = Column(String) # A / B

class Financial(Base):
    __tablename__ = "financials"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float, default=0.0)
    status = Column(String, default="Pending") # Pending / Paid

# Create tables
def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

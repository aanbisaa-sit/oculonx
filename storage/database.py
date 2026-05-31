"""Event database with SQLAlchemy ORM for persistent storage."""

from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

Base = declarative_base()


class Event(Base):
    """Surveillance event record."""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True)
    event_id = Column(String, unique=True, index=True)
    event_type = Column(String, index=True)
    camera_id = Column(String, index=True)
    timestamp = Column(Float, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    description = Column(String)
    severity = Column(String, default="info")
    metadata_json = Column(String, default="{}")
    acknowledged = Column(Boolean, default=False)


class DetectionRecord(Base):
    """Detection record for analytics."""
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True)
    camera_id = Column(String, index=True)
    class_name = Column(String, index=True)
    confidence = Column(Float)
    bbox_x1 = Column(Integer)
    bbox_y1 = Column(Integer)
    bbox_x2 = Column(Integer)
    bbox_y2 = Column(Integer)
    track_id = Column(Integer, nullable=True)
    timestamp = Column(Float, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Database:
    """Database interface for OculonX."""
    
    def __init__(self, db_path: str = "oculonx.db"):
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
    
    def add_event(self, event_data: dict):
        session = self.Session()
        try:
            event = Event(**event_data)
            session.add(event)
            session.commit()
        finally:
            session.close()
    
    def add_detection(self, detection_data: dict):
        session = self.Session()
        try:
            record = DetectionRecord(**detection_data)
            session.add(record)
            session.commit()
        finally:
            session.close()
    
    def get_events(self, camera_id: str = None, event_type: str = None,
                   limit: int = 100) -> list:
        session = self.Session()
        try:
            query = session.query(Event)
            if camera_id:
                query = query.filter(Event.camera_id == camera_id)
            if event_type:
                query = query.filter(Event.event_type == event_type)
            return query.order_by(Event.timestamp.desc()).limit(limit).all()
        finally:
            session.close()
    
    def get_detection_stats(self, camera_id: str = None, hours: int = 24) -> dict:
        session = self.Session()
        try:
            query = session.query(DetectionRecord)
            if camera_id:
                query = query.filter(DetectionRecord.camera_id == camera_id)
            records = query.all()
            
            class_counts = {}
            for r in records:
                class_counts[r.class_name] = class_counts.get(r.class_name, 0) + 1
            
            return {"total": len(records), "by_class": class_counts}
        finally:
            session.close()

from sqlalchemy import create_engine, Column, String, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()


class AudioFile(Base):
    __tablename__ = "audio_files"

    id = Column(String, primary_key=True)
    filepath = Column(String, unique=True, nullable=False)
    filename = Column(String, nullable=False)
    rj_code = Column(String)

    original_title = Column(Text)
    translated_title = Column(Text)
    artist = Column(Text)
    album = Column(Text)

    cv_list = Column(Text)
    circle = Column(String)

    has_metadata = Column(Boolean, default=False)
    processed = Column(Boolean, default=False)
    error = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Database:
    def __init__(self, db_path: str = "/app/data/audio_files.db"):
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def get_session(self):
        return self.Session()

    def add_or_update_file(
        self, file_id: str, filepath: str, filename: str, rj_code: str = None, **kwargs
    ):
        session = self.get_session()
        try:
            file_record = session.query(AudioFile).filter_by(id=file_id).first()

            if not file_record:
                file_record = AudioFile(id=file_id)

            file_record.filepath = filepath
            file_record.filename = filename
            if rj_code:
                file_record.rj_code = rj_code

            for key, value in kwargs.items():
                if hasattr(file_record, key):
                    setattr(file_record, key, value)

            file_record.updated_at = datetime.utcnow()

            session.add(file_record)
            session.commit()
            return file_record
        finally:
            session.close()

    def get_file_by_id(self, file_id: str):
        session = self.get_session()
        try:
            return session.query(AudioFile).filter_by(id=file_id).first()
        finally:
            session.close()

    def get_all_files(self):
        session = self.get_session()
        try:
            return session.query(AudioFile).order_by(AudioFile.created_at.desc()).all()
        finally:
            session.close()

    def delete_file(self, file_id: str):
        session = self.get_session()
        try:
            file_record = session.query(AudioFile).filter_by(id=file_id).first()
            if file_record:
                session.delete(file_record)
                session.commit()
                return True
            return False
        finally:
            session.close()


db = Database()

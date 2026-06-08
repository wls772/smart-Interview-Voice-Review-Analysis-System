from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

Base = declarative_base()

class InterviewRecord(Base):
    __tablename__ = 'interview_records'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    audio_filename = Column(String(255), nullable=False)
    audio_path = Column(String(500), nullable=False)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    transcriptions = relationship("Transcription", back_populates="interview")
    qa_pairs = relationship("QAPair", back_populates="interview")
    analysis = relationship("AnalysisResult", back_populates="interview", uselist=False)
    report = relationship("Report", back_populates="interview", uselist=False)

class Transcription(Base):
    __tablename__ = 'transcriptions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(Integer, ForeignKey('interview_records.id'))
    speaker = Column(String(50))
    content = Column(Text)
    start_time = Column(Float)
    end_time = Column(Float)
    
    interview = relationship("InterviewRecord", back_populates="transcriptions")

class QAPair(Base):
    __tablename__ = 'qa_pairs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(Integer, ForeignKey('interview_records.id'))
    question = Column(Text)
    answer = Column(Text)
    question_time = Column(Float)
    answer_time = Column(Float)
    
    interview = relationship("InterviewRecord", back_populates="qa_pairs")
    reference = relationship("ReferenceAnswer", back_populates="qa_pair", uselist=False)

class ReferenceAnswer(Base):
    __tablename__ = 'reference_answers'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    qa_id = Column(Integer, ForeignKey('qa_pairs.id'))
    reference_text = Column(Text)
    keywords = Column(JSON)
    
    qa_pair = relationship("QAPair", back_populates="reference")

class AnalysisResult(Base):
    __tablename__ = 'analysis_results'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(Integer, ForeignKey('interview_records.id'))
    fluency_score = Column(Float)
    content_score = Column(Float)
    structure_score = Column(Float)
    suggestions = Column(JSON)
    
    interview = relationship("InterviewRecord", back_populates="analysis")

class Report(Base):
    __tablename__ = 'reports'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    interview_id = Column(Integer, ForeignKey('interview_records.id'))
    content = Column(Text)
    generated_at = Column(DateTime, default=datetime.now)
    
    interview = relationship("InterviewRecord", back_populates="report")

class DatabaseManager:
    def __init__(self, db_url: str = "sqlite:///./interview_analysis.db"):
        self.engine = create_engine(db_url, connect_args={"check_same_thread": False})
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self._create_tables()
    
    def _create_tables(self):
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    def add_interview_record(self, audio_filename: str, audio_path: str) -> InterviewRecord:
        db = next(self.get_session())
        record = InterviewRecord(audio_filename=audio_filename, audio_path=audio_path)
        db.add(record)
        db.commit()
        db.refresh(record)
        return record
    
    def update_status(self, interview_id: int, status: str):
        db = next(self.get_session())
        record = db.query(InterviewRecord).filter(InterviewRecord.id == interview_id).first()
        if record:
            record.status = status
            db.commit()
    
    def get_interview_by_id(self, interview_id: int) -> InterviewRecord:
        db = next(self.get_session())
        return db.query(InterviewRecord).filter(InterviewRecord.id == interview_id).first()
    
    def get_all_interviews(self) -> list:
        db = next(self.get_session())
        return db.query(InterviewRecord).order_by(InterviewRecord.created_at.desc()).all()
    
    def add_transcriptions(self, interview_id: int, transcriptions: list):
        db = next(self.get_session())
        for t in transcriptions:
            transcription = Transcription(
                interview_id=interview_id,
                speaker=t.get("speaker"),
                content=t.get("content"),
                start_time=t.get("start_time"),
                end_time=t.get("end_time")
            )
            db.add(transcription)
        db.commit()
    
    def add_qa_pairs(self, interview_id: int, qa_pairs: list):
        db = next(self.get_session())
        for qa in qa_pairs:
            qa_pair = QAPair(
                interview_id=interview_id,
                question=qa.get("question"),
                answer=qa.get("answer"),
                question_time=qa.get("question_time"),
                answer_time=qa.get("answer_time")
            )
            db.add(qa_pair)
        db.commit()
    
    def add_reference_answers(self, qa_ids: list, references: list):
        db = next(self.get_session())
        for i, ref in enumerate(references):
            reference = ReferenceAnswer(
                qa_id=qa_ids[i],
                reference_text=ref.get("reference"),
                keywords=ref.get("keywords", [])
            )
            db.add(reference)
        db.commit()
    
    def add_analysis_result(self, interview_id: int, analysis: dict):
        db = next(self.get_session())
        result = AnalysisResult(
            interview_id=interview_id,
            fluency_score=analysis.get("fluency_score"),
            content_score=analysis.get("content_score"),
            structure_score=analysis.get("structure_score"),
            suggestions=analysis.get("suggestions", [])
        )
        db.add(result)
        db.commit()
    
    def add_report(self, interview_id: int, content: str):
        db = next(self.get_session())
        report = Report(interview_id=interview_id, content=content)
        db.add(report)
        db.commit()
    
    def delete_interview(self, interview_id: int):
        db = next(self.get_session())
        record = db.query(InterviewRecord).filter(InterviewRecord.id == interview_id).first()
        if record:
            db.delete(record)
            db.commit()

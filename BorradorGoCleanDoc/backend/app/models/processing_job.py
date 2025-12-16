from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, JSON, Integer, Float
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class JobStatusEnum(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    
    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    file_id = Column(String, ForeignKey("files.id"), nullable=False)
    status = Column(Enum(JobStatusEnum), default=JobStatusEnum.PENDING)
    celery_task_id = Column(String, nullable=True)
    
    # Results
    result_data = Column(JSON, nullable=True)
    output_file_s3_path = Column(String, nullable=True)
    
    # Metrics
    processing_time_seconds = Column(Integer, nullable=True)
    data_quality_score = Column(Float, nullable=True)
    records_processed = Column(Integer, nullable=True)
    records_valid = Column(Integer, nullable=True)
    records_with_issues = Column(Integer, nullable=True)
    
    # Agent stats (JSON)
    agent_stats = Column(JSON, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="jobs")
    file = relationship("File", back_populates="job")
    agent_logs = relationship("AgentLog", back_populates="job", cascade="all, delete-orphan")
    report = relationship("Report", back_populates="job", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ProcessingJob {self.id} - {self.status}>"

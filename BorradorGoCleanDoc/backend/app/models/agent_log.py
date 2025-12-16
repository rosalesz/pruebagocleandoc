from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, JSON, Integer, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class AgentStatusEnum(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class AgentLog(Base):
    __tablename__ = "agent_logs"
    
    id = Column(String, primary_key=True, index=True)
    job_id = Column(String, ForeignKey("processing_jobs.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    status = Column(Enum(AgentStatusEnum), default=AgentStatusEnum.PENDING)
    
    # Execution
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    
    # Progress
    progress_percentage = Column(Float, default=0)
    records_processed = Column(Integer, default=0)
    
    # Results
    stats = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    job = relationship("ProcessingJob", back_populates="agent_logs")
    
    def __repr__(self):
        return f"<AgentLog {self.agent_name} - {self.status}>"

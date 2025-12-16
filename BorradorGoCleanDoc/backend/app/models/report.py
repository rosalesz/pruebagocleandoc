from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Float, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(String, primary_key=True, index=True)
    job_id = Column(String, ForeignKey("processing_jobs.id"), nullable=False)
    
    # Content
    summary = Column(JSON, nullable=True)
    quality_metrics = Column(JSON, nullable=True)
    agent_breakdown = Column(JSON, nullable=True)
    roi_calculations = Column(JSON, nullable=True)
    
    # Files
    pdf_s3_path = Column(String, nullable=True)
    excel_s3_path = Column(String, nullable=True)
    
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    job = relationship("ProcessingJob", back_populates="report")
    
    def __repr__(self):
        return f"<Report {self.job_id}>"

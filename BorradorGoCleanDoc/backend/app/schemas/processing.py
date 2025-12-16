from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class ProcessingJobResponse(BaseModel):
    """Response de un job de procesamiento"""
    id: str
    project_id: str
    file_id: str
    status: str
    processing_time_seconds: Optional[int]
    data_quality_score: Optional[float]
    records_processed: Optional[int]
    records_valid: Optional[int]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class ProcessingResultResponse(BaseModel):
    """Response con resultados completos"""
    job_id: str
    processing_time_seconds: int
    data_quality_score: float
    records_processed: int
    records_valid: int
    records_with_issues: int
    
    # Agent stats
    agent_stats: Dict[str, Any]
    
    # ROI
    roi: Dict[str, Any]
    
    # Downloads
    download_links: Dict[str, str]

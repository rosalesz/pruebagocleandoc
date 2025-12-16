from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ProjectCreate(BaseModel):
    """Schema para crear proyecto"""
    name: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = None

class ProjectUpdate(BaseModel):
    """Schema para actualizar proyecto"""
    name: Optional[str] = None
    description: Optional[str] = None

class ProjectResponse(BaseModel):
    """Response de proyecto"""
    id: str
    name: str
    description: Optional[str]
    total_records_processed: int
    total_files_processed: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

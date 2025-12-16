from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base

class FileFormatEnum(str, enum.Enum):
    CSV = "csv"
    JSON = "json"
    EXCEL = "excel"
    PARQUET = "parquet"

class File(Base):
    __tablename__ = "files"
    
    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    original_filename = Column(String, nullable=False)
    file_format = Column(Enum(FileFormatEnum), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    s3_path = Column(String, nullable=False)
    row_count = Column(Integer, nullable=True)
    column_count = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="files")
    job = relationship("ProcessingJob", back_populates="file", uselist=False)
    
    def __repr__(self):
        return f"<File {self.original_filename}>"

from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from database.database import Base

class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    dataset_hash = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    row_count = Column(Integer)

    runs = relationship("ProfilingRun", back_populates="dataset", cascade="all, delete-orphan")

class ProfilingRun(Base):
    __tablename__ = "profiling_runs"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("datasets.id"))
    quality_score = Column(Float)
    completeness = Column(Float)
    uniqueness = Column(Float)
    duplicate_rows = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    dataset = relationship("Dataset", back_populates="runs")
    metadata_columns = relationship("ColumnMetadata", back_populates="run", cascade="all, delete-orphan")

class ColumnMetadata(Base):
    __tablename__ = "column_metadata"

    id = Column(Integer, primary_key=True, index=True)
    profiling_run_id = Column(Integer, ForeignKey("profiling_runs.id"))
    column_name = Column(String, index=True)
    data_type = Column(String)
    description = Column(String)
    semantic_type = Column(String)
    pii = Column(Boolean)
    confidence = Column(Float)
    business_meaning = Column(String)

    run = relationship("ProfilingRun", back_populates="metadata_columns")

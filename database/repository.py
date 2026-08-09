from sqlalchemy.orm import Session
from database.models import Dataset, ProfilingRun, ColumnMetadata

def get_dataset_by_hash(db: Session, dataset_hash: str):
    return db.query(Dataset).filter(Dataset.dataset_hash == dataset_hash).first()

def create_dataset(db: Session, filename: str, dataset_hash: str, row_count: int):
    db_dataset = Dataset(filename=filename, dataset_hash=dataset_hash, row_count=row_count)
    db.add(db_dataset)
    db.commit()
    db.refresh(db_dataset)
    return db_dataset

def create_profiling_run(db: Session, dataset_id: int, quality_score: float, completeness: float, uniqueness: float, duplicate_rows: int):
    db_run = ProfilingRun(
        dataset_id=dataset_id,
        quality_score=quality_score,
        completeness=completeness,
        uniqueness=uniqueness,
        duplicate_rows=duplicate_rows
    )
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    return db_run

def create_column_metadata(db: Session, run_id: int, col_data: dict, data_type: str = "Unknown"):
    db_col = ColumnMetadata(
        profiling_run_id=run_id,
        column_name=col_data['column'],
        data_type=data_type,
        description=col_data['description'],
        semantic_type=col_data['semantic_type'],
        pii=col_data['pii'],
        confidence=col_data['confidence'],
        business_meaning=col_data['business_meaning']
    )
    db.add(db_col)
    db.commit()
    db.refresh(db_col)
    return db_col

def get_all_datasets(db: Session):
    return db.query(Dataset).order_by(Dataset.created_at.desc()).all()

def get_runs_for_dataset(db: Session, dataset_id: int):
    return db.query(ProfilingRun).filter(ProfilingRun.dataset_id == dataset_id).order_by(ProfilingRun.created_at.desc()).all()

def get_metadata_for_run(db: Session, run_id: int):
    return db.query(ColumnMetadata).filter(ColumnMetadata.profiling_run_id == run_id).all()

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.models.job import Job, JobType, CompanySize, Industry, JobStatus
from app.api.v1.users import get_current_user
from app.models.user import User

router = APIRouter()

# Pydanticスキーマ
class JobCreate(BaseModel):
    """求人作成リクエスト"""
    title: str
    company_name: str
    description: str
    requirements: Optional[str] = None
    benefits: Optional[str] = None
    job_type: JobType
    location: str
    remote_work: bool = False
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    company_size: Optional[CompanySize] = None
    industry: Optional[Industry] = None
    company_description: Optional[str] = None
    company_website: Optional[str] = None
    required_experience_years: int = 0

class JobUpdate(BaseModel):
    """求人更新リクエスト"""
    title: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[str] = None
    benefits: Optional[str] = None
    job_type: Optional[JobType] = None
    location: Optional[str] = None
    remote_work: Optional[bool] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    status: Optional[JobStatus] = None

class JobResponse(BaseModel):
    """求人情報レスポンス"""
    id: int
    title: str
    company_name: str
    description: str
    requirements: Optional[str]
    benefits: Optional[str]
    job_type: JobType
    location: str
    remote_work: bool
    salary_min: Optional[float]
    salary_max: Optional[float]
    currency: str
    company_size: Optional[CompanySize]
    industry: Optional[Industry]
    company_description: Optional[str]
    company_website: Optional[str]
    required_experience_years: int
    status: JobStatus
    is_featured: bool
    is_urgent: bool
    views_count: int
    applications_count: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class JobSearchRequest(BaseModel):
    """求人検索リクエスト"""
    query: Optional[str] = None  # 自然言語での検索クエリ
    job_types: Optional[List[JobType]] = None
    locations: Optional[List[str]] = None
    industries: Optional[List[Industry]] = None
    company_sizes: Optional[List[CompanySize]] = None
    min_salary: Optional[float] = None
    max_salary: Optional[float] = None
    remote_work: Optional[bool] = None
    min_experience: Optional[int] = None
    max_experience: Optional[int] = None

@router.post("/", response_model=JobResponse)
async def create_job(
    job_data: JobCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """求人の作成（企業ユーザーのみ）"""
    # 企業ユーザーまたは管理者のみが求人を作成可能
    if current_user.role not in ["employer", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers and admins can create jobs"
        )
    
    job = Job(
        **job_data.model_dump(),
        posted_by=current_user.id,
        status=JobStatus.ACTIVE
    )
    
    db.add(job)
    db.commit()
    db.refresh(job)
    
    return job

@router.get("/", response_model=List[JobResponse])
async def get_jobs(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[JobStatus] = Query(JobStatus.ACTIVE),
    job_type: Optional[JobType] = None,
    industry: Optional[Industry] = None,
    remote_work: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """求人一覧の取得"""
    query = db.query(Job)
    
    # フィルター適用
    if status:
        query = query.filter(Job.status == status)
    if job_type:
        query = query.filter(Job.job_type == job_type)
    if industry:
        query = query.filter(Job.industry == industry)
    if remote_work is not None:
        query = query.filter(Job.remote_work == remote_work)
    
    # ソート（新着順）
    query = query.order_by(Job.created_at.desc())
    
    # ページネーション
    jobs = query.offset(skip).limit(limit).all()
    
    return jobs

@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: Session = Depends(get_db)):
    """特定の求人の詳細取得"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # 閲覧数を増加
    job.views_count += 1
    db.commit()
    
    return job

@router.put("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: int,
    job_data: JobUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """求人情報の更新"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # 投稿者または管理者のみが更新可能
    if job.posted_by != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # 更新データの適用
    for field, value in job_data.model_dump(exclude_unset=True).items():
        setattr(job, field, value)
    
    db.commit()
    db.refresh(job)
    
    return job

@router.delete("/{job_id}")
async def delete_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """求人の削除"""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # 投稿者または管理者のみが削除可能
    if job.posted_by != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db.delete(job)
    db.commit()
    
    return {"message": "Job deleted successfully"}

@router.post("/search", response_model=List[JobResponse])
async def search_jobs(
    search_request: JobSearchRequest,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """高度な求人検索"""
    query = db.query(Job).filter(Job.status == JobStatus.ACTIVE)
    
    # 基本的なフィルター
    if search_request.job_types:
        query = query.filter(Job.job_type.in_(search_request.job_types))
    
    if search_request.industries:
        query = query.filter(Job.industry.in_(search_request.industries))
    
    if search_request.company_sizes:
        query = query.filter(Job.company_size.in_(search_request.company_sizes))
    
    if search_request.remote_work is not None:
        query = query.filter(Job.remote_work == search_request.remote_work)
    
    # 給与範囲フィルター
    if search_request.min_salary:
        query = query.filter(
            or_(Job.salary_min >= search_request.min_salary,
                Job.salary_max >= search_request.min_salary)
        )
    
    if search_request.max_salary:
        query = query.filter(
            or_(Job.salary_min <= search_request.max_salary,
                Job.salary_max <= search_request.max_salary)
        )
    
    # 経験年数フィルター
    if search_request.min_experience is not None:
        query = query.filter(Job.required_experience_years >= search_request.min_experience)
    
    if search_request.max_experience is not None:
        query = query.filter(Job.required_experience_years <= search_request.max_experience)
    
    # 勤務地フィルター
    if search_request.locations:
        location_filters = [Job.location.ilike(f"%{location}%") for location in search_request.locations]
        query = query.filter(or_(*location_filters))
    
    # テキスト検索（タイトル、説明、要件で検索）
    if search_request.query:
        text_search = f"%{search_request.query}%"
        query = query.filter(
            or_(
                Job.title.ilike(text_search),
                Job.description.ilike(text_search),
                Job.requirements.ilike(text_search),
                Job.company_name.ilike(text_search)
            )
        )
    
    # ソート（関連度順、その後新着順）
    query = query.order_by(Job.is_featured.desc(), Job.created_at.desc())
    
    # ページネーション
    jobs = query.offset(skip).limit(limit).all()
    
    return jobs

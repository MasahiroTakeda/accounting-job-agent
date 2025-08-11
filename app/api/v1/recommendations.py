from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.core.database import get_db
from app.models.recommendation import JobRecommendation, JobPreference, RecommendationStatus
from app.models.job import Job
from app.api.v1.users import get_current_user
from app.models.user import User

router = APIRouter()

# Pydanticスキーマ
class PreferenceCreate(BaseModel):
    """希望条件作成リクエスト"""
    preference_text: str  # 自然言語での希望条件
    preferred_job_types: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    remote_work_preference: Optional[bool] = None
    min_salary: Optional[float] = None
    max_salary: Optional[float] = None
    preferred_industries: Optional[List[str]] = None
    preferred_company_sizes: Optional[List[str]] = None

class PreferenceResponse(BaseModel):
    """希望条件レスポンス"""
    id: int
    preference_text: str
    preferred_job_types: Optional[List[str]]
    preferred_locations: Optional[List[str]]
    remote_work_preference: Optional[bool]
    min_salary: Optional[float]
    max_salary: Optional[float]
    preferred_industries: Optional[List[str]]
    preferred_company_sizes: Optional[List[str]]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class RecommendationResponse(BaseModel):
    """推薦求人レスポンス"""
    id: int
    job_id: int
    relevance_score: float
    reasoning: str
    match_factors: Optional[List[str]]
    status: RecommendationStatus
    created_at: datetime
    viewed_at: Optional[datetime]
    
    # ネストした求人情報
    job: dict  # 簡略化された求人情報
    
    class Config:
        from_attributes = True

class RecommendationUpdate(BaseModel):
    """推薦ステータス更新"""
    status: RecommendationStatus

@router.post("/preferences", response_model=PreferenceResponse)
async def create_or_update_preference(
    preference_data: PreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """希望条件の作成・更新"""
    # 既存の希望条件があるかチェック
    existing_preference = db.query(JobPreference).filter(
        JobPreference.user_id == current_user.id
    ).first()
    
    if existing_preference:
        # 既存の希望条件を更新
        for field, value in preference_data.model_dump().items():
            if field in ['preferred_job_types', 'preferred_locations', 'preferred_industries', 'preferred_company_sizes']:
                # リスト型フィールドはJSON文字列として保存
                import json
                setattr(existing_preference, field, json.dumps(value) if value else None)
            else:
                setattr(existing_preference, field, value)
        
        db.commit()
        db.refresh(existing_preference)
        return existing_preference
    else:
        # 新しい希望条件を作成
        import json
        preference = JobPreference(
            user_id=current_user.id,
            preference_text=preference_data.preference_text,
            preferred_job_types=json.dumps(preference_data.preferred_job_types) if preference_data.preferred_job_types else None,
            preferred_locations=json.dumps(preference_data.preferred_locations) if preference_data.preferred_locations else None,
            remote_work_preference=preference_data.remote_work_preference,
            min_salary=preference_data.min_salary,
            max_salary=preference_data.max_salary,
            preferred_industries=json.dumps(preference_data.preferred_industries) if preference_data.preferred_industries else None,
            preferred_company_sizes=json.dumps(preference_data.preferred_company_sizes) if preference_data.preferred_company_sizes else None
        )
        
        db.add(preference)
        db.commit()
        db.refresh(preference)
        return preference

@router.get("/preferences", response_model=Optional[PreferenceResponse])
async def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """ユーザーの希望条件を取得"""
    preference = db.query(JobPreference).filter(
        JobPreference.user_id == current_user.id
    ).first()
    
    if not preference:
        return None
    
    # JSON文字列をリストに変換
    import json
    preference_dict = preference.__dict__.copy()
    for field in ['preferred_job_types', 'preferred_locations', 'preferred_industries', 'preferred_company_sizes']:
        if preference_dict.get(field):
            try:
                preference_dict[field] = json.loads(preference_dict[field])
            except:
                preference_dict[field] = []
    
    return preference_dict

@router.get("/", response_model=List[RecommendationResponse])
async def get_recommendations(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[RecommendationStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """ユーザーへの求人推薦を取得"""
    query = db.query(JobRecommendation).filter(
        JobRecommendation.user_id == current_user.id
    )
    
    if status:
        query = query.filter(JobRecommendation.status == status)
    
    # 関連度スコア順でソート
    query = query.order_by(JobRecommendation.relevance_score.desc())
    
    recommendations = query.offset(skip).limit(limit).all()
    
    # 求人情報を含めてレスポンスを構築
    result = []
    for rec in recommendations:
        job = db.query(Job).filter(Job.id == rec.job_id).first()
        rec_dict = rec.__dict__.copy()
        rec_dict['job'] = {
            'id': job.id if job else None,
            'title': job.title if job else 'Unknown',
            'company_name': job.company_name if job else 'Unknown',
            'location': job.location if job else 'Unknown',
            'job_type': job.job_type.value if job and job.job_type else 'Unknown',
            'salary_min': job.salary_min if job else None,
            'salary_max': job.salary_max if job else None,
        }
        
        # match_factorsをリストに変換
        import json
        if rec_dict.get('match_factors'):
            try:
                rec_dict['match_factors'] = json.loads(rec_dict['match_factors'])
            except:
                rec_dict['match_factors'] = []
        
        result.append(rec_dict)
    
    return result

@router.put("/{recommendation_id}", response_model=RecommendationResponse)
async def update_recommendation_status(
    recommendation_id: int,
    update_data: RecommendationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """推薦のステータスを更新（既読、興味あり/なし等）"""
    recommendation = db.query(JobRecommendation).filter(
        JobRecommendation.id == recommendation_id,
        JobRecommendation.user_id == current_user.id
    ).first()
    
    if not recommendation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recommendation not found"
        )
    
    # ステータス更新
    recommendation.status = update_data.status
    
    # viewed_atの更新
    if update_data.status == RecommendationStatus.VIEWED and not recommendation.viewed_at:
        from datetime import datetime
        recommendation.viewed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(recommendation)
    
    # 求人情報を含めてレスポンス
    job = db.query(Job).filter(Job.id == recommendation.job_id).first()
    rec_dict = recommendation.__dict__.copy()
    rec_dict['job'] = {
        'id': job.id if job else None,
        'title': job.title if job else 'Unknown',
        'company_name': job.company_name if job else 'Unknown',
        'location': job.location if job else 'Unknown',
        'job_type': job.job_type.value if job and job.job_type else 'Unknown',
        'salary_min': job.salary_min if job else None,
        'salary_max': job.salary_max if job else None,
    }
    
    return rec_dict

@router.post("/generate")
async def generate_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AIによる求人推薦の生成"""
    # ユーザーの希望条件を取得
    preference = db.query(JobPreference).filter(
        JobPreference.user_id == current_user.id
    ).first()
    
    if not preference:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No preferences found. Please set your job preferences first."
        )
    
    # TODO: ここで実際のAI推薦ロジックを実装
    # 現在は簡単なルールベースの推薦を実装
    from sqlalchemy import and_
    
    # アクティブな求人を取得
    query = db.query(Job).filter(Job.status == "active")
    
    # 基本的な条件でフィルタリング
    if preference.min_salary:
        query = query.filter(
            (Job.salary_min >= preference.min_salary) | 
            (Job.salary_max >= preference.min_salary)
        )
    
    jobs = query.limit(10).all()  # 最大10件の推薦
    
    # 既存の推薦を削除（新しい推薦を生成）
    db.query(JobRecommendation).filter(
        JobRecommendation.user_id == current_user.id
    ).delete()
    
    # 新しい推薦を作成
    recommendations_created = 0
    for i, job in enumerate(jobs):
        # 関連度スコアを計算（簡単な例）
        score = 0.9 - (i * 0.1)  # 順位に基づく簡単なスコア
        
        recommendation = JobRecommendation(
            user_id=current_user.id,
            job_id=job.id,
            relevance_score=score,
            reasoning=f"この求人は{job.company_name}の{job.title}ポジションで、あなたの希望条件にマッチしています。",
            match_factors='["location_match", "experience_level"]',
            status=RecommendationStatus.PENDING
        )
        
        db.add(recommendation)
        recommendations_created += 1
    
    db.commit()
    
    return {
        "message": f"{recommendations_created} recommendations generated successfully",
        "recommendations_count": recommendations_created
    }

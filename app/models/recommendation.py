from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Float, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class RecommendationStatus(str, enum.Enum):
    """推薦ステータス"""
    PENDING = "pending"        # 未確認
    VIEWED = "viewed"          # 閲覧済み
    INTERESTED = "interested"  # 興味あり
    NOT_INTERESTED = "not_interested"  # 興味なし
    APPLIED = "applied"        # 応募済み

class ApplicationStatus(str, enum.Enum):
    """応募ステータス"""
    SUBMITTED = "submitted"    # 応募済み
    SCREENING = "screening"    # 書類選考中
    INTERVIEW = "interview"    # 面接中
    OFFER = "offer"           # 内定
    REJECTED = "rejected"     # 不採用
    WITHDRAWN = "withdrawn"   # 辞退

class JobPreference(Base):
    """求職者の希望条件"""
    __tablename__ = "job_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 希望条件（自然言語）
    preference_text = Column(Text)  # 自然言語での希望条件
    
    # 構造化された希望条件
    preferred_job_types = Column(Text)  # JSON: ["full_time", "contract"]
    preferred_locations = Column(Text)  # JSON: ["東京都", "大阪府"]
    remote_work_preference = Column(Boolean)
    min_salary = Column(Float)
    max_salary = Column(Float)
    preferred_industries = Column(Text)  # JSON
    preferred_company_sizes = Column(Text)  # JSON
    
    # AI処理用ベクトル
    embedding_vector = Column(Text)  # JSON形式でベクトルを保存
    
    # タイムスタンプ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # リレーション
    user = relationship("User", back_populates="job_preferences")

class JobRecommendation(Base):
    """求人推薦"""
    __tablename__ = "job_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    # 推薦スコア・理由
    relevance_score = Column(Float, nullable=False)  # 0.0-1.0の関連度スコア
    reasoning = Column(Text)  # AIによる推薦理由
    match_factors = Column(Text)  # JSON: マッチした要因
    
    # ステータス
    status = Column(Enum(RecommendationStatus), default=RecommendationStatus.PENDING)
    
    # タイムスタンプ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    viewed_at = Column(DateTime(timezone=True))
    
    # リレーション
    user = relationship("User", back_populates="recommendations")
    job = relationship("Job", back_populates="recommendations")

class JobApplication(Base):
    """求人応募"""
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    # 応募情報
    cover_letter = Column(Text)
    resume_url = Column(String(255))
    portfolio_url = Column(String(255))
    
    # ステータス
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.SUBMITTED)
    notes = Column(Text)  # 企業側のメモ
    
    # タイムスタンプ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # リレーション
    user = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")

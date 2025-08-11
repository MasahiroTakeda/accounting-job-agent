from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum, ForeignKey, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class JobType(str, enum.Enum):
    """雇用形態"""
    FULL_TIME = "full_time"      # 正社員
    PART_TIME = "part_time"      # パート・アルバイト
    CONTRACT = "contract"        # 契約社員
    FREELANCE = "freelance"      # フリーランス
    INTERNSHIP = "internship"    # インターンシップ

class CompanySize(str, enum.Enum):
    """企業規模"""
    STARTUP = "startup"          # スタートアップ（〜50名）
    SMALL = "small"             # 中小企業（51〜300名）
    MEDIUM = "medium"           # 中堅企業（301〜1000名）
    LARGE = "large"             # 大企業（1001名〜）
    ENTERPRISE = "enterprise"    # 大手企業（5000名〜）

class Industry(str, enum.Enum):
    """業界"""
    AUDIT_FIRM = "audit_firm"           # 監査法人
    ACCOUNTING_FIRM = "accounting_firm"  # 会計事務所
    TAX_FIRM = "tax_firm"               # 税理士事務所
    CONSULTING = "consulting"           # コンサルティング
    FINANCIAL_SERVICES = "financial_services"  # 金融サービス
    MANUFACTURING = "manufacturing"      # 製造業
    RETAIL = "retail"                   # 小売業
    TECHNOLOGY = "technology"           # IT・テクノロジー
    HEALTHCARE = "healthcare"           # ヘルスケア
    REAL_ESTATE = "real_estate"         # 不動産
    GOVERNMENT = "government"           # 公的機関
    NON_PROFIT = "non_profit"           # 非営利団体

class JobStatus(str, enum.Enum):
    """求人ステータス"""
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"
    DRAFT = "draft"

class Job(Base):
    """求人情報モデル"""
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    company_name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False)
    requirements = Column(Text)
    benefits = Column(Text)
    
    # 勤務条件
    job_type = Column(Enum(JobType), nullable=False)
    location = Column(String(255), nullable=False)
    remote_work = Column(Boolean, default=False)
    salary_min = Column(Numeric(10, 2))
    salary_max = Column(Numeric(10, 2))
    currency = Column(String(3), default="JPY")
    
    # 企業情報
    company_size = Column(Enum(CompanySize))
    industry = Column(Enum(Industry))
    company_description = Column(Text)
    company_website = Column(String(255))
    
    # 必要なスキル・資格（JSON形式）
    required_skills = Column(Text)
    preferred_skills = Column(Text)
    required_certifications = Column(Text)
    required_experience_years = Column(Integer, default=0)
    
    # ステータス・フラグ
    status = Column(Enum(JobStatus), default=JobStatus.ACTIVE)
    is_featured = Column(Boolean, default=False)
    is_urgent = Column(Boolean, default=False)
    
    # SEO・検索用
    tags = Column(Text)  # JSON形式
    search_keywords = Column(Text)
    
    # 掲載情報
    posted_by = Column(Integer, ForeignKey("users.id"))
    views_count = Column(Integer, default=0)
    applications_count = Column(Integer, default=0)
    
    # タイムスタンプ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    expires_at = Column(DateTime(timezone=True))
    
    # リレーション
    poster = relationship("User")
    applications = relationship("JobApplication", back_populates="job")
    recommendations = relationship("JobRecommendation", back_populates="job")

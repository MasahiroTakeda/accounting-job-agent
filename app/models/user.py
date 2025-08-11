from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum

class UserRole(str, enum.Enum):
    """ユーザーロール"""
    JOB_SEEKER = "job_seeker"
    EMPLOYER = "employer"
    ADMIN = "admin"

class ExperienceLevel(str, enum.Enum):
    """経験レベル"""
    ENTRY = "entry"          # 未経験・新卒
    JUNIOR = "junior"        # 1-3年
    MID = "mid"             # 3-7年
    SENIOR = "senior"       # 7-15年
    EXPERT = "expert"       # 15年以上

class AccountingCertification(str, enum.Enum):
    """会計資格"""
    CPA = "cpa"                    # 公認会計士
    TAX_ACCOUNTANT = "tax_accountant"  # 税理士
    BOOKKEEPING_1 = "bookkeeping_1"    # 簿記1級
    BOOKKEEPING_2 = "bookkeeping_2"    # 簿記2級
    USCPA = "uscpa"                    # 米国公認会計士
    CIA = "cia"                        # 公認内部監査人
    CFP = "cfp"                        # CFP
    FP = "fp"                          # FP技能士

class User(Base):
    """ユーザーモデル"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.JOB_SEEKER)
    
    # プロフィール情報
    experience_level = Column(Enum(ExperienceLevel))
    years_of_experience = Column(Integer, default=0)
    current_position = Column(String(255))
    current_company = Column(String(255))
    location = Column(String(255))
    certifications = Column(Text)  # JSON形式で複数資格を格納
    skills = Column(Text)  # JSON形式でスキルリストを格納
    bio = Column(Text)
    
    # フラグ
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_job_seeking = Column(Boolean, default=True)
    
    # タイムスタンプ
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True))
    
    # リレーション
    job_preferences = relationship("JobPreference", back_populates="user")
    applications = relationship("JobApplication", back_populates="user")
    recommendations = relationship("JobRecommendation", back_populates="user")

#!/usr/bin/env python
"""
サンプルデータ投入スクリプト
"""

import asyncio
import json
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.core.security import get_password_hash
from app.models.user import User, UserRole, ExperienceLevel, AccountingCertification
from app.models.job import Job, JobType, CompanySize, Industry, JobStatus
from app.models.recommendation import JobPreference
from app.core.database import Base

def create_sample_data():
    """サンプルデータの作成"""
    
    # テーブル作成
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # サンプルユーザー作成
        users_data = [
            {
                "email": "yamada@example.com",
                "username": "yamada_cpa",
                "password": "password123",
                "full_name": "山田太郎",
                "role": UserRole.JOB_SEEKER,
                "experience_level": ExperienceLevel.MID,
                "years_of_experience": 5,
                "current_position": "監査法人シニア",
                "current_company": "大手監査法人",
                "location": "東京都",
                "certifications": json.dumps(["cpa"]),
                "skills": json.dumps(["監査", "内部統制", "IFRS", "Excel", "PowerBI"]),
                "bio": "公認会計士として5年の経験があります。監査業務に従事しており、内部統制やIFRSにも詳しいです。",
                "is_job_seeking": True
            },
            {
                "email": "tanaka@example.com", 
                "username": "tanaka_tax",
                "password": "password123",
                "full_name": "田中花子",
                "role": UserRole.JOB_SEEKER,
                "experience_level": ExperienceLevel.SENIOR,
                "years_of_experience": 8,
                "current_position": "税理士事務所マネージャー",
                "current_company": "中堅税理士事務所",
                "location": "大阪府",
                "certifications": json.dumps(["tax_accountant", "bookkeeping_1"]),
                "skills": json.dumps(["税務申告", "相続税", "法人税", "消費税", "給与計算"]),
                "bio": "税理士として8年の実務経験があります。特に相続税と法人税務に強みがあります。",
                "is_job_seeking": True
            },
            {
                "email": "sato@example.com",
                "username": "sato_accounting",
                "password": "password123",
                "full_name": "佐藤次郎",
                "role": UserRole.JOB_SEEKER,
                "experience_level": ExperienceLevel.JUNIOR,
                "years_of_experience": 2,
                "current_position": "経理スタッフ",
                "current_company": "製造業A社",
                "location": "愛知県",
                "certifications": json.dumps(["bookkeeping_2"]),
                "skills": json.dumps(["仕訳", "月次決算", "年次決算", "給与計算", "Excel"]),
                "bio": "製造業で経理業務を2年経験しています。簿記1級取得を目指して勉強中です。",
                "is_job_seeking": True
            }
        ]
        
        created_users = []
        for user_data in users_data:
            # パスワードハッシュ化
            password = user_data.pop("password")
            hashed_password = get_password_hash(password)
            
            user = User(
                **user_data,
                hashed_password=hashed_password
            )
            db.add(user)
            db.flush()
            created_users.append(user)
        
        # サンプル求人作成
        jobs_data = [
            {
                "title": "公認会計士（監査業務）",
                "company_name": "Big4監査法人",
                "description": "上場企業の監査業務を担当していただきます。チームの一員として、監査計画の策定から実査まで幅広く経験できます。",
                "requirements": "公認会計士資格必須、監査経験3年以上",
                "benefits": "賞与年2回、資格手当、研修制度充実",
                "job_type": JobType.FULL_TIME,
                "location": "東京都中央区",
                "remote_work": False,
                "salary_min": 600.0,
                "salary_max": 1000.0,
                "company_size": CompanySize.LARGE,
                "industry": Industry.AUDIT_FIRM,
                "company_description": "国内大手の監査法人として、多数の上場企業の監査を手掛けています。",
                "required_experience_years": 3,
                "status": JobStatus.ACTIVE,
                "posted_by": created_users[0].id
            },
            {
                "title": "税理士（法人税務担当）",
                "company_name": "中央税理士法人",
                "description": "中小企業から上場企業まで幅広いクライアントの法人税務業務を担当。税務申告書作成、税務相談、税務調査対応など。",
                "requirements": "税理士資格または科目合格、法人税務経験3年以上",
                "benefits": "完全週休2日制、賞与年2回、退職金制度",
                "job_type": JobType.FULL_TIME,
                "location": "大阪府大阪市",
                "remote_work": True,
                "salary_min": 500.0,
                "salary_max": 800.0,
                "company_size": CompanySize.MEDIUM,
                "industry": Industry.TAX_FIRM,
                "company_description": "創業50年の実績ある税理士法人。関西を中心に幅広いクライアントサービスを提供。",
                "required_experience_years": 3,
                "status": JobStatus.ACTIVE,
                "posted_by": created_users[1].id
            },
            {
                "title": "経理マネージャー候補",
                "company_name": "グローバル製造業B社",
                "description": "月次・年次決算業務、連結決算、開示業務、予算管理など経理業務全般。将来的にはマネージャーとしてチームを牽引していただきます。",
                "requirements": "経理経験5年以上、簿記1級または同等のスキル、マネジメント経験歓迎",
                "benefits": "年収400-700万円、賞与年2回、福利厚生充実",
                "job_type": JobType.FULL_TIME,
                "location": "愛知県名古屋市",
                "remote_work": True,
                "salary_min": 400.0,
                "salary_max": 700.0,
                "company_size": CompanySize.LARGE,
                "industry": Industry.MANUFACTURING,
                "company_description": "グローバルに展開する製造業。安定した経営基盤と成長性を兼ね備えた企業です。",
                "required_experience_years": 5,
                "status": JobStatus.ACTIVE,
                "posted_by": created_users[0].id
            },
            {
                "title": "IPO準備担当（公認会計士）",
                "company_name": "成長ベンチャーC社",
                "description": "IPOを目指すベンチャー企業での経理・財務業務。内部統制構築、監査対応、開示資料作成など。",
                "requirements": "公認会計士資格、IPO準備経験または監査法人での経験",
                "benefits": "ストックオプション、裁量労働制、リモートワーク可",
                "job_type": JobType.FULL_TIME,
                "location": "東京都渋谷区",
                "remote_work": True,
                "salary_min": 700.0,
                "salary_max": 1200.0,
                "company_size": CompanySize.STARTUP,
                "industry": Industry.TECHNOLOGY,
                "company_description": "AI技術を活用したSaaSサービスを展開するベンチャー企業。IPO準備中。",
                "required_experience_years": 3,
                "status": JobStatus.ACTIVE,
                "posted_by": created_users[0].id
            },
            {
                "title": "経理スタッフ（未経験歓迎）",
                "company_name": "地域密着企業D社",
                "description": "経理業務の基本から学べる環境です。仕訳入力、請求書発行、月次資料作成などからスタート。",
                "requirements": "簿記2級以上、未経験可、Excel基本操作",
                "benefits": "教育制度充実、資格取得支援、年間休日120日",
                "job_type": JobType.FULL_TIME,
                "location": "福岡県福岡市",
                "remote_work": False,
                "salary_min": 250.0,
                "salary_max": 350.0,
                "company_size": CompanySize.SMALL,
                "industry": Industry.RETAIL,
                "company_description": "地域に根ざした小売業。アットホームな職場環境が自慢です。",
                "required_experience_years": 0,
                "status": JobStatus.ACTIVE,
                "posted_by": created_users[1].id
            }
        ]
        
        for job_data in jobs_data:
            job = Job(**job_data)
            db.add(job)
        
        # サンプル希望条件作成
        preferences_data = [
            {
                "user_id": created_users[0].id,
                "preference_text": "監査法人またはコンサルティングファームで、公認会計士としてのスキルを活かせる仕事を希望します。年収は600万円以上で、東京都内勤務を希望。",
                "preferred_job_types": json.dumps(["full_time"]),
                "preferred_locations": json.dumps(["東京都"]),
                "min_salary": 600.0,
                "preferred_industries": json.dumps(["audit_firm", "consulting"]),
                "preferred_company_sizes": json.dumps(["medium", "large"])
            },
            {
                "user_id": created_users[1].id,
                "preference_text": "税理士としての経験を活かし、関西圏で税務業務に従事したいです。リモートワーク可能な環境を希望。年収500万円以上。",
                "preferred_job_types": json.dumps(["full_time"]),
                "preferred_locations": json.dumps(["大阪府", "京都府"]),
                "remote_work_preference": True,
                "min_salary": 500.0,
                "preferred_industries": json.dumps(["tax_firm", "accounting_firm"]),
                "preferred_company_sizes": json.dumps(["small", "medium"])
            },
            {
                "user_id": created_users[2].id,
                "preference_text": "製造業での経理経験を活かし、さらにスキルアップできる環境を求めています。愛知県内で年収400万円以上を希望。",
                "preferred_job_types": json.dumps(["full_time"]),
                "preferred_locations": json.dumps(["愛知県"]),
                "min_salary": 400.0,
                "preferred_industries": json.dumps(["manufacturing", "technology"]),
                "preferred_company_sizes": json.dumps(["medium", "large"])
            }
        ]
        
        for pref_data in preferences_data:
            preference = JobPreference(**pref_data)
            db.add(preference)
        
        db.commit()
        print("✅ サンプルデータの投入が完了しました！")
        print(f"作成されたユーザー数: {len(users_data)}")
        print(f"作成された求人数: {len(jobs_data)}")
        print(f"作成された希望条件数: {len(preferences_data)}")
        
        print("\n📧 テストユーザーのログイン情報:")
        for user_data in users_data:
            print(f"  - {user_data['full_name']}: {user_data['email']} / password123")
            
    except Exception as e:
        db.rollback()
        print(f"❌ エラーが発生しました: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()

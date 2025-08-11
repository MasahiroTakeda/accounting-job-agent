from typing import List, Dict, Optional
import openai
from app.core.config import settings
import json
import logging

logger = logging.getLogger(__name__)

class AIService:
    """OpenAI APIを使用したAIサービス"""
    
    def __init__(self):
        if settings.OPENAI_API_KEY:
            openai.api_key = settings.OPENAI_API_KEY
        else:
            logger.warning("OpenAI API key not configured")
    
    async def parse_job_preferences(self, preference_text: str) -> Dict:
        """自然言語の希望条件を構造化データに変換"""
        if not settings.OPENAI_API_KEY:
            # OpenAI APIが利用できない場合の簡単なフォールバック
            return self._simple_parse_preferences(preference_text)
        
        try:
            system_prompt = """
            あなたは会計・経理分野の求人マッチング専門のAIアシスタントです。
            ユーザーの自然言語での希望条件を以下のJSON形式に構造化してください：
            
            {
                "job_types": ["full_time", "part_time", "contract", "freelance"],
                "locations": ["東京都", "大阪府"],
                "industries": ["audit_firm", "accounting_firm", "consulting"],
                "company_sizes": ["small", "medium", "large"],
                "min_salary": 400,
                "max_salary": 800,
                "remote_work": true,
                "required_certifications": ["cpa", "tax_accountant"],
                "experience_level": "mid",
                "keywords": ["監査", "税務", "経理"]
            }
            
            業界一覧:
            - audit_firm: 監査法人
            - accounting_firm: 会計事務所
            - tax_firm: 税理士事務所
            - consulting: コンサルティング
            - financial_services: 金融サービス
            - manufacturing: 製造業
            - technology: IT・テクノロジー
            
            資格一覧:
            - cpa: 公認会計士
            - tax_accountant: 税理士
            - bookkeeping_1: 簿記1級
            - uscpa: 米国公認会計士
            - cia: 公認内部監査人
            """
            
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"以下の希望条件を解析してください：\n{preference_text}"}
                ],
                temperature=0.1
            )
            
            result = response.choices[0].message.content
            return json.loads(result)
            
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._simple_parse_preferences(preference_text)
    
    def _simple_parse_preferences(self, preference_text: str) -> Dict:
        """OpenAI APIが利用できない場合の簡単な解析"""
        result = {
            "job_types": [],
            "locations": [],
            "industries": [],
            "company_sizes": [],
            "min_salary": None,
            "max_salary": None,
            "remote_work": None,
            "required_certifications": [],
            "experience_level": None,
            "keywords": []
        }
        
        text_lower = preference_text.lower()
        
        # 雇用形態の検出
        if any(word in text_lower for word in ["正社員", "フルタイム", "正規雇用"]):
            result["job_types"].append("full_time")
        if any(word in text_lower for word in ["契約", "契約社員"]):
            result["job_types"].append("contract")
        if any(word in text_lower for word in ["フリーランス", "業務委託"]):
            result["job_types"].append("freelance")
        
        # 勤務地の検出
        locations = ["東京", "大阪", "名古屋", "福岡", "札幌", "仙台", "広島"]
        for location in locations:
            if location in preference_text:
                result["locations"].append(f"{location}都" if location == "東京" else f"{location}府" if location in ["大阪", "京都"] else f"{location}市")
        
        # リモートワークの検出
        if any(word in text_lower for word in ["リモート", "在宅", "テレワーク"]):
            result["remote_work"] = True
        
        # 業界の検出
        if any(word in text_lower for word in ["監査法人", "監査"]):
            result["industries"].append("audit_firm")
        if any(word in text_lower for word in ["会計事務所", "会計"]):
            result["industries"].append("accounting_firm")
        if any(word in text_lower for word in ["税理士", "税務"]):
            result["industries"].append("tax_firm")
        if any(word in text_lower for word in ["コンサル", "コンサルティング"]):
            result["industries"].append("consulting")
        
        # 資格の検出
        if any(word in text_lower for word in ["公認会計士", "cpa"]):
            result["required_certifications"].append("cpa")
        if any(word in text_lower for word in ["税理士"]):
            result["required_certifications"].append("tax_accountant")
        if any(word in text_lower for word in ["簿記1級", "簿記一級"]):
            result["required_certifications"].append("bookkeeping_1")
        
        return result
    
    async def calculate_job_match_score(
        self, 
        user_profile: Dict, 
        job_data: Dict,
        user_preferences: Dict
    ) -> Dict:
        """ユーザープロフィールと求人のマッチ度を計算"""
        
        score = 0.0
        max_score = 100.0
        match_factors = []
        reasoning_parts = []
        
        # 1. 勤務地マッチング (20点)
        if user_preferences.get("locations"):
            job_location = job_data.get("location", "")
            for preferred_location in user_preferences["locations"]:
                if preferred_location in job_location:
                    score += 20
                    match_factors.append("location_match")
                    reasoning_parts.append(f"希望勤務地「{preferred_location}」にマッチ")
                    break
        
        # 2. 雇用形態マッチング (15点)
        if user_preferences.get("job_types"):
            job_type = job_data.get("job_type", "")
            if job_type in user_preferences["job_types"]:
                score += 15
                match_factors.append("job_type_match")
                reasoning_parts.append(f"希望雇用形態「{job_type}」にマッチ")
        
        # 3. 業界マッチング (20点)
        if user_preferences.get("industries"):
            job_industry = job_data.get("industry", "")
            if job_industry in user_preferences["industries"]:
                score += 20
                match_factors.append("industry_match")
                reasoning_parts.append(f"希望業界「{job_industry}」にマッチ")
        
        # 4. 給与マッチング (15点)
        user_min_salary = user_preferences.get("min_salary")
        user_max_salary = user_preferences.get("max_salary")
        job_min_salary = job_data.get("salary_min")
        job_max_salary = job_data.get("salary_max")
        
        if user_min_salary and job_max_salary and job_max_salary >= user_min_salary:
            score += 10
            match_factors.append("salary_min_match")
            reasoning_parts.append("最低希望給与を満たしている")
        
        if user_max_salary and job_min_salary and job_min_salary <= user_max_salary:
            score += 5
            match_factors.append("salary_range_match")
        
        # 5. 経験年数マッチング (10点)
        user_experience = user_profile.get("years_of_experience", 0)
        required_experience = job_data.get("required_experience_years", 0)
        
        if user_experience >= required_experience:
            score += 10
            match_factors.append("experience_match")
            reasoning_parts.append(f"必要経験年数{required_experience}年を満たしている")
        
        # 6. リモートワークマッチング (10点)
        if user_preferences.get("remote_work") and job_data.get("remote_work"):
            score += 10
            match_factors.append("remote_work_match")
            reasoning_parts.append("リモートワーク可能")
        
        # 7. 資格マッチング (10点)
        user_certifications = user_profile.get("certifications", [])
        if isinstance(user_certifications, str):
            try:
                user_certifications = json.loads(user_certifications)
            except:
                user_certifications = []
        
        required_certs = user_preferences.get("required_certifications", [])
        for cert in required_certs:
            if cert in user_certifications:
                score += 10
                match_factors.append("certification_match")
                reasoning_parts.append(f"必要資格「{cert}」を保有")
                break
        
        # スコアを正規化 (0.0-1.0)
        normalized_score = min(score / max_score, 1.0)
        
        # 推薦理由を生成
        if reasoning_parts:
            reasoning = "この求人は以下の理由でおすすめです: " + "、".join(reasoning_parts)
        else:
            reasoning = "この求人はあなたのプロフィールに基づいて選択されました。"
        
        return {
            "relevance_score": normalized_score,
            "reasoning": reasoning,
            "match_factors": match_factors,
            "score_breakdown": {
                "location": 20 if "location_match" in match_factors else 0,
                "job_type": 15 if "job_type_match" in match_factors else 0,
                "industry": 20 if "industry_match" in match_factors else 0,
                "salary": 15 if any("salary" in factor for factor in match_factors) else 0,
                "experience": 10 if "experience_match" in match_factors else 0,
                "remote_work": 10 if "remote_work_match" in match_factors else 0,
                "certification": 10 if "certification_match" in match_factors else 0
            }
        }
    
    async def enhance_job_description(self, job_data: Dict) -> str:
        """求人情報をAIで整理・強化"""
        if not settings.OPENAI_API_KEY:
            return job_data.get("description", "")
        
        try:
            system_prompt = """
            あなたは会計・経理分野の求人情報を分かりやすく整理する専門家です。
            与えられた求人情報を以下の構造で整理し、魅力的で詳細な説明に変換してください：
            
            1. 職種・ポジション概要
            2. 主な業務内容
            3. 求めるスキル・経験
            4. 得られる経験・キャリアパス
            5. 勤務条件・待遇
            
            会計・経理業界の専門用語を適切に使用し、求職者にとって魅力的な内容にしてください。
            """
            
            job_info = f"""
            職種: {job_data.get('title', '')}
            会社名: {job_data.get('company_name', '')}
            業界: {job_data.get('industry', '')}
            勤務地: {job_data.get('location', '')}
            雇用形態: {job_data.get('job_type', '')}
            給与: {job_data.get('salary_min', '')} - {job_data.get('salary_max', '')}万円
            説明: {job_data.get('description', '')}
            要件: {job_data.get('requirements', '')}
            """
            
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": job_info}
                ],
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"OpenAI API error in job description enhancement: {e}")
            return job_data.get("description", "")

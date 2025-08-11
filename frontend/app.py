import streamlit as st
import requests
import json
import pandas as pd
import plotly.express as px
from typing import Dict, List, Optional
from datetime import datetime
import os

# ページ設定
st.set_page_config(
    page_title="会計士・経理人材ジョブエージェント",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# APIベースURL（環境変数から取得、フォールバックはlocalhost）
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8001")

# セッション状態の初期化
if 'access_token' not in st.session_state:
    st.session_state.access_token = None
if 'user_info' not in st.session_state:
    st.session_state.user_info = None
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'login'

class APIClient:
    """FastAPI サーバーとの通信クライアント"""
    
    @staticmethod
    def headers():
        """認証ヘッダーを含むヘッダーを返す"""
        headers = {"Content-Type": "application/json"}
        if st.session_state.access_token:
            headers["Authorization"] = f"Bearer {st.session_state.access_token}"
        return headers
    
    @staticmethod
    def register_user(email: str, username: str, password: str, full_name: str) -> Dict:
        """ユーザー登録"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/v1/users/register",
                json={
                    "email": email,
                    "username": username,
                    "password": password,
                    "full_name": full_name,
                    "role": "job_seeker"
                }
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def login_user(email: str, password: str) -> Dict:
        """ユーザーログイン"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/v1/users/login",
                json={"email": email, "password": password}
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_current_user() -> Dict:
        """現在のユーザー情報を取得"""
        try:
            response = requests.get(
                f"{API_BASE_URL}/api/v1/users/me",
                headers=APIClient.headers()
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_jobs(skip: int = 0, limit: int = 20, **filters) -> Dict:
        """求人一覧を取得"""
        try:
            params = {"skip": skip, "limit": limit}
            params.update(filters)
            response = requests.get(
                f"{API_BASE_URL}/api/v1/jobs/",
                params=params
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def search_jobs(search_data: Dict) -> Dict:
        """求人検索"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/v1/jobs/search",
                json=search_data,
                headers=APIClient.headers()
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_recommendations() -> Dict:
        """推薦求人を取得"""
        try:
            response = requests.get(
                f"{API_BASE_URL}/api/v1/recommendations/",
                headers=APIClient.headers()
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def create_preferences(preferences: Dict) -> Dict:
        """希望条件を作成・更新"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/v1/recommendations/preferences",
                json=preferences,
                headers=APIClient.headers()
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def generate_recommendations() -> Dict:
        """AI推薦を生成"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/v1/recommendations/generate",
                headers=APIClient.headers()
            )
            return {"success": response.status_code == 200, "data": response.json()}
        except Exception as e:
            return {"success": False, "error": str(e)}

def show_login_page():
    """ログイン・登録ページ"""
    st.title("🏛️ 会計士・経理人材ジョブエージェント")
    st.markdown("### AIが最適な求人をおすすめします")
    
    tab1, tab2 = st.tabs(["ログイン", "新規登録"])
    
    with tab1:
        st.subheader("ログイン")
        with st.form("login_form"):
            email = st.text_input("メールアドレス", value="yamada@example.com")
            password = st.text_input("パスワード", type="password", value="password123")
            submit_login = st.form_submit_button("ログイン")
            
            if submit_login:
                result = APIClient.login_user(email, password)
                if result["success"]:
                    st.session_state.access_token = result["data"]["access_token"]
                    st.session_state.user_info = result["data"]["user"]
                    st.session_state.current_page = 'dashboard'
                    st.success("ログインしました！")
                    st.rerun()
                else:
                    st.error("ログインに失敗しました。メールアドレスとパスワードを確認してください。")
    
    with tab2:
        st.subheader("新規登録")
        with st.form("register_form"):
            full_name = st.text_input("氏名")
            username = st.text_input("ユーザー名")
            email = st.text_input("メールアドレス")
            password = st.text_input("パスワード", type="password")
            password_confirm = st.text_input("パスワード（確認）", type="password")
            submit_register = st.form_submit_button("登録")
            
            if submit_register:
                if password != password_confirm:
                    st.error("パスワードが一致しません。")
                elif len(password) < 8:
                    st.error("パスワードは8文字以上で入力してください。")
                else:
                    result = APIClient.register_user(email, username, password, full_name)
                    if result["success"]:
                        st.success("登録が完了しました！ログインしてください。")
                    else:
                        st.error("登録に失敗しました。入力内容を確認してください。")

def show_dashboard():
    """ダッシュボード"""
    st.title("📊 ダッシュボード")
    
    user_info = st.session_state.user_info
    st.markdown(f"**{user_info['full_name']}** さん、こんにちは！")
    
    # 統計情報を表示
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("推薦求人数", "5", "2")
    
    with col2:
        st.metric("応募済み", "2", "1")
    
    with col3:
        st.metric("閲覧済み", "12", "3")
    
    with col4:
        st.metric("マッチ率", "85%", "5%")
    
    st.markdown("---")
    
    # 最新の推薦求人
    st.subheader("🎯 あなたへのおすすめ求人")
    
    recommendations = APIClient.get_recommendations()
    if recommendations["success"] and recommendations["data"]:
        for rec in recommendations["data"][:3]:  # トップ3を表示
            job = rec["job"]
            with st.expander(f"⭐ {job['title']} - {job['company_name']} (マッチ度: {rec['relevance_score']:.0%})"):
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.write(f"**勤務地**: {job['location']}")
                    st.write(f"**雇用形態**: {job['job_type']}")
                    if job['salary_min'] and job['salary_max']:
                        st.write(f"**年収**: {job['salary_min']:.0f}万円 - {job['salary_max']:.0f}万円")
                    st.write(f"**推薦理由**: {rec['reasoning']}")
                
                with col2:
                    if st.button(f"詳細を見る", key=f"detail_{rec['id']}"):
                        st.session_state.selected_job = job
                        st.session_state.current_page = 'job_detail'
                        st.rerun()
    else:
        st.info("まだ推薦求人がありません。希望条件を設定して推薦を生成してください。")
        if st.button("推薦を生成"):
            result = APIClient.generate_recommendations()
            if result["success"]:
                st.success("推薦を生成しました！")
                st.rerun()
            else:
                st.error("推薦の生成に失敗しました。")

def show_job_search():
    """求人検索ページ"""
    st.title("🔍 求人検索")
    
    # 検索フィルター
    with st.expander("検索条件", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            job_types = st.multiselect(
                "雇用形態",
                ["full_time", "part_time", "contract", "freelance"],
                format_func=lambda x: {
                    "full_time": "正社員",
                    "part_time": "パート・アルバイト", 
                    "contract": "契約社員",
                    "freelance": "フリーランス"
                }[x]
            )
            
            industries = st.multiselect(
                "業界",
                ["audit_firm", "accounting_firm", "tax_firm", "consulting", "financial_services", "manufacturing"],
                format_func=lambda x: {
                    "audit_firm": "監査法人",
                    "accounting_firm": "会計事務所",
                    "tax_firm": "税理士事務所",
                    "consulting": "コンサルティング",
                    "financial_services": "金融サービス",
                    "manufacturing": "製造業"
                }[x]
            )
        
        with col2:
            locations = st.multiselect(
                "勤務地",
                ["東京都", "大阪府", "愛知県", "福岡県", "その他"]
            )
            
            company_sizes = st.multiselect(
                "企業規模",
                ["startup", "small", "medium", "large", "enterprise"],
                format_func=lambda x: {
                    "startup": "スタートアップ",
                    "small": "中小企業",
                    "medium": "中堅企業", 
                    "large": "大企業",
                    "enterprise": "大手企業"
                }[x]
            )
        
        with col3:
            min_salary = st.number_input("最低年収（万円）", min_value=0, step=50)
            max_salary = st.number_input("最高年収（万円）", min_value=0, step=50)
            remote_work = st.checkbox("リモートワーク可")
        
        query = st.text_input("キーワード検索", placeholder="例: 公認会計士、監査、税務")
        
        if st.button("検索", type="primary"):
            search_data = {
                "query": query if query else None,
                "job_types": job_types if job_types else None,
                "locations": locations if locations else None,
                "industries": industries if industries else None,
                "company_sizes": company_sizes if company_sizes else None,
                "min_salary": min_salary if min_salary > 0 else None,
                "max_salary": max_salary if max_salary > 0 else None,
                "remote_work": remote_work if remote_work else None
            }
            
            # Noneの値を除去
            search_data = {k: v for k, v in search_data.items() if v is not None}
            
            result = APIClient.search_jobs(search_data)
            if result["success"]:
                st.session_state.search_results = result["data"]
            else:
                st.error("検索に失敗しました。")
    
    # 検索結果表示
    if 'search_results' in st.session_state:
        st.subheader(f"検索結果 ({len(st.session_state.search_results)}件)")
        
        for job in st.session_state.search_results:
            with st.container():
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.markdown(f"### {job['title']}")
                    st.markdown(f"**{job['company_name']}**")
                    st.write(job['description'][:100] + "..." if len(job['description']) > 100 else job['description'])
                
                with col2:
                    st.write(f"📍 {job['location']}")
                    st.write(f"💼 {job['job_type']}")
                    if job['salary_min'] and job['salary_max']:
                        st.write(f"💰 {job['salary_min']:.0f}-{job['salary_max']:.0f}万円")
                    if job['remote_work']:
                        st.write("🏠 リモートワーク可")
                
                with col3:
                    if st.button("詳細", key=f"job_{job['id']}"):
                        st.session_state.selected_job = job
                        st.session_state.current_page = 'job_detail'
                        st.rerun()
                
                st.markdown("---")
    else:
        # デフォルトで全求人を表示
        result = APIClient.get_jobs()
        if result["success"]:
            st.subheader(f"全求人 ({len(result['data'])}件)")
            
            for job in result["data"]:
                with st.container():
                    col1, col2, col3 = st.columns([3, 2, 1])
                    
                    with col1:
                        st.markdown(f"### {job['title']}")
                        st.markdown(f"**{job['company_name']}**")
                        st.write(job['description'][:100] + "..." if len(job['description']) > 100 else job['description'])
                    
                    with col2:
                        st.write(f"📍 {job['location']}")
                        st.write(f"💼 {job['job_type']}")
                        if job['salary_min'] and job['salary_max']:
                            st.write(f"💰 {job['salary_min']:.0f}-{job['salary_max']:.0f}万円")
                        if job['remote_work']:
                            st.write("🏠 リモートワーク可")
                    
                    with col3:
                        if st.button("詳細", key=f"job_{job['id']}"):
                            st.session_state.selected_job = job
                            st.session_state.current_page = 'job_detail'
                            st.rerun()
                    
                    st.markdown("---")

def show_preferences():
    """希望条件設定ページ"""
    st.title("⚙️ 希望条件設定")
    
    st.markdown("### AIによる求人推薦のために、あなたの希望条件を教えてください")
    
    with st.form("preferences_form"):
        # 自然言語での希望条件
        preference_text = st.text_area(
            "希望条件を自然な文章で入力してください",
            placeholder="例: 公認会計士の資格を活かして監査法人で働きたいです。東京都内で年収600万円以上を希望します。リモートワークも可能な環境だと嬉しいです。",
            height=100
        )
        
        st.markdown("### 詳細条件（任意）")
        
        col1, col2 = st.columns(2)
        
        with col1:
            job_types = st.multiselect(
                "希望雇用形態",
                ["full_time", "part_time", "contract", "freelance"],
                format_func=lambda x: {
                    "full_time": "正社員",
                    "part_time": "パート・アルバイト",
                    "contract": "契約社員", 
                    "freelance": "フリーランス"
                }[x]
            )
            
            industries = st.multiselect(
                "希望業界",
                ["audit_firm", "accounting_firm", "tax_firm", "consulting", "financial_services", "manufacturing"],
                format_func=lambda x: {
                    "audit_firm": "監査法人",
                    "accounting_firm": "会計事務所",
                    "tax_firm": "税理士事務所",
                    "consulting": "コンサルティング",
                    "financial_services": "金融サービス",
                    "manufacturing": "製造業"
                }[x]
            )
            
            locations = st.multiselect(
                "希望勤務地",
                ["東京都", "大阪府", "愛知県", "福岡県", "その他"]
            )
        
        with col2:
            company_sizes = st.multiselect(
                "希望企業規模",
                ["startup", "small", "medium", "large", "enterprise"],
                format_func=lambda x: {
                    "startup": "スタートアップ",
                    "small": "中小企業",
                    "medium": "中堅企業",
                    "large": "大企業", 
                    "enterprise": "大手企業"
                }[x]
            )
            
            min_salary = st.number_input("希望最低年収（万円）", min_value=0, step=50)
            max_salary = st.number_input("希望最高年収（万円）", min_value=0, step=50)
            remote_work = st.checkbox("リモートワーク希望")
        
        submit_preferences = st.form_submit_button("希望条件を保存", type="primary")
        
        if submit_preferences:
            preferences_data = {
                "preference_text": preference_text,
                "preferred_job_types": job_types if job_types else None,
                "preferred_locations": locations if locations else None,
                "preferred_industries": industries if industries else None, 
                "preferred_company_sizes": company_sizes if company_sizes else None,
                "min_salary": min_salary if min_salary > 0 else None,
                "max_salary": max_salary if max_salary > 0 else None,
                "remote_work_preference": remote_work if remote_work else None
            }
            
            # Noneの値を除去
            preferences_data = {k: v for k, v in preferences_data.items() if v is not None}
            
            result = APIClient.create_preferences(preferences_data)
            if result["success"]:
                st.success("希望条件を保存しました！")
                st.balloons()
                
                # 推薦生成を提案
                if st.button("この条件でAI推薦を生成"):
                    gen_result = APIClient.generate_recommendations()
                    if gen_result["success"]:
                        st.success("AI推薦を生成しました！ダッシュボードで確認してください。")
                    else:
                        st.error("推薦生成に失敗しました。")
            else:
                st.error("希望条件の保存に失敗しました。")

def main():
    """メインアプリケーション"""
    
    # サイドバー
    with st.sidebar:
        st.image("https://via.placeholder.com/200x80/1f77b4/white?text=Job+Agent", width=200)
        
        if st.session_state.access_token:
            user_info = st.session_state.user_info
            st.markdown(f"**ようこそ、{user_info['full_name']}さん**")
            st.markdown(f"ロール: {user_info['role']}")
            
            # ナビゲーション
            st.markdown("---")
            if st.button("📊 ダッシュボード", use_container_width=True):
                st.session_state.current_page = 'dashboard'
                st.rerun()
            
            if st.button("🔍 求人検索", use_container_width=True):
                st.session_state.current_page = 'job_search'
                st.rerun()
            
            if st.button("⚙️ 希望条件設定", use_container_width=True):
                st.session_state.current_page = 'preferences'
                st.rerun()
            
            st.markdown("---")
            if st.button("ログアウト", use_container_width=True):
                st.session_state.access_token = None
                st.session_state.user_info = None
                st.session_state.current_page = 'login'
                st.rerun()
        else:
            st.markdown("### 会計士・経理人材向け")
            st.markdown("AIジョブエージェント")
            st.markdown("---")
            st.markdown("ログインしてください")
    
    # メインコンテンツ
    if not st.session_state.access_token:
        show_login_page()
    else:
        if st.session_state.current_page == 'dashboard':
            show_dashboard()
        elif st.session_state.current_page == 'job_search':
            show_job_search()
        elif st.session_state.current_page == 'preferences':
            show_preferences()

if __name__ == "__main__":
    main()

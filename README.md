# 会計士・経理人材向けAIジョブエージェント

自然言語ベースの希望条件入力から、AIが最適な求人を推薦する会計士・経理専門のジョブマッチングサービスです。

## 🌟 特徴

- 🤖 **AIベースの求人マッチング**: 自然言語処理により求職者の希望を理解
- 💼 **会計・経理特化**: 会計士、税理士、経理担当者向けの専門求人
- 🎯 **パーソナライズド推薦**: 個人のスキルと経験に基づく精度の高いマッチング
- 📊 **詳細な分析**: 求人市場の動向とスキル需要の可視化
- 🖥️ **直感的なUI**: Streamlitベースの使いやすいWebインターface

## 🛠️ 技術スタック

### バックエンド
- **API**: FastAPI (Python)
- **AI/ML**: OpenAI API, scikit-learn, transformers
- **データベース**: PostgreSQL/SQLite with SQLAlchemy
- **認証**: JWT with python-jose

### フロントエンド
- **フレームワーク**: Streamlit
- **データ可視化**: Plotly
- **HTTP通信**: requests

## 🚀 クイックスタート

### 1. リポジトリのクローン

```bash
git clone <your-repo-url>
cd accounting-job-agent
```

### 2. Python環境のセットアップ

```bash
python -m venv .venv
source .venv/bin/activate  # Windowsの場合: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. 環境変数の設定

```bash
cp .env.example .env
# .envファイルを編集して必要な設定を行う
```

### 4. データベースの初期化

```bash
alembic upgrade head
python scripts/load_sample_data.py
```

### 5. サーバーの起動

#### バックエンドAPI (ターミナル1)
```bash
PYTHONPATH=/path/to/accounting-job-agent uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

#### フロントエンド (ターミナル2)
```bash
cd frontend
streamlit run app.py --server.port 8502
```

### 6. アプリケーションにアクセス

- **フロントエンド**: http://localhost:8502
- **API ドキュメント**: http://localhost:8001/docs

## 👥 テストユーザー

デモ用のテストユーザーアカウント：

| 名前 | メールアドレス | パスワード | 職種 |
|------|-------------|----------|------|
| 山田太郎 | yamada@example.com | password123 | 公認会計士 |
| 田中花子 | tanaka@example.com | password123 | 税理士 |
| 佐藤次郎 | sato@example.com | password123 | 経理スタッフ |

## 🌐 デプロイメント

### Streamlit Cloud

1. **GitHubにプッシュ**
```bash
git add .
git commit -m "Initial commit"
git push origin main
```

2. **Streamlit Cloudでデプロイ**
   - [Streamlit Cloud](https://streamlit.io/cloud)にアクセス
   - GitHubリポジトリを選択
   - アプリパス: `frontend/app.py`
   - デプロイを実行

3. **環境変数の設定**
   - Streamlit Cloudの管理画面で環境変数を設定
   - `API_BASE_URL`: バックエンドAPIのURL

### Heroku

#### バックエンドAPI
```bash
# Herokuアプリの作成
heroku create your-api-app-name

# 環境変数の設定
heroku config:set SECRET_KEY=your-secret-key
heroku config:set OPENAI_API_KEY=your-openai-key
heroku config:set DATABASE_URL=your-database-url

# デプロイ
git subtree push --prefix=. heroku main
```

#### フロントエンド
```bash
# フロントエンド用アプリの作成
heroku create your-frontend-app-name

# 環境変数の設定
heroku config:set API_BASE_URL=https://your-api-app-name.herokuapp.com

# デプロイ
cd frontend
git init
git add .
git commit -m "Frontend deploy"
heroku git:remote -a your-frontend-app-name
git push heroku main
```

### Docker

```bash
# 全体をDockerで起動
docker-compose -f frontend/docker-compose.yml up --build

# 個別にビルド
docker build -t accounting-job-agent-api -f Dockerfile.api .
docker build -t accounting-job-agent-frontend -f frontend/Dockerfile frontend/
```

## 📚 API エンドポイント

### 認証
- `POST /api/v1/users/register` - ユーザー登録
- `POST /api/v1/users/login` - ログイン
- `GET /api/v1/users/me` - ユーザー情報取得

### 求人
- `GET /api/v1/jobs/` - 求人一覧
- `POST /api/v1/jobs/search` - 求人検索
- `GET /api/v1/jobs/{job_id}` - 求人詳細

### 推薦
- `POST /api/v1/recommendations/preferences` - 希望条件設定
- `GET /api/v1/recommendations/` - 推薦求人取得
- `POST /api/v1/recommendations/generate` - AI推薦生成

## 🔧 開発

### テストの実行

```bash
pytest
```

### データベースマイグレーション

```bash
# 新しいマイグレーションファイルの作成
alembic revision --autogenerate -m "description"

# マイグレーションの適用
alembic upgrade head
```

### コードフォーマット

```bash
# Black (コードフォーマッター)
black .

# isort (インポート整理)
isort .

# flake8 (リンター)
flake8 .
```

## 📝 プロジェクト構造

```
accounting-job-agent/
├── app/                     # FastAPI アプリケーション
│   ├── api/v1/             # API エンドポイント
│   ├── core/               # 設定・データベース・セキュリティ
│   ├── models/             # SQLAlchemy モデル
│   ├── services/           # ビジネスロジック
│   └── main.py             # FastAPI アプリケーション
├── frontend/               # Streamlit フロントエンド
│   ├── app.py              # メインアプリケーション
│   ├── requirements.txt    # フロントエンド依存関係
│   └── .streamlit/         # Streamlit 設定
├── scripts/                # ユーティリティスクリプト
├── tests/                  # テストファイル
├── alembic/                # データベースマイグレーション
├── requirements.txt        # バックエンド依存関係
└── README.md              # このファイル
```

## 🤝 コントリビューション

1. フォークしてください
2. フィーチャーブランチを作成してください (`git checkout -b feature/AmazingFeature`)
3. 変更をコミットしてください (`git commit -m 'Add some AmazingFeature'`)
4. ブランチにプッシュしてください (`git push origin feature/AmazingFeature`)
5. プルリクエストを開いてください

## 📄 ライセンス

MIT License

## 📞 お問い合わせ

プロジェクトリンク: [https://github.com/your-username/accounting-job-agent](https://github.com/your-username/accounting-job-agent)

# 会計士・経理人材向けAIジョブエージェント - Streamlitアプリ

本アプリケーションは、会計士・経理人材向けのAIジョブマッチングサービスのフロントエンドです。

## 機能

- 🔐 **ユーザー認証**: ログイン・新規登録
- 📊 **ダッシュボード**: 推薦求人の概要表示
- 🔍 **求人検索**: 詳細条件での求人検索
- ⚙️ **希望条件設定**: AI推薦のための条件設定
- 🎯 **AI推薦**: 自然言語処理による求人推薦

## ローカル起動方法

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. バックエンドAPIの起動

バックエンドのFastAPIサーバーが起動している必要があります。

```bash
cd ../
uvicorn app.main:app --reload --port 8001
```

### 3. Streamlitアプリの起動

```bash
streamlit run app.py --server.port 8502
```

## デプロイメント

### Streamlit Cloud

1. GitHubリポジトリにコードをプッシュ
2. [Streamlit Cloud](https://streamlit.io/cloud)にアクセス
3. リポジトリを選択してデプロイ

### Heroku

1. `Procfile`を作成
2. `runtime.txt`でPythonバージョンを指定
3. Herokuアプリを作成してデプロイ

## 環境変数

本番環境では以下の環境変数を設定してください：

- `API_BASE_URL`: バックエンドAPIのベースURL

## テストユーザー

デモ用のテストユーザー：

- **山田太郎**: yamada@example.com / password123
- **田中花子**: tanaka@example.com / password123  
- **佐藤次郎**: sato@example.com / password123

## 技術スタック

- **フロントエンド**: Streamlit
- **HTTP通信**: requests
- **データ可視化**: plotly
- **データ処理**: pandas

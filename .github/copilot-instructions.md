<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# Accounting Job Agent - Copilot Instructions

このプロジェクトは会計士・経理人材に特化したAIアシスト型ジョブ推薦エージェントです。

## プロジェクト概要
- **目的**: 自然言語での希望条件入力から、AIが最適な会計・経理求人を推薦
- **技術スタック**: FastAPI (Python), PostgreSQL, OpenAI API, scikit-learn
- **対象ユーザー**: 会計士、税理士、経理担当者、CFO等の財務・会計専門職

## コーディングガイドライン

### Python/FastAPI
- PEP 8に準拠したコーディングスタイル
- 型ヒント（Type Hints）を必ず使用
- Pydanticモデルでデータバリデーション
- 非同期処理（async/await）を適切に使用
- SQLAlchemyでのORM操作

### AI/機械学習
- OpenAI APIを使用した自然言語処理
- scikit-learnでの特徴量エンジニアリング
- 会計・経理業界特有の専門用語を考慮
- ユーザーの経験年数、資格、専門分野を重視したマッチング

### データベース設計
- ユーザー、求人、推薦履歴のリレーショナル設計
- 会計資格（CPA、税理士、簿記等）の管理
- 業種・職種の階層構造（上場企業、会計事務所、コンサル等）

### セキュリティ
- JWT認証の実装
- パスワードのハッシュ化
- 個人情報の適切な取り扱い

## ドメイン知識
- 会計士の主要業務：監査、税務、財務諸表作成、内部統制
- 経理職のキャリアパス：一般経理 → 主任 → 課長 → 部長 → CFO
- 重要な資格：公認会計士、税理士、簿記1級、USCPA、CIA等
- 業界分類：監査法人、会計事務所、一般企業経理、金融機関、コンサル

コードを生成する際は、これらの業界特有の知識を反映させ、実用的で高品質なソリューションを提供してください。

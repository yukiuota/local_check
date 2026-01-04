# HTMLリンクチェッカー

![GitHub](https://img.shields.io/badge/Python-3.7%2B-blue)
![Status](https://img.shields.io/badge/status-active-success)

ローカル環境のHTMLファイル内のリンクをチェックし、404エラー（存在しないリンク）を自動検出するPythonツールです。コンソール出力に加えて、見やすいHTMLレポートも自動生成します。

## 機能

- 🔍 **包括的なスキャン**: `public_html`ディレクトリ内のすべてのHTMLファイルを再帰的にスキャン
- 🎯 **多様なリンクチェック**:
  - `<a href="...">` - ハイパーリンク
  - `<img src="...">` - 画像ファイル
  - `<link href="...">` - CSS等のスタイルシート
  - `<script src="...">` - JavaScriptファイル
- 📊 **2種類の出力形式**:
  - ターミナルでのカラー表示レポート
  - モダンなデザインのHTMLレポート（`report.html`）
- 🎨 **視覚的に分かりやすい**: エラーと警告を色分けして表示
- ⚡ **スマートなフィルタリング**: 外部リンク・アンカーリンクは自動スキップ
- 🌐 **柔軟なパス対応**: 相対パス・絶対パス・URLエンコードに対応

## インストール

### 必要要件

- Python 3.7以上

### セットアップ

1. リポジトリをクローン:
```bash
git clone https://github.com/yourusername/html-link-checker.git
cd html-link-checker
```

2. 依存パッケージをインストール:
```bash
pip install -r requirements.txt
```

または個別にインストール:
```bash
pip install beautifulsoup4 colorama
```

## 使い方

### 基本的な使い方

デフォルトで`public_html`ディレクトリをチェック:

```bash
python check_links.py
```

### カスタムディレクトリを指定

```bash
python check_links.py /path/to/your/html/directory
```

### 出力ファイル

実行すると以下が生成されます:
- **ターミナル出力**: カラー表示されたチェック結果
- **report.html**: ブラウザで開ける美しいHTMLレポート

## ディレクトリ構成

```
html-link-checker/
├── check_links.py          # メインスクリプト
├── requirements.txt        # Python依存パッケージ
├── README.md              # このファイル
├── report.html            # 生成されるHTMLレポート（実行後）
└── public_html/           # HTMLファイルを配置するディレクトリ
    ├── index.html
    ├── about.html
    ├── contact.html
    ├── css/
    │   └── style.css
    └── images/
        └── logo.png
```

## サンプルの実行

サンプルHTMLファイルが含まれているので、すぐにテストできます:

```bash
python check_links.py
```

サンプルには意図的にエラーが含まれています:
- ❌ `missing.html` - 存在しないHTMLページ
- ❌ `images/missing.jpg` - 存在しない画像
- ❌ `js/main.js` - 存在しないJavaScript
- ❌ `css/extra.css` - 存在しないCSS
- ❌ `documents/terms.html` - 存在しないドキュメント

## 📊 出力例

### ターミナル出力

```
HTMLリンクチェッカー
対象ディレクトリ: /Users/username/html-link-checker/public_html

3 個のHTMLファイルを発見しました。

チェック中: index.html
  10 個のリンクを検出

チェック中: about.html
  8 個のリンクを検出

チェック中: contact.html
  6 個のリンクを検出

======================================================================
【チェック結果】
======================================================================
チェックしたHTMLファイル: 3 個
チェックしたリンク総数: 24 個

【エラー: 5 件】

1. index.html
   タグ: a[href]
   リンク: missing.html
   解決先: missing.html
   ✗ 404 - ファイルが存在しません

...

======================================================================

HTMLレポートを生成しました: /path/to/report.html
```

### HTMLレポート

実行後に生成される`report.html`をブラウザで開くと、以下の情報が視覚的に表示されます:

- 📈 統計サマリー（ファイル数、リンク数、エラー数、警告数）
- 🔴 検出されたエラーの詳細リスト
- 🟡 警告メッセージ
- ✅ 成功メッセージ（エラーがない場合）

## 検出されるエラータイプ

| タイプ | 説明 |
|--------|------|
| **404エラー** | リンク先のファイルが存在しない |
| **警告** | ディレクトリへのリンク（index.htmlなどが省略されている） |

## スキップされるリンク

以下のリンクタイプは自動的にチェックから除外されます:
- 🌐 外部リンク (`http://`, `https://`)
- ⚓ アンカーのみのリンク (`#section1`)
- ⭕ 空のリンク

## 対応しているリンク形式

| 形式 | 例 |
|------|-----|
| **相対パス** | `./about.html`, `../index.html`, `css/style.css` |
| **絶対パス** | `/index.html`, `/images/logo.png` |
| **URLエンコード** | `my%20page.html` → 自動デコード |

## 終了コード

| コード | 意味 |
|--------|------|
| `0` | ✅ エラーなし（すべてのリンクが正常） |
| `1` | ❌ エラーあり（404エラーが検出された） |

CI/CDパイプラインに組み込む際に活用できます。

## カスタマイズ

`check_links.py`を編集して、以下をカスタマイズ可能:
- チェック対象のHTMLタグ・属性の追加
- HTMLレポートのデザイン変更
- エラーレポートのフォーマット
- 追加の検証ルール実装

## トラブルシューティング

### エンコーディングエラー

HTMLファイルがUTF-8でない場合、エラーが発生する可能性があります。その場合はUTF-8に変換してください。

### モジュールが見つからない

```bash
ModuleNotFoundError: No module named 'bs4'
```

必要なパッケージをインストール:
```bash
pip install beautifulsoup4 colorama
```

### Python バージョン

Python 3.7以上が必要です。バージョン確認:
```bash
python --version
```

## ユースケース

- 📝 **静的サイトの品質チェック**: デプロイ前にリンク切れを検出
- 🔧 **継続的インテグレーション**: CI/CDパイプラインに組み込み
- 🎓 **学習・教育**: HTMLの構造とリンク管理の理解
- 🏢 **プロジェクト管理**: 大規模HTMLプロジェクトのメンテナンス


## 📝 変更履歴

### v1.0.0
- 初回リリース
- HTMLリンクチェック機能
- ターミナル出力
- HTMLレポート生成

---

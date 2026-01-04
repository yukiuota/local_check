#!/usr/bin/env python3
"""
HTMLファイルのリンクチェッカー
public_html内のHTMLファイルをスキャンし、存在しないリンク（404エラー）を検出します。
"""

import os
import sys
from pathlib import Path
from urllib.parse import urlparse, unquote
from datetime import datetime
from bs4 import BeautifulSoup
from colorama import Fore, Style, init

# Coloramaの初期化
init(autoreset=True)


class LinkChecker:
    def __init__(self, base_dir):
        self.base_dir = Path(base_dir).resolve()
        self.errors = []
        self.warnings = []
        self.checked_files = 0
        self.total_links = 0
        
    def find_html_files(self):
        """HTMLファイルを再帰的に検索"""
        return list(self.base_dir.rglob("*.html")) + list(self.base_dir.rglob("*.htm"))
    
    def is_external_link(self, url):
        """外部リンクかどうかを判定"""
        parsed = urlparse(url)
        return bool(parsed.scheme and parsed.netloc)
    
    def is_anchor_only(self, url):
        """アンカーのみのリンクかどうか"""
        return url.startswith('#')
    
    def resolve_link(self, html_file, link):
        """リンクを絶対パスに解決"""
        if self.is_external_link(link):
            return None, "external"
        
        if self.is_anchor_only(link):
            return None, "anchor"
        
        # URLエンコードされたパスをデコード
        link = unquote(link)
        
        # クエリパラメータとアンカーを除去
        link = link.split('?')[0].split('#')[0]
        
        if not link:
            return None, "empty"
        
        # 絶対パス（/から始まる）の場合
        if link.startswith('/'):
            target = self.base_dir / link.lstrip('/')
        else:
            # 相対パスの場合
            target = (html_file.parent / link).resolve()
        
        return target, "local"
    
    def check_html_file(self, html_file):
        """HTMLファイル内のリンクをチェック"""
        print(f"\n{Fore.CYAN}チェック中: {html_file.relative_to(self.base_dir)}{Style.RESET_ALL}")
        
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f, 'html.parser')
        except Exception as e:
            self.errors.append({
                'file': html_file,
                'error': f"ファイルの読み込みエラー: {e}"
            })
            return
        
        self.checked_files += 1
        file_links = 0
        
        # aタグのhref属性をチェック
        for tag in soup.find_all('a', href=True):
            file_links += 1
            self.total_links += 1
            self.check_link(html_file, tag['href'], 'a[href]')
        
        # imgタグのsrc属性をチェック
        for tag in soup.find_all('img', src=True):
            file_links += 1
            self.total_links += 1
            self.check_link(html_file, tag['src'], 'img[src]')
        
        # linkタグのhref属性をチェック（CSS等）
        for tag in soup.find_all('link', href=True):
            file_links += 1
            self.total_links += 1
            self.check_link(html_file, tag['href'], 'link[href]')
        
        # scriptタグのsrc属性をチェック
        for tag in soup.find_all('script', src=True):
            file_links += 1
            self.total_links += 1
            self.check_link(html_file, tag['src'], 'script[src]')
        
        print(f"  {file_links} 個のリンクを検出")
    
    def check_link(self, html_file, link, tag_type):
        """個別のリンクをチェック"""
        target, link_type = self.resolve_link(html_file, link)
        
        if link_type in ['external', 'anchor', 'empty']:
            # 外部リンク、アンカーのみ、空のリンクはスキップ
            return
        
        if link_type == 'local':
            if not target.exists():
                self.errors.append({
                    'file': html_file.relative_to(self.base_dir),
                    'link': link,
                    'tag': tag_type,
                    'resolved': str(target.relative_to(self.base_dir)) if self.base_dir in target.parents else str(target),
                    'type': '404 - ファイルが存在しません'
                })
            elif target.is_dir():
                # ディレクトリへのリンクは警告
                self.warnings.append({
                    'file': html_file.relative_to(self.base_dir),
                    'link': link,
                    'tag': tag_type,
                    'type': 'ディレクトリへのリンク'
                })
    
    def print_report(self):
        """チェック結果を表示"""
        print("\n" + "=" * 70)
        print(f"{Fore.CYAN}【チェック結果】{Style.RESET_ALL}")
        print("=" * 70)
        print(f"チェックしたHTMLファイル: {self.checked_files} 個")
        print(f"チェックしたリンク総数: {self.total_links} 個")
        
        if self.errors:
            print(f"\n{Fore.RED}【エラー: {len(self.errors)} 件】{Style.RESET_ALL}")
            for i, error in enumerate(self.errors, 1):
                if 'error' in error:
                    print(f"\n{i}. {error['file']}")
                    print(f"   {error['error']}")
                else:
                    print(f"\n{i}. {Fore.YELLOW}{error['file']}{Style.RESET_ALL}")
                    print(f"   タグ: {error['tag']}")
                    print(f"   リンク: {error['link']}")
                    print(f"   解決先: {error['resolved']}")
                    print(f"   {Fore.RED}✗ {error['type']}{Style.RESET_ALL}")
        
        if self.warnings:
            print(f"\n{Fore.YELLOW}【警告: {len(self.warnings)} 件】{Style.RESET_ALL}")
            for i, warning in enumerate(self.warnings, 1):
                print(f"\n{i}. {warning['file']}")
                print(f"   タグ: {warning['tag']}")
                print(f"   リンク: {warning['link']}")
                print(f"   {Fore.YELLOW}⚠ {warning['type']}{Style.RESET_ALL}")
        
        if not self.errors and not self.warnings:
            print(f"\n{Fore.GREEN}✓ すべてのリンクが正常です！{Style.RESET_ALL}")
        
        print("\n" + "=" * 70)
        
        return len(self.errors)
    
    def generate_html_report(self, output_file="report.html"):
        """HTML形式のレポートを生成"""
        html_content = f"""<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HTMLリンクチェック結果 - {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        header h1 {{
            font-size: 32px;
            margin-bottom: 10px;
        }}
        header .timestamp {{
            opacity: 0.9;
            font-size: 14px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .stat-card .number {{
            font-size: 36px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .stat-card .label {{
            color: #666;
            font-size: 14px;
        }}
        .stat-card.files .number {{ color: #3498db; }}
        .stat-card.links .number {{ color: #9b59b6; }}
        .stat-card.errors .number {{ color: #e74c3c; }}
        .stat-card.warnings .number {{ color: #f39c12; }}
        .stat-card.success .number {{ color: #2ecc71; }}
        .content {{
            padding: 30px;
        }}
        .section {{
            margin-bottom: 30px;
        }}
        .section-title {{
            font-size: 24px;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .section-title.error {{
            border-bottom-color: #e74c3c;
        }}
        .section-title.warning {{
            border-bottom-color: #f39c12;
        }}
        .section-title.success {{
            border-bottom-color: #2ecc71;
        }}
        .error-item, .warning-item {{
            background: #f8f9fa;
            border-left: 4px solid #e74c3c;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 4px;
        }}
        .warning-item {{
            border-left-color: #f39c12;
        }}
        .error-item .file-name, .warning-item .file-name {{
            font-weight: bold;
            color: #2c3e50;
            font-size: 16px;
            margin-bottom: 10px;
        }}
        .error-item .detail, .warning-item .detail {{
            margin: 5px 0;
            padding-left: 15px;
            color: #555;
        }}
        .error-item .detail .label, .warning-item .detail .label {{
            display: inline-block;
            width: 80px;
            font-weight: 600;
            color: #666;
        }}
        .error-item .detail .value {{
            color: #2c3e50;
            word-break: break-all;
        }}
        .error-item .error-type {{
            background: #e74c3c;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            display: inline-block;
            margin-top: 10px;
            font-size: 14px;
        }}
        .warning-item .warning-type {{
            background: #f39c12;
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            display: inline-block;
            margin-top: 10px;
            font-size: 14px;
        }}
        .success-message {{
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            font-size: 18px;
            font-weight: 500;
        }}
        .success-message::before {{
            content: "✓ ";
            font-size: 24px;
        }}
        footer {{
            background: #2c3e50;
            color: white;
            text-align: center;
            padding: 15px;
            font-size: 14px;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
            margin-left: 10px;
        }}
        .badge.error {{
            background: #e74c3c;
            color: white;
        }}
        .badge.warning {{
            background: #f39c12;
            color: white;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 HTMLリンクチェック結果</h1>
            <div class="timestamp">{datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}</div>
            <div class="timestamp">対象: {self.base_dir}</div>
        </header>
        
        <div class="summary">
            <div class="stat-card files">
                <div class="label">チェックしたファイル</div>
                <div class="number">{self.checked_files}</div>
            </div>
            <div class="stat-card links">
                <div class="label">チェックしたリンク</div>
                <div class="number">{self.total_links}</div>
            </div>
            <div class="stat-card errors">
                <div class="label">エラー</div>
                <div class="number">{len(self.errors)}</div>
            </div>
            <div class="stat-card warnings">
                <div class="label">警告</div>
                <div class="number">{len(self.warnings)}</div>
            </div>
        </div>
        
        <div class="content">
"""

        if self.errors:
            html_content += f"""
            <div class="section">
                <h2 class="section-title error">
                    ❌ エラー
                    <span class="badge error">{len(self.errors)} 件</span>
                </h2>
"""
            for i, error in enumerate(self.errors, 1):
                if 'error' in error:
                    html_content += f"""
                <div class="error-item">
                    <div class="file-name">{i}. {error['file']}</div>
                    <div class="detail">{error['error']}</div>
                </div>
"""
                else:
                    html_content += f"""
                <div class="error-item">
                    <div class="file-name">{i}. {error['file']}</div>
                    <div class="detail">
                        <span class="label">タグ:</span>
                        <span class="value">&lt;{error['tag']}&gt;</span>
                    </div>
                    <div class="detail">
                        <span class="label">リンク:</span>
                        <span class="value">{error['link']}</span>
                    </div>
                    <div class="detail">
                        <span class="label">解決先:</span>
                        <span class="value">{error['resolved']}</span>
                    </div>
                    <span class="error-type">✗ {error['type']}</span>
                </div>
"""
            html_content += """
            </div>
"""

        if self.warnings:
            html_content += f"""
            <div class="section">
                <h2 class="section-title warning">
                    ⚠️ 警告
                    <span class="badge warning">{len(self.warnings)} 件</span>
                </h2>
"""
            for i, warning in enumerate(self.warnings, 1):
                html_content += f"""
                <div class="warning-item">
                    <div class="file-name">{i}. {warning['file']}</div>
                    <div class="detail">
                        <span class="label">タグ:</span>
                        <span class="value">&lt;{warning['tag']}&gt;</span>
                    </div>
                    <div class="detail">
                        <span class="label">リンク:</span>
                        <span class="value">{warning['link']}</span>
                    </div>
                    <span class="warning-type">⚠ {warning['type']}</span>
                </div>
"""
            html_content += """
            </div>
"""

        if not self.errors and not self.warnings:
            html_content += """
            <div class="section">
                <div class="success-message">
                    すべてのリンクが正常です！
                </div>
            </div>
"""

        html_content += """
        </div>
        
        <footer>
            HTMLリンクチェッカー - Generated by check_links.py
        </footer>
    </div>
</body>
</html>
"""
        
        # HTMLファイルを保存
        output_path = Path(output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path.resolve()


def main():
    # デフォルトのディレクトリ
    default_dir = Path(__file__).parent / "public_html"
    
    # コマンドライン引数でディレクトリを指定可能
    if len(sys.argv) > 1:
        target_dir = Path(sys.argv[1])
    else:
        target_dir = default_dir
    
    if not target_dir.exists():
        print(f"{Fore.RED}エラー: ディレクトリが存在しません: {target_dir}{Style.RESET_ALL}")
        sys.exit(1)
    
    if not target_dir.is_dir():
        print(f"{Fore.RED}エラー: 指定されたパスはディレクトリではありません: {target_dir}{Style.RESET_ALL}")
        sys.exit(1)
    
    print(f"{Fore.CYAN}HTMLリンクチェッカー{Style.RESET_ALL}")
    print(f"対象ディレクトリ: {target_dir.resolve()}\n")
    
    checker = LinkChecker(target_dir)
    html_files = checker.find_html_files()
    
    if not html_files:
        print(f"{Fore.YELLOW}HTMLファイルが見つかりませんでした。{Style.RESET_ALL}")
        sys.exit(0)
    
    print(f"{len(html_files)} 個のHTMLファイルを発見しました。")
    
    for html_file in html_files:
        checker.check_html_file(html_file)
    
    error_count = checker.print_report()
    
    # HTMLレポートを生成
    report_path = checker.generate_html_report()
    print(f"\n{Fore.GREEN}HTMLレポートを生成しました: {report_path}{Style.RESET_ALL}")
    
    # エラーがあれば終了コード1を返す
    sys.exit(1 if error_count > 0 else 0)


if __name__ == "__main__":
    main()

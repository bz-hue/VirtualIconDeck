# Virtual Icon Deck

Windows のデスクトップ上に **9×4 グリッドのアイコンランチャー & 検索バー** を表示できる、[Rainmeter](https://www.rainmeter.net/) スキン + Web ベース設定ツール（FastAPI）のセットです。

階層フォルダ型のアイコンランチャーをデスクトップ上で手軽にカスタマイズできます。

## 主な機能

- **9×4 グリッドのアイコンデッキ**: Rainmeter 上に半透明のモダンなランチャーを表示
- **仮想フォルダ階層**: フォルダアイコンでページを切り替え（サブフォルダでは左上に `Home` / `Back` を自動配置）
- **Web 設定画面 (ConfigTool)**: ブラウザ上でドラッグ＆ドロップによる配置変更・アイコン編集が可能
- **4 種類の登録モード**:
  - **App / Shortcut**: `.exe` / `.lnk` / `.url` / `steam://` などのカスタム URI を登録（モーダルへのドラッグ＆ドロップでショートカット解析＆高解像度アイコン自動抽出に対応）
  - **Web Shortcut**: 任意の URL を登録し、既定ブラウザで開く（ワンクリックでサイトのファビコンを自動取得可能）
  - **Folder**: 作成した仮想フォルダへの移動ボタン
  - **Action**: Python スクリプトで定義したカスタムシステム操作を実行（詳細は [ADD_NEW_ACTION_GUIDE.md](ADD_NEW_ACTION_GUIDE.md) を参照）
- **クイック検索バー**: デッキ下部の検索欄から Google 検索 / Gemini / Windows PC 内検索を実行（Gemini へのプロンプト自動送信には後述のブラウザ拡張機能が必要です）

## 動作環境

- Windows 10 / 11
- [Rainmeter](https://www.rainmeter.net/)
- Python 3.10 以上（`python` および `pip` に PATH が通っていること）
- （任意）Gemini 検索ボタンからプロンプトを自動入力・送信したい場合は、Chromium 系ブラウザに [Send to Gemini](https://chromewebstore.google.com/detail/send-to-gemini/gklmoobnblcdiglifjmdilofgndghmml) 拡張機能を導入してください（公式の Web 版 Gemini 単体では `?prompt=` パラメータが自動入力されません）

## セットアップ手順

1. このリポジトリを任意のフォルダにクローンまたはダウンロードします。
   ```bash
   git clone https://github.com/bz-hue/VirtualIconDeck.git
   cd VirtualIconDeck
   ```
2. `setup.bat` をダブルクリック（またはコマンドプロンプトから実行）します。
   - Python 依存パッケージ（`requirements.txt`）のインストール
   - 初回用 `deck_config.json` の作成（既存ファイルがある場合は上書きしません）
   - `Documents\Rainmeter\Skins\VirtualIconDeck` へのスキン導入およびプロジェクトパスの自動設定
   - 初期レイアウト（`Meters.inc`）の生成
3. Rainmeter を起動し、「すべて再読み込み (Refresh All)」をクリックして `VirtualIconDeck\Main.ini` を読み込みます。

## 使い方

- **設定画面を開く**: スキン右下の歯車アイコン（⚙️）をクリックするか、`ConfigTool\run.bat` を実行するとブラウザで設定画面が開きます（ブラウザを閉じるとバックエンドサーバーは 30 秒後に自動終了します）。
- **アプリ / ショートカットの登録**:
  - 空きスロットをクリックして編集モーダルを開き、デスクトップ等の `.lnk` / `.url` ファイルをモーダル上にドラッグ＆ドロップすると、名前・パス・アイコンが自動入力されます。
  - `.exe` や `notepad.exe` などのパスを手動入力することも可能です。
- **Webページの登録**:
  - Type で **「Web Shortcut」** を選び、URL を入力します。
  - **「ファビコン取得」** ボタンを押すとサイトのファビコンを自動取得してアイコンに設定します（取得できない場合はデフォルトの Web アイコンが使用されます）。
- **配置の入れ替え**: グリッド上のアイコンをドラッグ＆ドロップで入れ替えられます。
- **保存して反映**: 画面右上の **「保存 (Save)」** ボタンを押すと `deck_config.json` が保存され、Rainmeter スキンが自動で更新されます。

## ディレクトリ構成

```text
VirtualIconDeck/
├── ConfigTool/                 # FastAPI バックエンド + Web 設定画面
│   ├── frontend/dist/          # 設定画面の HTML / CSS / JS
│   ├── main.py                 # API サーバー
│   ├── parse_shortcut.ps1      # .lnk / .url / .exe 解析 & アイコン抽出スクリプト
│   └── run.bat                 # 設定画面起動スクリプト
├── Icons/                      # デフォルトアイコン（icon_*.png）およびユーザー登録アイコン
├── RainmeterSkin/              # 配布用 Rainmeter スキン本体
│   └── VirtualIconDeck/
├── Scripts/                    # Rainmeter から呼び出される Python スクリプト
│   ├── ActionHandler.py        # アイコンクリック時の実行処理 & カスタムアクション定義
│   ├── DeckManager.py          # deck_config.json から Rainmeter の Meters.inc を生成
│   ├── SearchAction.py         # 下部検索バーの実行処理
│   └── SetupSkin.py            # Rainmeter スキン配置（UTF-16 LE 変換・パス設定）スクリプト
├── ADD_NEW_ACTION_GUIDE.md     # カスタムアクション追加ガイド
├── deck_config.example.json    # サンプル設定ファイル
├── requirements.txt            # Python 依存ライブラリ
├── setup.bat                   # 初期セットアップスクリプト
└── LICENSE                     # MIT License
```

## 環境変数によるカスタマイズ（任意）

標準の Rainmeter インストール先・ドキュメントフォルダと異なる環境では、以下の環境変数で上書きできます。

- `VIRTUAL_ICON_DECK_SKIN_DIR`: Rainmeter スキン `VirtualIconDeck` のフォルダパス
- `RAINMETER_EXE`: `Rainmeter.exe` のフルパス

## ライセンス

MIT License — 詳細は [LICENSE](LICENSE) を参照してください。

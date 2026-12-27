# 新規アクション（Action）の追加手順ガイド

Virtual Icon Deck に独自の新しいアクション（システム操作やスクリプト実行など）を追加したい場合は、以下の手順で簡単に拡張できます。

> **ヒント**: 任意の Web ページをブラウザで開くだけであれば、アクションを追加する必要はありません。ConfigTool の Type で **「Web Shortcut」** を選択し、URL を登録してください。

## 編集するファイル
`Scripts/ActionHandler.py`

このファイル 1 つを編集するだけで、Web 設定画面（ConfigTool）のプルダウンメニューにも自動的に追加されます。

---

## 追加のステップ

### 1. アクションの処理（関数）を定義する
`Scripts/ActionHandler.py` の中盤以降に、新しいアクションが実行されたときの処理を Python 関数として記述します。

```python
# 例: メモ帳を起動するアクション
def do_open_notepad():
    import subprocess
    subprocess.Popen(["notepad.exe"])
```

### 2. `ACTIONS` 辞書に登録する
同じファイル内にある `ACTIONS = { ... }` 辞書に、作成した関数を登録します。

```python
ACTIONS = {
    "mute_mic": {
        "name": "Mute Microphone",
        "icon": "icon_mic.png",
        "func": do_mute_mic
    },
    # ▼ ここから追加 ▼
    "open_notepad": {
        "name": "メモ帳を開く",       # 設定画面のプルダウンに表示される名前
        "icon": "icon_folder.png",  # 設定時に自動セットされるデフォルトアイコン画像
        "func": do_open_notepad     # 1で作った関数名を指定
    }
    # ▲ ここまで追加 ▲
}
```

- **キー名 (`"open_notepad"`)**: プログラム内部で使われる Action ID です（半角英数字推奨）。
- **`name`**: Web 設定画面のプルダウンに表示される分かりやすい名前です。
- **`icon`**: Web 設定画面でこのアクションを選んだ際に自動でセットされるデフォルトアイコン画像名です（`Icons/` フォルダ内の画像ファイル名）。
- **`func`**: 実行される関数を指定します。カッコ `()` は付けないでください。

### 3. 設定画面をリロードする
ファイルの保存後、ブラウザで開いている Web 設定画面（ConfigTool）を **再読み込み（F5）** してください。
Type を `Action` にした際の「Action ID」プルダウンに追加したアクションが自動的に表示されます。

---

## 補足：高度なアクションの書き方
Python の標準ライブラリや外部ライブラリ（`subprocess`, `os`, `webbrowser` など）を使って任意の操作を割り当てられます。

**例：PowerShell コマンドをバックグラウンドで実行する**
```python
def do_empty_trash():
    subprocess.Popen([
        "powershell", "-NoProfile", "-WindowStyle", "Hidden",
        "-Command", "Clear-RecycleBin -Force"
    ])
```

**例：複数の操作をまとめて実行する**
```python
def do_work_mode():
    import webbrowser
    webbrowser.open("https://calendar.google.com")
    subprocess.Popen(["notepad.exe"])
```

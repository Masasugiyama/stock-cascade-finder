# Stock Cascade Finder

テーマから連想サプライチェーン銘柄を抽出する FastAPI アプリです。

## 起動方法
1. `.env.example` をコピーして `.env` を作成し、`GEMINI_API_KEY` を設定
2. `pip install -r requirements.txt`
3. `python -m uvicorn server:app --reload --port 8000`
## ????CLI ??
- CLI ??: `.\.venv\Scripts\python.exe cascade_cli.py "?????EV" --json`
- ?????????API ???????: `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`
- CI: GitHub Actions?`.github/workflows/tests.yml`?? `main` push / PR ??????

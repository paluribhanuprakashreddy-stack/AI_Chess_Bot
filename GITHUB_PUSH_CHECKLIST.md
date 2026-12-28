# Final GitHub push checklist

## Before pushing

- [ ] Keep the project layout shown below; `Images/` must be beside `ChessMain.py`.
- [ ] Put all 12 required PNGs in `Images/`: `bR.png`, `bN.png`, `bB.png`, `bQ.png`, `bK.png`, `bp.png`, `wR.png`, `wN.png`, `wB.png`, `wQ.png`, `wK.png`, `wp.png`.
- [ ] Make sure you are allowed to redistribute the image files and include any required attribution.
- [ ] Add your own MP3 files to `sounds/` if you want sound effects. Missing sound files are optional.
- [ ] Install dependencies: `python -m pip install -r requirements.txt`.
- [ ] Run `python -m unittest discover -s tests -v` and confirm all tests pass.
- [ ] Run `python benchmark.py --depth 3 --repeats 3` and review the generated CSV.
- [ ] Run `python ChessMain.py` and verify that the window opens and that moves, AI response, undo, restart, and animations work.
- [ ] Manually test castling, en passant, promotion, checkmate, stalemate, and draw conditions.
- [ ] Check that the repository does not contain `.venv/`, `__pycache__/`, personal files, or unrelated large files.

## Recommended project layout

```text
Automatic-chess-bot/
├── ChessMain.py
├── ChessAI.py
├── ChessEngine.py
├── Images/
│   ├── bR.png
│   ├── bN.png
│   ├── bB.png
│   ├── bQ.png
│   ├── bK.png
│   ├── bp.png
│   ├── wR.png
│   ├── wN.png
│   ├── wB.png
│   ├── wQ.png
│   ├── wK.png
│   └── wp.png
├── sounds/
├── docs/
├── tests/
├── benchmark.py
├── benchmark_results.csv
├── requirements.txt
└── README.md
```

## Push an existing local repository

Open a terminal in the project root (the folder containing `ChessMain.py`):

```bash
git status
git remote -v
```

If `origin` already points to your GitHub repository, stage and push your changes:

```bash
git add .
git status
git diff --cached --check
git commit -m "Update chess AI project and documentation"
git push origin main
```

If your current branch is not named `main`, check it with `git branch --show-current` and either push that branch or rename it using `git branch -M main` before pushing.

## First push when this folder is not yet a Git repository

```bash
git init
git branch -M main
git remote add origin https://github.com/Gnanakousikreddy/Automatic-chess-bot.git
git add .
git status
git diff --cached --check
git commit -m "Add chess AI with alpha-beta search and benchmarks"
git push -u origin main
```

If Git says the remote already has commits that are not in your local folder, first fetch and integrate those commits (for example, `git pull --rebase origin main`) before pushing. Do not force-push unless you intentionally want to overwrite remote history.

## Later updates

```bash
git add .
git status
git diff --cached --check
git commit -m "Describe your change"
git push
```

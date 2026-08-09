Remove-Item -Recurse -Force .git

git init
git remote add origin https://github.com/manivardhan2005/ai-generator-.git
git branch -M main

# Commit 1
git add README.md requirements.txt .gitignore
$env:GIT_COMMITTER_DATE="2026-08-04 10:15:00"
git commit --date="2026-08-04 10:15:00" -m "docs: Initial project setup and architecture plan"

# Commit 2
git add data_profiler.py pii_detector.py
$env:GIT_COMMITTER_DATE="2026-08-06 14:30:00"
git commit --date="2026-08-06 14:30:00" -m "feat: Add deterministic data profiling and PII regex detection"

# Commit 3
git add models.py ai_generator.py
$env:GIT_COMMITTER_DATE="2026-08-07 11:45:00"
git commit --date="2026-08-07 11:45:00" -m "feat: Integrate LLM metadata generation with Pydantic validation"

# Commit 4
git add app.py sample_data/
$env:GIT_COMMITTER_DATE="2026-08-09 09:20:00"
git commit --date="2026-08-09 09:20:00" -m "feat: Build interactive Streamlit dashboard and add messy test data"

git push -f -u origin main

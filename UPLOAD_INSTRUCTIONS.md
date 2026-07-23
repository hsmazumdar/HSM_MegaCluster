# Upload to GitHub

Assembled package ready for https://github.com/hsmazumdar/HSM_MegaCluster

## Option A — replace repo contents (recommended)

```bat
cd /d I:\_June2026\Clustering23072026
git clone https://github.com/hsmazumdar/HSM_MegaCluster.git HSM_MegaCluster_remote
xcopy /E /I /Y HSM_MegaCluster_GitHub\* HSM_MegaCluster_remote\
cd HSM_MegaCluster_remote
git add -A
git status
git commit -m "Refresh repo for PRL reviewers: results, Python, bats, C# source"
git push
```

## Option B — zip upload via GitHub web UI

Upload `HSM_MegaCluster_GitHub.zip` (same folder as this file), or drag the contents of `HSM_MegaCluster_GitHub\` into the repo.

## Reviewer entry points

1. `README.md`
2. `PAPER_TO_CODE.md` (table → file map)
3. `CHECK_ENV.bat` → `SMOKE_TEST.bat`
4. `results\` (manuscript CSVs; no need to re-run large-N)

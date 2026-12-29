# Four pictures — candidate collection

The manifest contains 20 approved puzzles, 6 concept puzzles and 14 two-word puzzles (80 image slots). The runner collects candidate images from Commons, with credits. This does not edit or publish the game.

Run in GitHub Actions → Collect four-picture candidates, or locally from the repository root:
```powershell
python -m pip install Pillow
python tools/four/collect.py --out four_candidates
```
Open four_candidates/preview.html. Re-run to resume, or pass --only 03 14 to retry specific puzzles. Automatic candidates need human visual review. On HTTP 429 the script stops, preserving the downloaded images and manifest; rerun later. Do not upload unreviewed results as final assets.

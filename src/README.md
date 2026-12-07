# Build scripts

The app at the repo root is built from the CRT Video WIP page by these scripts.

- `build.py`: turns `wip.html` into the app. The app's name is set here, in `APP_NAME`, and nowhere else.
- `make_icons.py`: draws the icon (black body, green seven-segment "24").
- `sw.template.js`: service worker for offline use and the Android share target.
- `patches/`: numbered changes to `wip.html`. `apply_patches.py` applies any not yet listed in `patches/applied.txt`, in order, on each push.

If a deploy fails, don't use "Re-run jobs" on an older run: it builds that run's old commit, re-applies patches that are already in, and can't push its result. Start a fresh run instead (Actions > Build and deploy > Run workflow, or any push to `src/`).

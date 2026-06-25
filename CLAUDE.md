# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

SSAFY 15기 관통프로젝트 "똑디(Ddokdi)" — 시니어 대상 금융 코칭 서비스. Django REST backend in `skeleton/`, Vue 3 + TypeScript + Vite frontend in `frontend/`.

## Architecture

- **Connection**: Vite dev server proxies `^/(accounts|community|etf|portfolio|quiz|buddy|graph|recommend|finlife|commodity)/api`, `/static`, `/media` to Django at `127.0.0.1:8000` so the two act as same-origin (see `frontend/vite.config.ts`). Run both servers locally: Django on 8000, Vite on 5173.
- **DB engine switch**: `skeleton/config/settings.py` reads `DB_ENGINE` from `.env` — `sqlite` (default, local dev) or `mysql` (deploy/AWS RDS, requires `DB_NAME`/`DB_USER`/`DB_PASSWORD`/`DB_HOST`/`DB_PORT`). No code change needed to switch.
- **`skeleton/db.sqlite3` is intentionally tracked in git.** This was a deliberate decision (after one policy reversal) so multiple computers share the same local dev data without needing a shared MySQL container. Don't add it back to `.gitignore`.
- **Custom user model**: `AUTH_USER_MODEL = 'accounts.User'`, extended with `age`, `investment_experience`, `knowledge_score`, `points`, `level`, pet fields. `knowledge_score` is auto-updated by `graph.UserKnowledge.update_mastery()` whenever a quiz is answered — don't write to it directly elsewhere.
- **CSRF**: `accounts.views.api_session_check` is called on every app load and is the only endpoint that sets the `csrftoken` cookie (`@ensure_csrf_cookie`). If it's ever removed, every authenticated POST silently 403s. `CSRF_TRUSTED_ORIGINS` is hardcoded to the Vite dev ports (5173) — if Vite starts on a different port (e.g. a second `npm run dev` instance bumps to 5174), CSRF will fail until that port is added or the duplicate process is killed.
- **Quiz system**: fixed 600-question bank (`quiz.QuizQuestion`/`QuizOption`/`QuizAttempt`), loaded via `python manage.py load_quiz_data` from `DB/quiz_v1.json`. Each question's `weakness` maps to a `graph.Concept`, which drives the knowledge graph and recommendation engine. The in-progress quiz question id lives in `request.session['quiz_question_id']` and is popped immediately after grading — don't remove that `del`, or the same question can be replayed for repeated points.
- **LLM**: Upstage Solar via `MODE=UPSTAGE` env var (OpenAI fallback exists but unused). Used for content moderation, ticker resolution, quiz generation, portfolio/recommendation analysis.
- **Recommended-asset links** (`frontend/src/views/recommend/RecommendationView.vue`): LLM output is free text, matched against a keyword map (`ASSET_LINKS`) to decide which page a recommended asset links to. Unmatched text falls back to `/finlife` rather than rendering an unclickable span — keep that fallback when editing this map.

## Git workflow

Two remotes, used differently — don't conflate them:
- **`origin`** (`lab.ssafy.com`) — SSAFY course submission repo. Push directly to the personal branch (e.g. `jjun-do`), no PR needed.
- **`github`** (GitHub) — personal development repo. Use feature branches + PRs into `master`, even for solo work.

`gh` CLI is **not installed** in this environment. To open/merge PRs on `origin`, reuse the stored git credential instead of asking the user to install anything: see the `pr-without-gh` skill for the exact `git credential fill` + REST API steps.

## Commands

- Backend: `cd skeleton && python manage.py runserver` (ensure `venv` is active; deps in `requirements.txt`, includes `mysqlclient`).
- Frontend: `cd frontend && npm run dev` (Vite on 5173). Build: `npm run build` (runs `vue-tsc -b && vite build` — this is the only type-check step, there's no separate typecheck script).
- Lint: `cd skeleton && ruff check .` (config in `skeleton/pyproject.toml`, migrations excluded), `cd frontend && npm run lint` (ESLint flat config in `frontend/eslint.config.js` — stylistic Vue template rules are intentionally disabled since the existing codebase doesn't follow them; it's tuned for real bugs like unused vars, not formatting). Neither linter is wired into a hook/CI yet — run manually. No test suite exists for either side.

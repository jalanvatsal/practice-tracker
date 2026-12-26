# Neo's Lab

A personal training lab for dance practice: log what you worked on and how hard
it was from the terminal, then see how you train in a local web app.

## Setup

Requires Python 3.13+, [uv](https://docs.astral.sh/uv/) and Node 22.12+.

```sh
uv sync
cd web && npm install && npm run build
```

## Usage

Log a session as one or more `style:mode:minutes` blocks, plus how hard the
whole session felt from 1 to 10:

```sh
uv run practice-tracker log -b waving:technique:30 -b mixed:freestyle:20 --effort 7
uv run practice-tracker log -b tutting:musicality:25 -e 4 --note "knee sore"
```

| Styles | Modes |
|---|---|
| Waving, Popping, Animation, Boogaloo, Tutting, Mixed | Technique, Musicality, Freestyle |

The date is set for you. Anything logged before 4 AM counts towards the
previous day.

```sh
uv run practice-tracker history              # list recent sessions and their numbers
uv run practice-tracker edit 3 --effort 6    # correct a session
uv run practice-tracker delete 3             # asks before deleting
uv run practice-tracker start                # open Neo's Lab in your browser
```

- **Today**: your streak, this week, and which styles have gone quiet
- **Review**: session load, practice distribution, activity and every entry.
  Focus on one style to trace it through all of them.

### Try it with sample data

Put `--demo` before any command to use a separate log filled with about three
months of made-up sessions. Your own log is never touched.

```sh
uv run practice-tracker --demo start
uv run practice-tracker --demo log -b tutting:technique:30 --effort 8
```

To start the demo over with fresh dates, delete `~/.practice-tracker/demo.db`.

## Data

Sessions are stored in SQLite at `~/.practice-tracker/practice.db`. Set
`PRACTICE_TRACKER_DB` to use a different file.

- `sessions`: one row per practice, with `logged_at`, `effort` and an optional `note`
- `blocks`: the parts of a session, each with a `style`, `mode` and `minutes`

**Session load** is effort × total minutes, a simple measure of how demanding
a session was. A hard 30 minutes (9 × 30 = 270) can outweigh an easy hour
(4 × 60 = 240).

## Code

| Module | Role |
|---|---|
| `domain.py` | Styles, modes, sessions, and which day a session counts towards |
| `database.py` | SQLite schema and storage |
| `analytics.py` | Metrics, as pure functions over sessions |
| `cli.py` | The `practice-tracker` command |
| `api.py` | FastAPI endpoints for the interface |
| `server.py` | Runs the interface locally |
| `demo.py` | Sample sessions for the demo log |
| `web/` | The interface: React, TypeScript and Vite, with hand-built SVG charts |

Run the tests with `uv run pytest`. To work on the interface with live reload,
keep `practice-tracker start` running and run `npm run dev` in `web/`.

The interface is set in [D-DIN](https://www.datto.com/fonts/d-din), bundled under
the SIL Open Font License (`web/src/fonts/OFL.txt`).

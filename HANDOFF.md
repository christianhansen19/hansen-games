# Score Hub: handoff for Claude Code

## What this is

Score Hub is the Hansen family's mobile-first scorekeeping web app for game nights. Qwirkle is the first game, and there's also a general "Points game" (any game where the high score wins). **It stores nothing.** There is no game history, no stats, no saved players and no sync: everything lives in memory and is gone when the app is closed or refreshed. The user chose this on purpose (Dec 2026), after a Firebase sync was built and then dropped. Don't add storage back unless they ask.

- **Owner:** GitHub user `christianhansen19`
- **Hosting:** GitHub Pages, static files only. No build step, no backend, no dependencies.
- **Repo:** `christianhansen19/hansen-games` (renamed from `qwirkle-score`). All paths are relative, so another rename is safe, but it changes the live URL.
- **Live URL:** `https://christianhansen19.github.io/hansen-games/`

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app: HTML, CSS and one plain-JS `<script>` block. No framework, no bundler. |
| `manifest.webmanifest` | PWA manifest: name "Score Hub", standalone display, icons. |
| `apple-touch-icon.png` | 180×180 iOS home-screen icon. Square, because iOS rounds the corners. |
| `icon-192.png`, `icon-512.png` | Android / PWA icons. |
| `icon-maskable-512.png` | Maskable icon with extra padding. |
| `favicon-32.png` | Browser tab icon. |
| `logo.png` | 256px rounded version, used in the app header. |
| `sw.js` | Kill switch only. Older versions cached the app for offline use; this worker deletes those caches and unregisters itself. The page also unregisters any worker on load. Don't register a new one. |
| `tools/draw-icons.py` | Pillow script that renders all icon sizes. |
| `HANDOFF.md` | This file. |

Icon design: two dice on a zinc gradient with a faint violet glow: a dark die behind, and a white die in front whose five pips use the player palette (red, blue, amber, green, purple), plus two gold sparkles. The favicon is just the white die. The icons are drawn with Pillow: run `python3 tools/draw-icons.py .` from the repo root to regenerate every size, then bump the `?v=` suffix on every icon and manifest URL (in `index.html`, `manifest.webmanifest` and `sw.js`) and bump `CACHE` in `sw.js`. iPhones cache home-screen icons by URL, so reusing a filename keeps showing the old icon.

## First task: get it live

1. Create the repo if it doesn't exist (`gh repo create christianhansen19/hansen-games --public`).
2. Commit all files above to the root of `main`.
3. Turn on GitHub Pages from `main`, folder `/` (root):
   `gh api -X POST repos/christianhansen19/hansen-games/pages -f "source[branch]=main" -f "source[path]=/"`
4. Wait for the Pages build, then open the URL and smoke-test it (see Testing).
5. Tell the user to open the URL in **Safari** on the iPhone → Share → **Add to Home Screen**.

## Architecture (index.html)

Everything is in one `<script>` block wrapped in `{ }`. The main parts, in order:

- **`GAMES` registry.** Each game is an entry: `name`, `blurb`, `min`/`max` players, `pass` (keypad label for a zero turn), optional `label: true` (asks "What are you playing?"), optional `bonus` (`{title, desc, pts, tag}`) for an end-of-game bonus chosen in a sheet, and `art` (inline SVG). **To add a game, add an entry here.** Home and setup pick it up automatically.
- **State `S`** is a plain in-memory object: `{players: [{id, name, color}], active: {type, label?, startedAt, pids[], names[], colors[], turns: [{p, pts, at}], cur, bonus} | null, last: {[gameKey]: pids[]}}`. Nothing is written anywhere.
  - Turns store the **seat index** (`p`), not the player id. `pids[p]` maps a seat to a player.
  - On load the page deletes the keys older versions saved (`scorehub-v2`, `qwirkle-score-v1`, `scorehub-sync`, `scorehub-fb-dev`), unregisters service workers and clears Cache Storage.
  - A `beforeunload` warning fires while a game with at least one turn is open, since a refresh loses it.
- **Views:** `home` (start a game, resume the open one), `setup` (type names, tap them in turn order) and `play`. No tab bar, no settings. `render()` swaps the view's HTML in `#main`. Finishing shows the winner sheet with **Back to game** and **Rematch**; the result is not kept.
- **Events:** one delegated click listener runs `ACT[el.dataset.act](el)`. Forms use `data-form` (`addPick`, `editTurn`). The keypad has its own listener. Physical keyboard digits, Backspace and Enter work on the play screen.
- **Sheets:** one bottom sheet (`#scrim` / `#sheet`) filled by `openSheet(html, ctx)`. Destructive actions use a two-tap confirm (`armed()`).
- **Theme:** follows the phone's light/dark setting via `@media (prefers-color-scheme: dark)`. There is no manual switch, because a saved choice would be storage. `light-dark()` is avoided for older iOS.

## Game rules encoded

- **Qwirkle:** 2–4 players. Each turn's points are typed on the keypad. The Qwirkle bonus is **not** a separate button: players add it into the number themselves (the user asked for this). "Trade" scores a 0 turn. At the end, the player who went out first gets +6, or pick "Nobody" if the game stopped early.
- **Points game:** 2–8 players, optional custom name (with suggestion chips), high score wins, no end bonus. Its keypad has a **+/−** key, so negative scores work (Rummikub).
- **Turn order:** setup order. **Rematch** rotates who goes first.

## Design language (keep it consistent)

- 21st.dev / shadcn feel: zinc neutrals, 1px borders, rounded 14–26px corners, soft shadows, springy cubic-bezier transitions, a small glow in the current player's color.
- Font: Geist (Google Fonts), with system fallbacks. Numbers use tabular figures.
- Player palette (8): `#ef4444 #3b82f6 #22c55e #f59e0b #a855f7 #ec4899 #14b8a6 #f97316`.
- Thumb-first layout: the keypad sits at the bottom, with 44px+ touch targets and 16px inputs (prevents iOS zoom). Safe-area insets are respected.
- All motion turns off under `prefers-reduced-motion`.

## Known limits and good next steps

- Closing, refreshing or swiping the app away loses the game in progress. That is the intended trade-off of storing nothing.
- No offline mode: the app needs a connection to open.
- Ideas the user may want: more games in `GAMES` (Yahtzee with a category sheet, golf-style low-score-wins, which needs a `lowWins` flag).
- **Setup** preselects the last lineup used in this session. The screen stays awake during play (Wake Lock API, where supported).
- `window.__scorehub.state` exposes the in-memory state for debugging and tests.

## Testing

There is no test suite. Testing so far meant clicking through in headless Chromium (Playwright) at 390×844:

1. A Qwirkle game typed in from the setup screen, ended with the +6 bonus, then a rematch (first player rotates).
2. A points game with a negative score (+/− key).
3. After play, `localStorage`, Cache Storage and service-worker registrations are all empty.

Re-run a similar Playwright flow after changes, and check that the console shows no page errors.

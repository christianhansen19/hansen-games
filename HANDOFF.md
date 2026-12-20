# Score Hub: handoff for Claude Code

## What this is

Score Hub is the Hansen family's mobile-first scorekeeping web app for game nights. Qwirkle is the first game, and there's also a general "Points game" (any game where the high score wins). It keeps a saved player roster, saves every finished game to history, and shows stats such as win %, averages, high scores, best turn and head-to-head records. It has light, dark and auto themes, and it installs to an iPhone home screen as a standalone app.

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
| `sw.js` | Service worker: page network-first, everything else cache-first, so the installed app works offline. Bump `CACHE` when assets change. |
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

- **`GAMES` registry.** Each game is an entry: `name`, `blurb`, `min`/`max` players, `pass` (keypad label for a zero turn), optional `label: true` (asks "What are you playing?"), optional `bonus` (`{title, desc, pts, tag}`) for an end-of-game bonus chosen in a sheet, and `art` (inline SVG). **To add a game, add an entry here.** Home, setup, history filters and stats all pick it up automatically.
- **State `S`**, saved to `localStorage` under `scorehub-v2`:
  ```js
  {
    v: 2,
    players: [{id, name, color, archived?}],
    games:   [{id, type, label?, startedAt, endedAt, pids[], names[], colors[],
               turns: [{p /*seat index*/, pts, at?}], bonus: {p}|null, totals[]}],  // newest first
    active:  {type, label?, startedAt, pids[], names[], colors[], turns[], cur, bonus} | null,
    theme:   'system' | 'light' | 'dark',
    last:    { [gameTypeOrKey]: pids[] }   // last lineup, used to preselect players at setup
  }
  ```
  - Turns store the **seat index** (`p`), not the player id. `pids[p]` maps a seat to a player.
  - `names` and `colors` are snapshots, so history still renders after a player is renamed or removed. Live roster values win when the player still exists (`seatName` / `seatColor`).
  - Removing a player who has history sets `archived: true`, which hides them from pickers but keeps their stats. A player with no history is deleted outright.
  - **Migration:** on first load, `load()` imports the old single-game tracker's data from `qwirkle-score-v1`, including a game in progress. Keep this.
- **Stats** (`computeStats(filter)`): `filter` is `'all'` or a game key. The key is the game type, except points games, which use `'points:<label>'`, so Rummikub and Yahtzee track separately. **Ties count as a win for everyone tied.** Head-to-head compares totals pairwise within each game.
- **Views:** `home`, `history`, `stats`, `players` (tab bar), plus `setup` and `play` (full screen). `render()` swaps the view's HTML in `#main`. The header is rebuilt per view. The play keypad dock (`#dock`) is static HTML updated by `renderEntry()`.
- **Events:** one delegated click listener runs `ACT[el.dataset.act](el)`. Forms use `data-form` (`addPlayer`, `addPick`, `rename`). The keypad has its own listener. Physical keyboard digits, Backspace and Enter work on the play screen.
- **Sheets:** one bottom sheet (`#scrim` / `#sheet`) filled by `openSheet(html, ctx)`. Destructive actions use a two-tap confirm (`armed()`).
- **Theme:** CSS custom properties are light by default, switched to dark by `@media (prefers-color-scheme: dark)` (unless `data-mode=light`) or by `html[data-mode=dark]`. `light-dark()` was avoided so older iOS versions still get colors. With no attribute the app follows the system. A tiny inline script in `<head>` applies the saved theme before first paint. `meta[name=theme-color]` is updated to match the background. The status bar style is `default`, which suits both themes.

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

- **Data is per device and per browser.** A Safari tab and the home-screen app on the same iPhone may have **separate** storage. Settings → Backup copies or pastes JSON to move data. **Erase all** asks for the family password; only its SHA-256 hash (`ERASE_HASH`) is in the code, and input is trimmed and lowercased before hashing. To change it, replace the hash with `printf 'new password' | shasum -a 256`. Syncing across devices would need a backend (for example Supabase or Firebase) and would be the biggest upgrade.
- **Offline:** `sw.js` caches the page, icons and font after the first visit (HTTPS only, so it is off on localhost).
- Ideas the user may want: more games in `GAMES` (Yahtzee with a category sheet, Rummikub with negative scores for losing, golf-style low-score-wins). Low-score-wins needs a `lowWins` flag, which would change `top` in `computeStats`, `resultSheet`, `scoreChips` and the play board's "Lead" logic. Other ideas: CSV export, stats charts over time, per-game settings.
- **Setup** preselects the last lineup for that game, falling back to the most recent game's lineup. The screen stays awake during play (Wake Lock API, where supported).
- `window.__scorehub` exposes `state` and `computeStats` for debugging and tests.

## Testing

There is no test suite. Testing so far meant clicking through in headless Chromium (Playwright) at 390×844:

1. Migration from seeded `qwirkle-score-v1` data, which should resume the old game.
2. Two Qwirkle games with the end bonus, including rematch rotation.
3. A points game named "Rummikub", with a player added from the setup screen.
4. Totals verified against hand sums, plus the stats, player sheet and history views, in both themes.

Re-run a similar Playwright flow after changes, and check that the console shows no page errors.

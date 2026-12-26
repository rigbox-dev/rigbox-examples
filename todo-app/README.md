# todo-app — multi-app loopback + public/private visibility

[![Deploy to Rigbox](https://rigbox.dev/deploy.svg)](https://rigbox.dev/deploy?repo=rigbox-dev%2Frigbox-examples&ref=main&path=todo-app%2Frig.yaml)

A two-app to-do list. **todo-web** (Next.js, App Router) is the public SPA + API
front door; **todo-api** (Hono + `better-sqlite3`) is a private service that stores
todos in SQLite. The browser only ever talks to its own origin — todo-web reaches
todo-api **server-side over loopback**, so the API never needs a public subdomain.

## The capability this demonstrates

Multi-app **loopback service discovery** with split visibility:

- `todo-web` declares `dependsOn: [todo-api]`, so Rigbox injects
  `RIGBOX_TODO_API_URL=http://127.0.0.1:5100` into todo-web's env and boots the API
  first.
- `todo-web` is `visibility: public`; `todo-api` declares **no** visibility, so it
  stays **private** (no public subdomain, not internet-reachable).
- `todo-api` has a volume named `data` and stores todos in SQLite at
  `$DATA_DIR/todos.db`, so user-created rows survive redeploys.
- Next.js route handlers (`app/api/todos/*`) proxy the browser's same-origin
  requests to the private API over loopback. The home page is server-rendered and
  fetches the initial list over the same loopback path; the page footer shows the
  live `RIGBOX_TODO_API_URL` value so you can see the wiring.

## Deploy

```bash
cd todo-app && rig deploy
```

No env or secrets required.

## What to look at after deploy

- Open the **todo-web** public URL. Add tasks, toggle them done, delete them.
- The pill near the title reads **"todo-api connected"** — that turns green only
  because the server-side loopback fetch to the private API succeeded at render time.
- The muted note at the bottom of the card shows the injected
  `RIGBOX_TODO_API_URL=http://127.0.0.1:5100` — proof the front-end is proxying to a
  private loopback sibling, not a public API.
- The **todo-api** app has no public URL; hitting its subdomain (if any) auth-gates.
  It is only reachable from todo-web over `127.0.0.1`.
- Todos persist in SQLite at `$DATA_DIR/todos.db`
  (`/home/developer/data/todos.db`) on the `data` volume.

## A value to change

`LIST_LIMIT` (20, 50 or 100, default 50) caps how many todos the API returns.
Give another value for your workspace in `rig.yaml`, then `rig deploy`:

```yaml
workspace:
  env: { LIST_LIMIT: "20" }
```

## Stack notes

- todo-api: Hono + `@hono/node-server`, run via `tsx` (no global TypeScript). Binds
  `0.0.0.0:5100`, serves `GET /healthz`, `GET/POST /todos`,
  `POST /todos/:id/toggle`, `DELETE /todos/:id`.
- todo-web: Next.js 15 + React 19. `install: npm ci && npm run build`;
  `start: npx next start -H 0.0.0.0 -p 5101`. The Next build is memory-hungry, so
  the workspace has 2GB of memory and 2 vCPUs and todo-web's health timeout is 90s.
- Both apps ship a byte-identical copy of `design/tokens.css`; todo-web imports it
  once in `app/layout.tsx`.

Expected first deploy: a few minutes (the Next.js production build dominates).

## Persistent app releases

`rig deploy` uses app releases, the default (`--strategy incremental`). Deployment stages app files separately from your editable checkout, then briefly restarts affected services on their original ports. The workspace, SSH sessions, and unrelated files stay in place. App rollback restores a retained release, not database contents or external side effects.

The explicit `DATA_DIR=/home/developer/data` uses the declared volume. Rigbox mounts a private app subdirectory there during installation and runtime. Existing legacy data at the volume root needs a reviewed migration into that subdirectory; deployment does not move or overwrite it.

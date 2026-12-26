# Quickstart — the hello-world Rigbox app

[![Deploy to Rigbox](https://rigbox.dev/deploy.svg)](https://rigbox.dev/deploy?repo=rigbox-dev%2Frigbox-examples&ref=main&path=quickstart%2Frig.yaml)

The smallest example in the repo: a live **status page** on Node 22 + TypeScript
(Hono via `tsx`, no build step). It exists to show the *shape* of a single-app
Rigbox deploy — a process bound to `0.0.0.0:8080`, a `/healthz` the platform gates
on, and a `rig.yaml` with `install` + `start`. Copy it as your starting point.

## The capability it demonstrates

`rig.yaml` for one app: `name` / `port` / `install` / `start` / `health`.
Nothing else is required.

## Deploy

```bash
cd quickstart && rig deploy
```

No env or secrets required. Install is `npm ci` against the committed
`package-lock.json` (a handful of tiny packages — a few seconds). Health goes green
as soon as the process binds the port.

## What to look at after deploy

- The app URL — a `rb-card` status page showing the `running` pill, the **Node
  version**, **hostname**, and live **uptime**.
- `GET /healthz` — returns `200 {"status":"ok",...}`. This is the probe the platform
  uses; if it never returns 2xx the deploy is rolled back.
- `GET /tokens.css` — the shared design tokens, served straight from the app.

## Where the code comes from

`rig deploy` sends the folder you are in. To deploy from GitHub on every push,
connect the repository with the button above: see the
[GitHub guide](https://docs.rigbox.dev/guides/github).

## Persistent app releases

`rig deploy` uses app releases, the default (`--strategy incremental`). Deployment stages app files separately from your editable checkout, then briefly restarts affected services on their original ports. The workspace, SSH sessions, and unrelated files stay in place. App rollback restores a retained release, not database contents or external side effects.

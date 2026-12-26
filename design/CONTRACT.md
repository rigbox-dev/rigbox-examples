# Build contract for the Rigbox examples

This is the technical contract every example in this repo follows so it deploys
reliably on a Rigbox `base` VM and looks like part of one family. Read this
alongside `STYLE.md` (visual rules) and `tokens.css` (the design tokens).

## Runtime environment (Rigbox `base` image, Debian 12)

Preinstalled: `python3.11` + `pip`, `node22` + `npm`, `sqlite3`, `build-essential`,
`git`, `rsync`. **NOT preinstalled:** Ruby (install it in the app's `install:`),
global TypeScript (use a local devDependency + `npx`).

PEP 668 is in effect → Python installs **must** use
`pip install --break-system-packages`. Node installs use `npm ci` (or `npm install`
when there's no lockfile). Ruby: `sudo apt-get install -y ruby-full` then `gem`/
`bundle`.

The `install:` block runs once per deploy from the app's synced directory. The
`start:` command runs as the long-lived process under systemd. Build steps
(`npm run build`, `bundle install`, `pip install`, Django `migrate`) go in
`install:`, not `start:`.

## The health contract (non-negotiable — the platform gates on it)

1. The process **must bind `0.0.0.0:<port>`** (never `127.0.0.1` / `localhost`),
   where `<port>` matches the `port:` in rig.yaml.
2. It **must serve `GET /healthz` → 2xx** quickly. Set `health.path: /healthz` and a
   generous `health.timeout` (30s for fast apps; 60s to 90s if `install:` is heavy
   like a Next.js or Rails build). If health never goes green the deploy is marked
   failed and rolled back.

## Persistence (survives redeploys)

The synced app directory is **wiped and re-rsynced on every deploy** — never store
data there. Durable state belongs on a volume. Give the app its own under
`volumes:`, or use `RIGBOX_APP_DATA_DIR` for app releases. SQLite DBs, uploaded
files, logs → under `$DATA_DIR`. Create the dir at startup (`mkdir -p`) since it
may not exist on a fresh workspace.

## rig.yaml — one app

```yaml
name: my-app
port: 8080
install: ./scripts/setup.sh
start: python3 server.py       # binds 0.0.0.0:8080
health: { path: /healthz, timeout: 30s }
volumes:
  data: { path: /home/developer/data, size: 1GB }
env:
  DATA_DIR: /home/developer/data
```

## rig.yaml — several apps

```yaml
name: my-project
workspace:
  cpu: 1
  memory: 1GB
  disk: 3GB
apps:
  api:
    path: ./api
    port: 5100
    install: npm ci
    start: npm start
    health: { path: /healthz, timeout: 30s }
    volumes:
      data: { path: /home/developer/data, size: 1GB }
    env:
      DATA_DIR: /home/developer/data
  web:
    path: ./web
    port: 5101
    install: npm ci
    start: npm start
    dependsOn: [api]          # gives web RIGBOX_API_URL=http://127.0.0.1:5100
    visibility: public        # only the front door is public; api stays private
    health: { path: /healthz, timeout: 60s }
```

`dependsOn: [api]` makes Rigbox inject `RIGBOX_API_URL` (UPPER_SNAKE of the sibling
app name) into the dependent's env, pointing at the sibling over loopback. Boot
order follows the dependency graph.

## Deployment strategy

`rig deploy` makes app releases. An example whose installer changes the system is deployed with `rig deploy --strategy image`, and its README says so. The strategy is never in `rig.yaml`.

App-release install/build scripts execute in a managed release directory under an unprivileged app identity. They cannot use sudo, edit `/etc`, install global system packages, or assume write access to the developer's home. Python uses release-local virtual environments; Node dependencies use local `node_modules`. Declare source-dependent `build` separately from `install`.

Services run under their managed identity. `RIGBOX_APP_DATA_DIR` names persistent app data outside the release. Use `executables` to export named CLI commands from release-relative files; Rigbox owns the launcher registration and preserves the SSH user's invoking directory and arguments. Do not install custom symlinks in `/usr/local/bin` from repository scripts.

Image examples keep their reviewed installer contract and root-filesystem replacement consent. Keep `--strategy image` in the README until global installation assumptions have been migrated and tested, and list the example in `scripts/validate_deployments.py` once it no longer needs it. Both paths run repository scripts inside isolated guests, never on the control-plane host.

App releases preserve workspace identity and SSH sessions. Activation briefly restarts affected services; app rollback restores code/configuration, not databases or external state. Blue-green and workspace promotion are separate advanced operations.

## Resources

A workspace has 1 vCPU, 1GB of memory and 3GB of disk unless `workspace:` says
`cpu:`, `memory:` or `disk:`. Raise them only when a build needs it (a Next.js
build: 2GB of memory).

## Visibility

Absent → **private** (gateway auth-gates every request; a private app health-checks
fine and returns 302→login for anonymous browsers — that's expected). `public` →
open to the world. `{ emails: [...] }` → owner + allow-list. Declare it in rig.yaml
(not via `rig app share`) so redeploys keep it.

## Variables that someone picks

A value picked from a known set (theme, mode, algorithm) describes itself under
`env:`. `rig validate` and `rig deploy` refuse a value that doesn't fit.

```yaml
env:
  BUILD_FLAVOR:
    title: Theme
    description: Visual theme for the site.
    enum: [classic, aurora]
    default: classic
  CONTACT_EMAIL: { title: Contact email, format: email, default: ops@example.com }
  RATE_LIMIT: { title: Requests per minute, type: integer, minimum: 1, default: 60 }
  SLUG: { title: Slug, pattern: "^[a-z0-9-]{3,32}$", default: my-site }
```

Give each a `default`: a deploy can't ask for a missing one yet. The app always gets
text (`60`, `true`). To change a value in your workspace, write it under
`workspace.env`.

## Secrets

- `secrets: [API_KEY]` — a name whose value comes from your shell or a `.env` file
  when you deploy. Never write the value in the file.
- `{ name: API_KEY, required: true }` — a deploy without a value is refused.
- `generate: true` isn't available yet, so examples ask for a value you make, with
  `openssl rand -hex 32` for instance.

## Design integration per stack

- **TypeScript / Node**: serve `tokens.css` as a static file (or inline its contents
  in a `<style>`). Keep a copy of the file in the app dir at build time.
- **Next.js (React/TS)**: copy `tokens.css` into the app and import it once in the
  root layout (`app/layout.tsx`) as a global stylesheet.
- **FastAPI / Flask / Django**: copy `tokens.css` into the app's static dir and
  `<link rel="stylesheet">` it from the HTML template.
- **Rails**: copy `tokens.css` into `app/assets/stylesheets/` (or `public/`) and
  link it from the layout.

In all cases the copy must be **identical** to `design/tokens.css`. Use the page
skeleton + `rb-*` classes from STYLE.md.

## README per example

Each example's `README.md`: one-paragraph "what this is", the **single capability**
it demonstrates, `cd <dir> && rig deploy`, what to look at after deploy (the URL /
the pill / the value to change), and any required env (e.g. `export WEBHOOK_HMAC_KEY=…`
before deploy). Keep it tight.

### Optional immutable dependency outputs

An app-release example can declare `dependencyOutputs: [node_modules]` alongside `dependencyInputs` and `install`. The declared folders remain read-only and are shared by releases with matching installation inputs. Keep runtime data outside them. It can't go with `build`; the folders must not overlap one another, source files, or dependency inputs. Keep enough disk space and inodes for distinct dependency versions, not just a single cached installation.

## Validate changes

Run `python3 scripts/validate_deployments.py` from the repository root (requires
PyYAML). It checks every `rig.yaml`'s shell syntax, the strategy in its README,
dependency inputs, and managed CLI entrypoints. Incremental examples must not use
sudo or system pip installs. This check supplements the Rigbox importer and live
health/redeployment tests; it does not execute installers or provision workspaces.

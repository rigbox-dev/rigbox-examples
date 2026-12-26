# Hermes Agent — Rigbox example

[![Deploy to Rigbox](https://rigbox.dev/deploy.svg)](https://rigbox.dev/deploy?repo=rigbox-dev%2Frigbox-examples&ref=main&path=catalog-apps%2Fservice%2Fhermes-agent%2Frig.yaml)

Runs [Hermes Agent](https://github.com/NousResearch/hermes-agent) on Rigbox —
NousResearch's self-improving AI agent fronted by a web dashboard, with a
separate multi-platform messaging gateway (Telegram, Discord, Slack, WhatsApp,
Signal) you can enable per platform from the same workspace.

## The single capability: one dashboard, six chat platforms

The distinctive thing here isn't "another chat UI." Hermes ships **two pieces
that coexist in one VM**:

- The **dashboard** — a Vite SPA + FastAPI backend (this is what `port: 9119`
  exposes through the rigbox subdomain). You manage models, prompts, and
  conversations here.
- The **messaging gateway** — a separate user-bus systemd unit
  (`hermes-gateway.service`) that bridges the same agent to Telegram / Discord
  / Slack / WhatsApp / Signal. Give it a bot token as a secret, SSH
  in once to run `hermes gateway enable <platform> && systemctl --user enable
  --now hermes-gateway.service`, and the agent is reachable from that chat
  network too.

The dashboard speaks to whichever LLM you point it at — including the **Rigbox
managed AI proxy** (no key required, billed to workspace credits) via
`ai: { managed: true }` in `rig.yaml`. Hermes reads the proxy-injected
`OPENROUTER_API_KEY` / `OPENAI_API_KEY` natively, so no code wiring is needed.

## The upstream installer, frozen once

The upstream installer is heavy — uv, Python 3.11, Node 22, Playwright, and a
Vite SPA build — so `install:` runs it once and the result is frozen into the
image. The SPA bundle is pre-built here on purpose: `hermes dashboard` would
otherwise run `npm ci && npm run build` lazily on the first request and blow
the readiness probe.

```yaml
install: |
  set -euo pipefail
  export HERMES_HOME=/home/developer/.hermes
  HERMES_COMMIT=f6b17351a42839d24880a2e8f7f609cc2d1a0140
  curl -fsSL "https://raw.githubusercontent.com/NousResearch/hermes-agent/${HERMES_COMMIT}/scripts/install.sh" \
    | bash -s -- --skip-setup --commit "$HERMES_COMMIT" --force-commit
  …                                       # npm ci && npm run build → hermes_cli/web_dist/
  …                                       # trim install-only caches, ensure ~/.local/bin/hermes
```

No Dockerfile — `install:` is the same script a plain deploy would run on the
VM (as `developer`, exactly the user the upstream installer expects);
`--strategy image` is what makes `rig deploy` freeze its result. It's
idempotent: the SPA build is skipped when `web_dist/index.html` is already
there, and the launcher shim is only rewritten when the installer truncated it.

## Reproducible deploy + the hybrid model

- **First `rig deploy --strategy image`**: boots a throwaway builder VM from the `base` image,
  runs `install:` inside it (multi-minute — uv, Node 22, Playwright, the Vite
  build), snapshots the rootfs as a content-addressed image, boots the
  workspace from it.
- **Later `rig deploy --strategy image`**: if the build inputs (`install:` script, base image)
  are unchanged, it **reuses the cached image** — no re-install, fast.

> This install (uv-managed CPython, a Node 22 toolchain, and the SPA build tree)
> outgrows the 3GB default even after the cache trim. The builder takes its disk
> from `workspace.disk`, which is `6GB` here; see the repo
> README.

## Deploy

```bash
cd hermes-agent
export CRED_DASHBOARD_PASSWORD='choose-a-password'
export CRED_DASHBOARD_SESSION_SECRET="$(openssl rand -hex 32)"
rig deploy --strategy image
```

Open the dashboard at the app's private Rigbox subdomain, then sign in with
`admin` (or the `DASHBOARD_USERNAME` you give) and the password you exported.
Keep both values, in `.env.local` for example: the same
`CRED_DASHBOARD_SESSION_SECRET` keeps login sessions valid across redeploys.

To bring up Telegram:
export `TELEGRAM_BOT_TOKEN` and deploy again,
SSH in once and run `hermes gateway enable telegram && systemctl --user enable
--now hermes-gateway.service`.

## Notes

- **Pinned upstream.** The installer and checkout use the `HERMES_COMMIT` in
  `rig.yaml`. Update that pin together with the dashboard startup contract.

- **Persistence.** Hermes' session state, encryption material, and `.env`
  live under `$HERMES_HOME=/home/developer/.hermes`. Code-only redeploys
  preserve them, but re-imaging replaces the root filesystem.
  Back up this directory before an image deployment if it contains data you
  need to retain.
- **Dashboard authentication.** `start.sh` hashes the password at
  startup and configures Hermes' supported username/password provider. The
  app remains private behind Rigbox authentication as well.
- **Health probe**: `GET /api/status` is the only endpoint that doesn't require
  a session token, so it's what the readiness probe hits.
- **Browser automation.** `install:` trims `~/.cache/ms-playwright` along with
  the other installer caches (it's a build cache, not a runtime dependency of
  the dashboard); Hermes re-fetches a browser on demand if you use a tool that
  needs one.

## Deployment strategy

Deploy this example with `rig deploy --strategy image`, because its installer changes system packages, global executable paths, or shared tool configuration. The badge review shows image replacement and requires permission before replacing an existing workspace root filesystem. It is not an incremental app release. Use a dedicated workspace and back up root-filesystem development files; persistent volumes are retained. Migrating this installer to app-local releases remains separate work.

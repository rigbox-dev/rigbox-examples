# OpenClaw Gateway — Rigbox example

[![Deploy to Rigbox](https://rigbox.dev/deploy.svg)](https://rigbox.dev/deploy?repo=rigbox-dev%2Frigbox-examples&ref=main&path=catalog-apps%2Fservice%2Fopenclaw-gateway%2Frig.yaml)

Runs [OpenClaw](https://www.npmjs.com/package/openclaw)'s gateway on Rigbox —
the **WebSocket control plane** that the Clawd browser dashboard talks to.
This isn't a user-facing chat app; it's the relay your browser UI connects to
in order to drive a remote agent.

## The single capability: a token-auth wss:// gateway backed by managed AI

The distinctive thing here is the **runtime config synthesis** in
`gateway.js`. OpenClaw normally expects a hand-written `openclaw.json` and an
`auth-profiles.json` on disk; for ephemeral VMs that's painful. `start.sh` runs
`gateway.js` first and generates both at every boot:

- **Managed mode** (default): `AI_PROXY_URL` is injected by `ai: { managed:
  true }`. The wrapper writes a `rigbox-openrouter` provider entry pointed at
  the proxy's `/v1` endpoint with the `managed-by-rigbox` placeholder key, and
  OpenClaw routes every conversation through it.
- **BYO mode**: set `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` / `OPENAI_API_KEY`
  with `rig app env set --app openclaw-gateway` and the wrapper writes that key into the
  auth-profile instead.

The `CRED_GATEWAY_TOKEN` secret is a token you choose. The dashboard sends it to
authenticate the `wss://` handshake.

## The install, frozen once

Only one thing is heavy here — the global npm install of OpenClaw — so that's
what gets frozen:

```yaml
install: |
  set -euo pipefail
  OPENCLAW_VERSION=2026.4.29
  npm config set prefix "$HOME/.npm-global"
  export PATH="$HOME/.npm-global/bin:$PATH"
  export NODE_ENV=production
  npm install -g --no-fund --no-audit --omit=dev "openclaw@${OPENCLAW_VERSION}"
  openclaw --version >/dev/null
```

No Dockerfile — `install:` is the same script a plain deploy would run on the
VM (as `developer`, into a user-writable npm prefix so root is never required);
`--strategy image` is what makes `rig deploy` freeze its result.

## Reproducible deploy + the hybrid model

The deploy is **hybrid**, and the split matters for this app: the image carries
the OpenClaw runtime, while `start.sh` and `gateway.js` — the per-boot config
synthesis — **rsync in with the app**, so you can iterate on the wrapper without
rebuilding anything.

- **First `rig deploy --strategy image`**: boots a throwaway builder VM from the `base` image,
  runs `install:` inside it (`npm install -g openclaw`), snapshots the rootfs
  as a content-addressed image, boots the workspace from it.
- **Later `rig deploy --strategy image`**: if the build inputs (`install:` script, base image)
  are unchanged, it **reuses the cached image** — no re-install, fast. Bump
  `OPENCLAW_VERSION` in `install:` to upgrade.

## Deploy

```bash
cd openclaw-gateway
export CRED_GATEWAY_TOKEN="$(openssl rand -hex 32)"
echo "$CRED_GATEWAY_TOKEN"   # copy this into the Clawd UI
rig deploy --strategy image
```

Then point the Clawd browser dashboard at the gateway's Rigbox subdomain with
that token. With managed AI on, your conversations go through workspace
credits — no per-provider key required.

## Notes

- **WebSocket, not HTTP.** No health probe is wired here; the rigbox subdomain
  routes WebSocket upgrades to 18789 once the systemd unit is up.
- **Trust boundary** is the rigbox subdomain layer + the gateway token. The
  Control UI's device-pairing flow is bypassed
  (`dangerouslyDisableDeviceAuth`) because device pairing isn't workable for
  ephemeral VMs — token auth is the only guard.
- **Persistence**: OpenClaw's runtime state lives under `~/.openclaw`. The
  `openclaw.json` / `auth-profiles.json` are regenerated on every boot, so
  changing a variable + redeploying picks up the new config immediately.

## Deployment strategy

Deploy this example with `rig deploy --strategy image`, because its installer changes system packages, global executable paths, or shared tool configuration. The badge review shows image replacement and requires permission before replacing an existing workspace root filesystem. It is not an incremental app release. Use a dedicated workspace and back up root-filesystem development files; persistent volumes are retained. Migrating this installer to app-local releases remains separate work.

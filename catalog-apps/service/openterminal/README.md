# Open Terminal — Rigbox example

[![Deploy to Rigbox](https://rigbox.dev/deploy.svg)](https://rigbox.dev/deploy?repo=rigbox-dev%2Frigbox-examples&ref=main&path=catalog-apps%2Fservice%2Fopenterminal%2Frig.yaml)

[Open Terminal](https://pypi.org/project/open-terminal/) is a sandboxed REST API
for running shell commands and managing files inside a Linux workspace — built
for AI agents and remote tooling that need a safe `/execute` endpoint instead of
raw SSH. This example runs the upstream Python package on Rigbox unchanged.

## The single capability: run Open Terminal from a frozen image with an API key

This isn't a toy app we wrote — it's a real off-the-shelf product running on
the platform. What it demonstrates is an **image deploy plus
a required secret**: `install:` pip-installs `open-terminal` into a
venv at `/opt/openterminal` once, frozen into the reproducible image, and
`rig.yaml` names the API key, whose value you give when you deploy:

```yaml
install: |
  set -euo pipefail
  sudo python3 -m venv /opt/openterminal
  sudo /opt/openterminal/bin/pip install --no-cache-dir open-terminal
  sudo ln -sf /opt/openterminal/bin/open-terminal /usr/local/bin/open-terminal
secrets:
  - name: CRED_API_KEY
    required: true
```

No Dockerfile — `install:` is the same script a plain deploy would run on the
VM; `--strategy image` is what makes `rig deploy` freeze its result. Later
deploys with an unchanged `install:` script + base image reuse the cached
image and only rsync `start.sh`.

On boot, `start.sh` writes `$CRED_API_KEY` into `~/.config/open-terminal/config.toml`
and exec's `open-terminal run`. Save the key: you need it on every `Authorization: Bearer …`
request and on the next deploy.

## Using it

```bash
# Run a shell command inside the sandbox
curl -X POST "https://<subdomain>.rigbox.dev/execute" \
  -H "Authorization: Bearer $CRED_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"command": "echo hello && whoami"}'

# Write a file
curl -X POST "https://<subdomain>.rigbox.dev/files/write" \
  -H "Authorization: Bearer $CRED_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"path": "/home/developer/hello.py", "content": "print(\"hi\")"}'
```

The `OPENTERMINAL_WORKING_DIRECTORY` variable (default `/home/developer`) clamps
the path the API can read/write.

## Deploy

```bash
cd openterminal
export CRED_API_KEY="$(openssl rand -hex 32)"
rig deploy --strategy image
```

## Deployment strategy

Deploy this example with `rig deploy --strategy image`, because its installer changes system packages, global executable paths, or shared tool configuration. The badge review shows image replacement and requires permission before replacing an existing workspace root filesystem. It is not an incremental app release. Use a dedicated workspace and back up root-filesystem development files; persistent volumes are retained. Migrating this installer to app-local releases remains separate work.

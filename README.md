# Rigbox examples

| Example | Shows |
|---|---|
| [quickstart](./quickstart/) | one web app |
| [markdown-notes](./markdown-notes/) | data on a volume |
| [ai-chat](./ai-chat/) | AI with a budget and no key |
| [todo-app](./todo-app/) | a web app that calls a private API |
| [url-shortener](./url-shortener/) | variables that say what they take |
| [staging-and-production](./staging-and-production/) | two environments, with a variable and a secret |
| [workspace-to-production](./workspace-to-production/) | develop in a workspace, then deploy |
| [local-tunnel](./local-tunnel/) | share a service on your computer |

[Install the CLI](https://docs.rigbox.dev/guides/install-cli), then run one:

```bash
rig login
git clone https://github.com/rigbox-dev/rigbox-examples
cd rigbox-examples/quickstart
rig deploy -e staging
```

Environments aren't open to every account yet. If the answer is `403 FEATURE_OFF`, `rig deploy` runs the quickstart
in a workspace instead.

Remove it with `rig environment rm -e staging`. Every key of `rig.yaml` is in the
[reference](https://docs.rigbox.dev/reference/rig-yaml).

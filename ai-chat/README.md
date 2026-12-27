# ai-chat

An app that calls an AI model through Rigbox, with no key to hold and a budget of $2 a month.

```bash
cd ai-chat
rig deploy -e staging
```

Open the URL it prints and ask something. `MODEL` in `rig.yaml` also takes `openai/gpt-4o` and
`anthropic/claude-sonnet-5.6`.

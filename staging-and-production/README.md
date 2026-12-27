# staging-and-production

One app in two environments, each with its own greeting and its own secret.

```bash
cd staging-and-production
openssl rand -hex 32 | rig secret set --name API_KEY -e staging
openssl rand -hex 32 | rig secret set --name API_KEY -e production
rig deploy -e staging
rig deploy -e production
```

Open both URLs: the greeting and the key's fingerprint differ.

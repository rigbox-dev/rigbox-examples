# workspace-to-production

Develop in a workspace, then deploy the same apps to staging and production. Apps in a workspace are
for development only.

```bash
cd workspace-to-production
rig deploy                 # into a workspace: change the code and run it again
git commit -am "My change"
rig deploy -e staging      # an environment runs what you committed
rig deploy -e production
```

Open the URL of `web` in each: the page says where it runs.

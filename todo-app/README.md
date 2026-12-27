# todo-app

A web app that calls a private API. `dependsOn` starts the API first and gives the web app its address;
the API keeps the to-dos on a volume.

```bash
cd todo-app
rig deploy -e staging
```

Open the URL of `todo-web` and add a to-do. Deploy again: it is still there. `todo-web` is public, so
anyone with the URL can change the list.

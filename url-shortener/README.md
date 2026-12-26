# url-shortener — Python · Django

[![Deploy to Rigbox](https://rigbox.dev/deploy.svg)](https://rigbox.dev/deploy?repo=rigbox-dev%2Frigbox-examples&ref=main&path=url-shortener%2Frig.yaml)

A tiny link shortener: paste a long URL, get a short code, follow `/<code>` for a
302 redirect that bumps a click counter. Built on Django + gunicorn with the link
table in SQLite.

## The capability it demonstrates

**Variables that describe the value they take.** One of each kind, as `rig.yaml`
writes it:

| Variable | How it is described | Notes |
|---|---|---|
| `DJANGO_SETTINGS_MODULE` | a plain value | the same everywhere |
| `DEFAULT_REDIRECT_URL` | `format: uri` | where unknown codes redirect |
| `SITE_NAME` | `pattern: "^[A-Za-z0-9 ]{2,32}$"` | shown in the header |
| `MAX_LINKS` | `type: integer`, `minimum: 0` | |
| `REQUIRE_HTTPS` | `type: boolean` | rejects `http://` targets when on |
| `ID_STRATEGY` | `enum: [random, sequential]` | 6 characters, or 0001… |
| `ADMIN_EMAIL` | `format: email` | |
| `WELCOME_MESSAGE` | text with a default | intro copy shown above the form |

`ADMIN_TOKEN` is a secret: `rig.yaml` has its name and never its value.
`SITE_NAME`, `WELCOME_MESSAGE`, `REQUIRE_HTTPS`, `ID_STRATEGY` and `MAX_LINKS`
show in the UI, so you can see a change take effect.

## Deploy

```bash
cd url-shortener && rig deploy
```

No required env — every variable has a default, and the app runs without `ADMIN_TOKEN`.

Expected build time: ~30–60s (pip install of Django + gunicorn + whitenoise,
then `migrate` + `collectstatic`).

## What to look at after deploy

- The app URL: a shorten form, the configured `SITE_NAME` in the header, the
  `WELCOME_MESSAGE`, and pills showing `REQUIRE_HTTPS` / `ID_STRATEGY` /
  `<count> / MAX_LINKS`.
- Create a link, then click the `rb-mono` short code — it 302-redirects and the
  click count increments on the list.
- Change a value in `rig.yaml`, run `rig deploy`, and watch the UI change:
  ```yaml
  workspace:
    env:
      SITE_NAME: My Links
      ID_STRATEGY: sequential
      REQUIRE_HTTPS: "true"
  ```

## Values that don't fit are refused

`rig validate` and `rig deploy` check each value against its description before
the app is touched. Each of these under `workspace.env` is refused:

```yaml
workspace:
  env:
    ADMIN_EMAIL: not-an-email        # not an email address
    DEFAULT_REDIRECT_URL: ftp://x    # not an http or https address
    SITE_NAME: "!!"                  # doesn't match the pattern
    MAX_LINKS: lots                  # not a whole number
```

## Persistence

The SQLite DB lives at `$RIGBOX_APP_DATA_DIR/db.sqlite3`, outside the release
directory, so **created links survive redeploys**. `start.sh` runs migrations
before starting the service; app rollback does not undo database migrations.

## Notes

- Binds `0.0.0.0:5100` via gunicorn; `GET /healthz` returns 200.
- `ALLOWED_HOSTS=['*']`, `DEBUG=False` — it runs behind the Rigbox gateway.
- Static `tokens.css` is served by WhiteNoise at `/static/shortener/tokens.css`.

## Persistent app releases

`rig deploy` uses app releases, the default (`--strategy incremental`). Deployment stages app files separately from your editable checkout, then briefly restarts affected services on their original ports. The workspace, SSH sessions, and unrelated files stay in place. App rollback restores a retained release, not database contents or external side effects.

Persistent application data now uses `RIGBOX_APP_DATA_DIR`, managed separately from release files. Existing data at `/home/developer/data` requires an explicit migration; it is not automatically moved or overwritten.

`start.sh` applies Django migrations before starting Gunicorn. Review schema compatibility before deployment or rollback; code rollback does not reverse migrations.

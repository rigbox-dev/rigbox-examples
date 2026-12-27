# local-tunnel

Share a service on your own computer at an HTTPS address. It deploys nothing.

```bash
cd local-tunnel
python3 server.py &
rig tunnel --port 3000
```

Open the URL it prints and sign in. Only you can, until you
[share it](https://docs.rigbox.dev/guides/local-tunnels). Ctrl-C stops the tunnel.

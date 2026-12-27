# url-shortener

An app whose variables say what they take: text with a pattern, a number, one of a list, true or false,
and an address. A value that does not fit is refused before the deploy starts.

```bash
cd url-shortener
rig deploy -e staging
rig variable set ID_STRATEGY=sequential -e staging
```

Open the URL it prints and shorten a link. Deploy again: the link is still there, on the volume.

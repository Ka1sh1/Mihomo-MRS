# Personal Mihomo / Stash rule sets

Edit `rules/direct.yaml` and `rules/proxy.yaml`. GitHub Actions validates every
classical rule with Mihomo, then copies the exact YAML into `publish/`.
Invalid or empty payloads block publication; there is no fallback on failure.

Consumers use `behavior: classical` and `format: yaml`. Despite the repository
name, these mixed-type lists cannot be converted to MRS: MRS supports only
`domain` and `ipcidr` behavior.

Local check (Python 3, PyYAML and Mihomo required):

```sh
python3 tools/validate.py
```

Use `--publish` only to refresh the generated files after all sources pass.
After the workflow succeeds, refresh `my-direct` / `my-proxy` in the client.

References checked 2026-10-25:
[Mihomo rule providers](https://wiki.metacubex.one/en/config/rule-providers/),
[Stash rule sets](https://stash.wiki/en/rules/rule-set).

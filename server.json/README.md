# server.json copies

Each file here is a copy of the server's entry in the
[official MCP Registry](https://registry.modelcontextprotocol.io), taken on
2026-11-12 and last refreshed on 2026-12-28 (Neumann and Krobot). The registry,
and the manifest each server serves itself, are the sources of truth. These
copies can fall behind them.

| Server | Registry name | Version | Published to the registry | Manifest served by the server |
| --- | --- | --- | --- | --- |
| Neumann | `io.github.Kromatic-Innovation/neumann` | 0.2.140 | 2026-12-22 | https://neumann.kromatic.com/server.json |
| Krobot | `io.github.Kromatic-Innovation/krobot` | 2.3 | 2026-12-22 | https://api.kromatic.com/server.json |

Source commits (in the servers' own repositories, which are private):
Neumann generates its manifest at runtime and has no committed file, so the
registry version above identifies it. Krobot also generates its manifest at
runtime.

The copies match the registry records exactly.

To read the current entry yourself:

```sh
curl -s "https://registry.modelcontextprotocol.io/v0/servers/io.github.Kromatic-Innovation%2Fneumann/versions/latest"
```

# server.json copies

Each file here is a copy of the server's entry in the
[official MCP Registry](https://registry.modelcontextprotocol.io), taken on
2026-11-12 and refreshed on 2026-12-07 and 2026-12-14 (Neumann). The registry, and the manifest each server serves itself, are the
sources of truth. These copies can fall behind them.

| Server | Registry name | Version | Published to the registry | Manifest served by the server |
| --- | --- | --- | --- | --- |
| Neumann | `io.github.Kromatic-Innovation/neumann` | 0.2.137 | 2026-12-07 | https://neumann.kromatic.com/server.json |
| Krobot | `io.github.Kromatic-Innovation/krobot` | 2.2 | 2026-11-06 | https://api.kromatic.com/server.json |

Source commits (in the servers' own repositories, which are private):
Neumann generates its manifest at runtime and has no committed file, so the
registry version above identifies it. Krobot also generates its manifest at
runtime.

The copies match the registry records exactly. Krobot's tool descriptions
still mention Fermi until Krobot publishes its next registry version.

To read the current entry yourself:

```sh
curl -s "https://registry.modelcontextprotocol.io/v0/servers/io.github.Kromatic-Innovation%2Fneumann/versions/latest"
```

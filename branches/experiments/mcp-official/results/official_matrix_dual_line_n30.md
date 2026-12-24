# Official MCP Reference Matrix (7 servers x 2 lines x 30 cold starts)

- Scope: official `modelcontextprotocol/servers` reference servers only; local stdio.
- Not a vulnerability scan; excludes community servers and extensions.

## 1.x

- Node: `22.23.5`

| server | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| everything | 30/30 | yes | 0 | 30/30 | 13 | 2004 | 366 | `b9136ee65067aba5` |
| filesystem | 30/30 | yes | 0 | 30/30 | 14 | 0 | 380 | `a6932e5fcd524b64` |
| memory | 30/30 | yes | 0 | 30/30 | 9 | 0 | 360 | `052bdf215e7c72cf` |
| sequentialthinking | 30/30 | yes | 0 | 30/30 | 1 | 0 | 303 | `ae51c64678ab9035` |
| fetch | 30/30 | yes | 0 | 30/30 | 1 | 0 | 1157 | `3718416a33acf37c` |
| git | 30/30 | yes | 0 | 30/30 | 12 | 0 | 1099 | `92a4b85b27e96d5b` |
| time | 30/30 | yes | 0 | 30/30 | 2 | 0 | 899 | `5ab0b456de14606e` |

Totals: 210/210 runs OK; 7/7 digest stable; 0 order warnings; 210/210 smoke OK.

## 2.x

- Node: `24.22.2`

| server | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| everything | 30/30 | yes | 0 | 30/30 | 16 | 3537 | 409 | `8116edea249eaf81` |
| filesystem | 30/30 | yes | 0 | 30/30 | 14 | 0 | 369 | `8df523dd768c9643` |
| memory | 30/30 | yes | 0 | 30/30 | 9 | 0 | 351 | `a1e818f037a946f1` |
| sequentialthinking | 30/30 | yes | 0 | 30/30 | 1 | 0 | 294 | `99e4afc5ae52802a` |
| fetch | 30/30 | yes | 0 | 30/30 | 1 | 0 | 1136 | `3718416a33acf37c` |
| git | 30/30 | yes | 0 | 30/30 | 12 | 0 | 1090 | `92a4b85b27e96d5b` |
| time | 30/30 | yes | 0 | 30/30 | 2 | 0 | 901 | `5ab0b456de14606e` |

Totals: 210/210 runs OK; 7/7 digest stable; 0 order warnings; 210/210 smoke OK.

## Combined

Totals: 420/420 runs OK; 14/14 server-lines digest stable; 0 order warnings; 420/420 smoke OK.

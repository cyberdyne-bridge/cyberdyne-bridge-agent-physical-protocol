# Official MCP Reference Matrix (7 servers x 2 lines x 100 cold starts)

- Scope: official `modelcontextprotocol/servers` reference servers only; local stdio.
- Not a vulnerability scan; excludes community servers and extensions.

## 1.x

- Node: `22.23.5`

| server | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| everything | 100/100 | yes | 0 | 100/100 | 13 | 2004 | 529 | `b9136ee65067aba5` |
| filesystem | 100/100 | yes | 0 | 100/100 | 14 | 0 | 589 | `a6932e5fcd524b64` |
| memory | 100/100 | yes | 0 | 100/100 | 9 | 0 | 536 | `052bdf215e7c72cf` |
| sequentialthinking | 100/100 | yes | 0 | 100/100 | 1 | 0 | 482 | `ae51c64678ab9035` |
| fetch | 100/100 | yes | 0 | 100/100 | 1 | 0 | 1151 | `3718416a33acf37c` |
| git | 100/100 | yes | 0 | 100/100 | 12 | 0 | 1018 | `92a4b85b27e96d5b` |
| time | 100/100 | yes | 0 | 100/100 | 2 | 0 | 952 | `5ab0b456de14606e` |

Totals: 700/700 runs OK; 7/7 digest stable; 0 order warnings; 700/700 smoke OK.

## 2.x

- Node: `24.22.2`

| server | runs | digest stable | order warnings | smoke | tools | instructions | p50 ms | digest |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| everything | 100/100 | yes | 0 | 100/100 | 16 | 3537 | 573 | `8116edea249eaf81` |
| filesystem | 100/100 | yes | 0 | 100/100 | 14 | 0 | 541 | `8df523dd768c9643` |
| memory | 100/100 | yes | 0 | 100/100 | 9 | 0 | 495 | `a1e818f037a946f1` |
| sequentialthinking | 100/100 | yes | 0 | 100/100 | 1 | 0 | 444 | `99e4afc5ae52802a` |
| fetch | 100/100 | yes | 0 | 100/100 | 1 | 0 | 1154 | `3718416a33acf37c` |
| git | 100/100 | yes | 0 | 100/100 | 12 | 0 | 1016 | `92a4b85b27e96d5b` |
| time | 100/100 | yes | 0 | 100/100 | 2 | 0 | 952 | `5ab0b456de14606e` |

Totals: 700/700 runs OK; 7/7 digest stable; 0 order warnings; 700/700 smoke OK.

## Combined

Totals: 1400/1400 runs OK; 14/14 server-lines digest stable; 0 order warnings; 1400/1400 smoke OK.

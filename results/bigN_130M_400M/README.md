# 130M and 400M points (HSM 2 Mar 2026 C# build, chunked loader)

Copies of the single runs at N = 1.3e8 and 4e8 (C = 100, seed 0, deterministic init, 32 threads reported),
run 1 Dec 2026 on an i9-14900K / 63.7 GB desktop. Same files as
`experiments_V30/Step8_BigN_Office/largestN/` (identical copies, gathered here for quick access).

| N | t_clustering (s) | peak WS (GB) | GB per 1e6 | size CV | min/max over N/C | outside +-5% | empty |
|---|---|---|---|---|---|---|---|
| 130,000,000 | 2136.462 | 15.079 | 0.116 | 0.0566 | 0.8185 / 1.1242 | 34 | 0 |
| 400,000,000 | 6678.980 | 45.794 | 0.1145 | 0.1289 | 0.5671 / 1.2788 | 66 | 0 |

Points: uniform [0,1000]^2, numpy default_rng(20261201) (not stored; regenerate with `largestN.py`).
Balance degrades at 4e8; the cause has not been tested. Each size was run once.

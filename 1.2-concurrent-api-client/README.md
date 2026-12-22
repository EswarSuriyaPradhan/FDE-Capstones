# 1.2 Concurrent API Client

Asks how many mock API calls to make, calls them sequentially, then concurrently with `asyncio`, and compares run times.

## Run
```
python client.py
```
No dependencies (standard library only, Python 3.9+).

## Sample output
```
Calls: 50
Sequential: 50.07s
Concurrent: 5.01s
Speedup:    10.0x faster
All calls succeeded; concurrent run is faster.
```

## Why it works
- `mock_api_call` uses `await asyncio.sleep(1)`, which yields to the event loop while "waiting on the network".
- Sequential: each `await` finishes before the next call starts, so total is about N x 1s.
- Concurrent: `asyncio.gather` schedules all coroutines as tasks at once. Their waits overlap, so total is about 1s.
- This is concurrency (overlapping I/O waits on one thread), not parallelism (multiple CPUs). It helps with I/O-bound work like LLM/API calls, not CPU-bound work.

## Knobs
- `N` = number of endpoints (set to 50 for the Build exercise).
- `LATENCY` = simulated delay per call.

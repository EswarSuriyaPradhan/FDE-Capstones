import asyncio
import time

LATENCY = 1.0   # simulated network delay per call, in seconds


async def mock_api_call(endpoint_id: int) -> dict:
    """Simulate an API call: wait for 'network', then return a response."""
    await asyncio.sleep(LATENCY)
    return {"endpoint": endpoint_id, "status": 200}


async def run_sequential(n: int) -> list[dict]:
    """One call at a time: total time is roughly n * LATENCY."""
    results = []
    for i in range(n):
        results.append(await mock_api_call(i))
    return results


async def run_concurrent(n: int) -> list[dict]:
    """All calls in flight together: total time is roughly LATENCY."""
    return await asyncio.gather(*(mock_api_call(i) for i in range(n)))


async def main() -> None:
    n = int(input("How many API calls? "))
    if n < 1:
        raise SystemExit("Please enter a number >= 1")

    start = time.perf_counter()
    seq_results = await run_sequential(n)
    seq_time = time.perf_counter() - start

    start = time.perf_counter()
    con_results = await run_concurrent(n)
    con_time = time.perf_counter() - start

    # Capstone checks
    assert len(seq_results) == n and all(r["status"] == 200 for r in seq_results)
    assert len(con_results) == n and all(r["status"] == 200 for r in con_results)
    assert con_time < seq_time

    print(f"Calls: {n}")
    print(f"Sequential: {seq_time:.2f}s")
    print(f"Concurrent: {con_time:.2f}s")
    print(f"Speedup:    {seq_time / con_time:.1f}x faster")
    print("All calls succeeded; concurrent run is faster.")


if __name__ == "__main__":
    asyncio.run(main())

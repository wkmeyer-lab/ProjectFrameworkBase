import os
import time
from concurrent.futures import ProcessPoolExecutor


def fibonacci(n):
    """Computes Fibonacci recursively to generate heavy CPU load."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


def run_fibonacci_worker(duration_seconds):
    """Repeatedly computes fibonacci(32) until time expires."""
    end_time = time.time() + duration_seconds
    runs = 0
    while time.time() < end_time:
        fibonacci(32)
        runs += 1
    return runs


if __name__ == "__main__":
    target_duration = 30

    # Auto-detect CPUs allocated by Slurm (--cpus-per-task)
    num_cpus = int(
        os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count() or 1)
    )

    print(f"=== Starting Fibonacci Test on {num_cpus} Core(s) ===")
    start_time = time.time()

    # Distribute load across allocated CPU cores to show ~100% per-core usage in logs
    with ProcessPoolExecutor(max_workers=num_cpus) as executor:
        futures = [
            executor.submit(run_fibonacci_worker, target_duration)
            for _ in range(num_cpus)
        ]
        total_runs = sum(f.result() for f in futures)

    elapsed = time.time() - start_time
    print(f"=== Completed in {elapsed:.2f}s ({total_runs} total iterations) ===")

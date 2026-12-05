import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def fibonacci(n):
    """Computes Fibonacci recursively to generate heavy CPU load."""
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


def run_fibonacci_worker(worker_id, duration_seconds, output_dir, job_id):
    """Repeatedly computes fibonacci(32) until time expires and logs each run."""
    end_time = time.time() + duration_seconds
    runs = 0

    # Each worker writes to its own file to prevent parallel write collisions
    out_file = Path(output_dir) / f"fib_{job_id}_worker_{worker_id}.txt"

    with open(out_file, "w", buffering=1) as f:
        while time.time() < end_time:
            result = fibonacci(32)
            runs += 1
            f.write(
                f"job={job_id} | worker={worker_id} | run={runs} | "
                f"fib(32)={result} | ts={time.time():.4f}\n"
            )

    return runs


if __name__ == "__main__":
    target_duration = 30

    # Auto-detect CPUs allocated by Slurm (--cpus-per-task)
    num_cpus = int(
        os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count() or 1)
    )
    job_id = os.environ.get("SLURM_JOB_ID", "local")

    # Resolve ../../Output/ relative to the script's location and create if missing
    script_dir = Path(__file__).resolve().parent
    output_dir = (script_dir / "../../Output").resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== Starting Fibonacci Test on {num_cpus} Core(s) ===")
    print(f"Writing worker outputs to: {output_dir}")
    start_time = time.time()

    # Distribute load across allocated CPU cores to show ~100% per-core usage in logs
    with ProcessPoolExecutor(max_workers=num_cpus) as executor:
        futures = [
            executor.submit(
                run_fibonacci_worker, worker_id, target_duration, output_dir, job_id
            )
            for worker_id in range(num_cpus)
        ]
        total_runs = sum(f.result() for f in futures)

    elapsed = time.time() - start_time
    print(f"=== Completed in {elapsed:.2f}s ({total_runs} total iterations) ===")

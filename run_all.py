"""Run the full Tokenomics pipeline: API analysis -> Subscription analysis -> Interactive Dashboard."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_step(script: str) -> None:
    print(f"\n>>> Running {script} ...")
    subprocess.run([sys.executable, str(ROOT / script)], check=True)


def main() -> None:
    run_step("analyze.py")
    run_step("analyze_subscriptions.py")
    run_step("build_dashboard.py")
    print("\nAll Tokenomics outputs and interactive dashboard rebuilt successfully.")


if __name__ == "__main__":
    main()

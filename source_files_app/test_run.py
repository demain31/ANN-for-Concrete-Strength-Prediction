
import sys
import subprocess
from pathlib import Path


def main():

    # Application directory
    APP_DIR = Path(__file__).resolve().parent

    # Source directory
    SRC_DIR = APP_DIR / "src"

    # Add source directory to Python's module search path
    sys.path.insert(0, str(SRC_DIR))

    from concrete_strength import config

    print("Python interpreter:", sys.executable, flush=True)
    print("Application directory:", APP_DIR, flush=True)
    print("Repository root:", config.ROOT, flush=True)
    print("Source directory:", SRC_DIR, flush=True)

    print("\nStarting pytest...\n", flush=True)

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-c",
            str(APP_DIR / "pyproject.toml"),
            "-v",
            "-s"
        ],
        cwd=str(APP_DIR),
        capture_output=True,
        text=True,
        errors="replace"
    )

    # Display pytest standard output
    print("\n========== PYTEST OUTPUT ==========\n")
    print(result.stdout)

    # Display pytest errors and warnings
    if result.stderr:
        print("\n========== PYTEST ERRORS ==========\n")
        print(result.stderr)

    print("\n========== TEST SUMMARY ==========")
    print("Exit code:", result.returncode)

    if result.returncode == 0:
        print("Pytest execution completed successfully.")
    elif result.returncode == 1:
        print("Some tests failed.")
    elif result.returncode == 2:
        print("Pytest execution was interrupted.")
    elif result.returncode == 3:
        print("Internal pytest error.")
    elif result.returncode == 4:
        print("Pytest configuration error.")
    elif result.returncode == 5:
        print("No tests were collected.")

    print("==================================", flush=True)


if __name__ == "__main__":
    main()

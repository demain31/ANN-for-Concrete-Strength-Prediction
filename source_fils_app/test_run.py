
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

    print("\nStarting pytest...", flush=True)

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
        text=True
    )

    print("\nPytest finished.")
    print("Exit code:", result.returncode)


if __name__ == "__main__":
    main()

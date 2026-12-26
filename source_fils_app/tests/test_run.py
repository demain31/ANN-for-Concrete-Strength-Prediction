
import sys
import subprocess
from pathlib import Path

# source_fils_app directory
APP_DIR = Path(__file__).resolve().parents[1]

# Directory containing the concrete_strength package
SRC_DIR = APP_DIR / "src"

# Add the source directory to Python's module search path
sys.path.insert(0, str(SRC_DIR))

# Import the configuration after setting the module search path
from concrete_strength import config

print("Python interpreter:", sys.executable)
print("Application directory:", APP_DIR)
print("Repository root:", config.ROOT)
print("Source directory:", SRC_DIR)

# Run pytest from the directory containing pyproject.toml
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


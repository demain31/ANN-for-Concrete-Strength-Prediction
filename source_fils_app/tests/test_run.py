import sys
import subprocess
from pathlib import Path
import os
from concrete_strength import config

print(os.getcwd())
print(os.listdir())

project_dir = Path(config.ROOT)

print("Interpréteur Python :", sys.executable)
print("Répertoire du projet :", project_dir)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "-v", "-s"],  #"--collect-only",
    cwd=project_dir,
    text=True
)

result = subprocess.run(
    [sys.executable, "-m", "pytest", "-v"],
    #[sys.executable, "-m", "pytest", "--collect-only", "-v"],
    cwd=str(project_dir),
    capture_output=True,
    text=True
)

print("Code retour :", result.returncode)
print("Sortie :")
print(result.stdout)
print("Erreurs :")
print(result.stderr)

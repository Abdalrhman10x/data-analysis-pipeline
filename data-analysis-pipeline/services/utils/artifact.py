"""
Author: Abdalrhman Morida
Email: abdalrhman30x@gmail.com
GitHub: https://github.com/Abdalrhman10x
------
Utility to create artifact folders and manage files.
"""
from pathlib import Path
from datetime import datetime

def create_artifact_folder(artifacts_root: str = "artifacts", subfolders=None, data_path: str = None):
    if subfolders is None:
        subfolders = ["data", "figures", "models", "reports", "logs"]

    timestamp = datetime.now().strftime("%Y-%m-%d_%Hh-%Mm")
    folder_name = f"artifact_{timestamp}"
    output_path = Path(artifacts_root) / folder_name
    output_path.mkdir(parents=True, exist_ok=True)

    for subfolder in subfolders:
        (output_path / subfolder).mkdir(parents=True, exist_ok=True)

    metadata = {
        "timestamp": timestamp,
        "data_path": data_path,
        "status": "running",
        "steps": {},
        "key_insights": []
    }

    return output_path, metadata
"""Start the project's MCP server in the private Python environment."""

import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "state"))
    env_dir = base / "PriyaYadavPublishing" / "venv"
    python = env_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.is_file():
        sys.exit("Install the private Python environment described in docs/creator-mcp.md.")
    server = Path(__file__).resolve().parents[1] / "scripts" / "creator_mcp.py"
    sys.exit(subprocess.call([str(python), "-B", str(server)]))

import subprocess
import sys
from pathlib import Path


def test_readme_exists():
    readme = Path(__file__).resolve().parent.parent / "README.md"
    assert readme.exists()
    assert "ADS-B" in readme.read_text()

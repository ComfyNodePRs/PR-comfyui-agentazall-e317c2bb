"""Root conftest — set up sys.path for test imports."""
import sys
from pathlib import Path

# Add nodes/ and src/ to sys.path so tests can import node classes directly
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))

# Prevent pytest from treating root __init__.py as the package root
collect_ignore = ["__init__.py"]

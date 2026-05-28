import os
from pathlib import Path
from backend.core.logger import logger

def validate_safe_path(target_path: str, base_allowed_dir: str = None) -> bool:
    """
    Dosya yollarının güvenli olup olmadığını doğrular (Path Traversal vb. engeller).
    """
    if not target_path:
        return False

    normalized_path = os.path.normpath(target_path)
    
    # Block directory traversal
    if ".." in normalized_path.split(os.path.sep):
        logger.warning(f"Path Traversal girişimi engellendi: {target_path}")
        return False
        
    return True

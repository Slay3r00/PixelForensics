import subprocess
import json
import os
from typing import Dict, Any

def extract_metadata(path: str) -> Dict[str, Any]:
    """
    Extracts metadata using ExifTool for exact formatting.
    Returns dict with 'all_tags' containing flattened 'Group:Tag' keys.
    """
    meta = {
        "all_tags": {},
    }
    
    if not os.path.exists(path):
        return meta

    try:
        cmd = ["exiftool", "-json", "-G", path]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        
        if data and isinstance(data, list):
            # Exiftool returns a list of objects (one per file)
            tags = data[0]
            for key, val in tags.items():
                if key in ["SourceFile", "ExifTool:ExifToolVersion"]:
                    continue
                
                meta["all_tags"][key] = str(val)
                
    except FileNotFoundError:
        meta["all_tags"]["Error"] = "ExifTool not found in PATH"
    except Exception as e:
        meta["all_tags"]["Error"] = f"ExifTool failed: {str(e)}"

    return meta

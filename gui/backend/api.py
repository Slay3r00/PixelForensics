"""
FastAPI Backend for PixelForensics GUI.
Wraps the ImageForensicsTool to provide HTTP endpoints.
"""

import sys
import os
import base64
from io import BytesIO
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from image_forensics.utils.core import ImageForensicsTool


app = FastAPI(
    title="PixelForensics API",
    description="AI-Assisted Image Infringement Detection API",
    version="1.0.0"
)

# CORS for Electron renderer
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisRequest(BaseModel):
    """Request model for image analysis."""
    image1_path: str
    image2_path: str
    tolerance: float = 0.05
    enable_ai: bool = False
    show_diff: bool = False


class AnalysisResponse(BaseModel):
    """Response model for analysis results."""
    confidence_score: float
    conclusion: str
    notes: list[str]
    hashes: dict
    ai: Optional[dict]
    pixel_metrics: dict
    features: dict
    metadata: dict
    diff_image_base64: Optional[str] = None


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "PixelForensics API"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_images(request: AnalysisRequest):
    """
    Perform forensic analysis on two images.
    Returns a comprehensive forensic report.
    """
    import numpy as np
    
    def convert_numpy_types(obj):
        """Recursively convert numpy types to native Python types and handle bytes."""
        if isinstance(obj, dict):
            # Convert both keys and values
            new_dict = {}
            for k, v in obj.items():
                # Convert key if it's bytes
                if isinstance(k, bytes):
                    try:
                        k = k.decode('utf-8')
                    except Exception:
                        k = str(k)
                new_dict[k] = convert_numpy_types(v)
            return new_dict
        elif isinstance(obj, list):
            return [convert_numpy_types(v) for v in obj]
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, (bytes, bytearray)):
            try:
                return obj.decode('utf-8')
            except Exception:
                return f"<bytes: {len(obj)}>"
        else:
            return obj
    
    # Validate file paths
    if not os.path.isfile(request.image1_path):
        raise HTTPException(status_code=400, detail=f"Image 1 not found: {request.image1_path}")
    if not os.path.isfile(request.image2_path):
        raise HTTPException(status_code=400, detail=f"Image 2 not found: {request.image2_path}")
    
    try:
        # Initialize tool and run analysis
        tool = ImageForensicsTool(
            tolerance=request.tolerance,
            use_ai=request.enable_ai
        )
        report = tool.run_analysis(request.image1_path, request.image2_path)
        
        # Build response
        response_data = {
            "confidence_score": report.confidence_score,
            "conclusion": report.conclusion,
            "notes": report.notes,
            "hashes": report.hashes,
            "ai": report.ai,
            "pixel_metrics": {
                k: v for k, v in report.pixel_metrics.items() 
                if k != 'diff_map'  # Exclude raw numpy array
            },
            "features": report.features,
            "metadata": report.metadata,
            "diff_image_base64": None
        }
        
        # Convert numpy types to native Python types
        response_data = convert_numpy_types(response_data)
        
        # Convert diff map to base64 if requested
        if request.show_diff and 'diff_map' in report.pixel_metrics:
            from PIL import Image
            diff_img = Image.fromarray(report.pixel_metrics['diff_map'], 'RGB')
            buffer = BytesIO()
            diff_img.save(buffer, format='PNG')
            response_data["diff_image_base64"] = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return AnalysisResponse(**response_data)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def main():
    """Run the FastAPI server."""
    uvicorn.run(
        "gui.backend.api:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )


if __name__ == "__main__":
    main()

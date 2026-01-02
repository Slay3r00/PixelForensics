from dataclasses import dataclass
from typing import Dict, Any, List

@dataclass
class ForensicsReport:
    """Dataclass to hold analysis results."""
    hashes: Dict[str, Any]
    ai: Dict[str, Any]
    pixel_metrics: Dict[str, Any]
    features: Dict[str, Any]
    metadata: Dict[str, Any]
    confidence_score: float
    conclusion: str
    notes: List[str]

from PIL import Image
from typing import Dict, Any
import torch
import torch.nn.functional as F
from transformers import CLIPProcessor, CLIPModel

# Lazy loading global model to avoid import lag if layer not used
_MODEL = None
_PROCESSOR = None

def _load_model():
    global _MODEL, _PROCESSOR
    if _MODEL is None:
        model_id = "openai/clip-vit-base-patch32"
        # Use GPU if available, else CPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading CLIP model on: {device.upper()}")
        _MODEL = CLIPModel.from_pretrained(model_id).to(device)
        _PROCESSOR = CLIPProcessor.from_pretrained(model_id)
    return _MODEL, _PROCESSOR

def analyze_semantic(img1: Image.Image, img2: Image.Image) -> Dict[str, Any]:
    """
    Compute CLIP embeddings and Cosine Similarity.
    """
    try:
        model, processor = _load_model()
        device = model.device
        
        # Prepare inputs and move to device
        inputs1 = processor(images=img1, return_tensors="pt").to(device)
        inputs2 = processor(images=img2, return_tensors="pt").to(device)
        
        with torch.no_grad():
            emb1 = model.get_image_features(**inputs1)
            emb2 = model.get_image_features(**inputs2)
            
            # Compute cosine similarity
            # Embeddings are not normalized by default in get_image_features? 
            # Actually CLIP models usually output unnormalized. F.cosine_similarity handles it.
            score = F.cosine_similarity(emb1, emb2).item()
            
            # Get embedding as bytes (float32 -> bytes)
            emb1_bytes = emb1.cpu().numpy().tobytes()
            emb2_bytes = emb2.cpu().numpy().tobytes()
            
        # Thresholds
        # > 0.90 is extremely high (Duplicate)
        # > 0.80 is high (Derivative/Same Content)
        # > 0.75 is moderate (Similar Concept)
        is_match = score > 0.80
        
        return {
            "similarity_score": score,
            "model": "openai/clip-vit-base-patch32",
            "is_match": is_match,
            "emb1_bytes": emb1_bytes,
            "emb2_bytes": emb2_bytes
        }
    except Exception as e:
        return {
            "error": str(e),
            "similarity_score": 0.0,
            "is_match": False
        }

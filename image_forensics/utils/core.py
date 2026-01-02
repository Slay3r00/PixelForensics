from PIL import Image
from typing import Tuple, Dict, Any, List
import sys

from .models import ForensicsReport
from ..layers import hashes, visual, metadata, ai
from .database import ForensicsDB
import os
import io

class ImageForensicsTool:
    """
    AI-Assisted Image Infringement Detection Tool.
    Implements a 4-layer forensic analysis pipeline.
    """
    
    def __init__(self, tolerance: float = 0.05, use_ai: bool = False, db_path="data/forensics.db"):
        self.tolerance = tolerance
        self.use_ai = use_ai
        self.db = ForensicsDB(db_path)

    def load_images(self, path1: str, path2: str) -> Dict[str, Image.Image]:
        """
        Load images and prepare variations (Original, Resized).
        Returns Dict with keys: img1, img2, img1_rgb, img2_resized
        """
        try:
            i1 = Image.open(path1)
            i2 = Image.open(path2)
            
            # Ensure RGB
            i1_rgb = i1.convert("RGB")
            i2_rgb = i2.convert("RGB")
            
            if i1_rgb.size != i2_rgb.size:
                i2_res = i2_rgb.resize(i1_rgb.size, Image.Resampling.LANCZOS)
            else:
                i2_res = i2_rgb
            
            return {
                "img1": i1,
                "img2": i2,
                "img1_rgb": i1_rgb,
                "img2_resized": i2_res
            }
        except Exception as e:
            print(f"Error loading images: {e}")
            sys.exit(1)

    def calculate_confidence(self, results: Dict[str, Any]) -> Tuple[float, str, List[str]]:
        """Weighted Confidence Scoring Logic."""
        score = 0.0
        max_score = 0.0
        notes = []
        
        # Updated Weighting for 4 Layers + Metadata
        W_HASH = 20
        W_PIXEL = 20
        W_FEAT = 20
        W_AI = 30
        W_META = 10
        
        # 1. Hashes (Layer 1)
        hash_res = results['hashes']
        hash_ratio = hash_res['match_count'] / 4.0
        score += hash_ratio * W_HASH
        max_score += W_HASH
        if hash_res['match_count'] > 0:
            notes.append(f"Layer 1: {hash_res['match_count']}/4 Perceptual Hashes Matched.")
            
        # 2. Pixel/SSIM (Layer 3a)
        pixel_res = results['pixels']
        if pixel_res['pixel_match_percent'] > 90:
            score += 1.0 * W_PIXEL
            notes.append(f"Layer 3: Global Pixel Match ({pixel_res['pixel_match_percent']:.1f}%) detected.")
        elif pixel_res['ssim_score'] > 0.85:
            score += 0.8 * W_PIXEL
            notes.append(f"Layer 3: High Structural Similarity ({pixel_res['ssim_score']:.2f}).")
        else:
             score += (pixel_res['pixel_match_percent'] / 100.0) * W_PIXEL
        max_score += W_PIXEL
             
        # 3. Features (Layer 3b)
        feat_res = results['features']
        if feat_res['is_match']:
            score += 1.0 * W_FEAT
            notes.append(f"Layer 3: Feature Match (ORB) confirmed ({feat_res['verified_matches']} verified keypoints).")
        else:
             if feat_res['raw_matches'] > 20:
                 score += 0.2 * W_FEAT
        max_score += W_FEAT

        # 4. AI (Layer 2)
        ai_res = results.get('ai', {})
        if ai_res.get('is_match'):
             score += 1.0 * W_AI
             notes.append(f"Layer 2: Semantic Match (CLIP Score: {ai_res['similarity_score']:.3f}).")
        elif ai_res.get('similarity_score', 0) > 0.75:
             # Partial AI match
             score += 0.5 * W_AI
             notes.append(f"Layer 2: Moderate Semantic Similarity ({ai_res['similarity_score']:.3f}).")
        max_score += W_AI

        # 5. Metadata (Layer 4)
        meta_res = results.get('metadata', {})
        # Calculate intersection
        m1 = set(meta_res.get('meta1_summary', {}).items())
        m2 = set(meta_res.get('meta2_summary', {}).items())
        common = len(m1.intersection(m2))
        
        if common > 2:
             score += 1.0 * W_META
             notes.append(f"Layer 4: Metadata Alignment ({common} tags match).")
        max_score += W_META
                 
        final_percent = (score / max_score) * 100
        
        # LOGIC OVERRIDES (Final Safety Net)
        feat_res = results['features']
        if feat_res['is_match'] and final_percent < 65:
            final_percent = 65.1
            notes.append("Logic Override: Strong Feature Match enforces minimum 65% confidence.")
            
        if final_percent > 85:
            conclusion = "HIGH PROBABILITY OF INFRINGEMENT (Visual Duplicate)"
        elif final_percent > 65:
            conclusion = "LIKELY DERIVATIVE WORK (Substantial Similarity)"
        elif final_percent > 40:
            conclusion = "POSSIBLE PARTIAL REUSE OR LOW CONFIDENCE MATCH"
        else:
            conclusion = "LOW LIKELIHOOD OF INFRINGEMENT (Files appear unrelated)"
            
        return final_percent, conclusion, notes

    def run_analysis(self, path1: str, path2: str) -> ForensicsReport:
        """
        Orchestrates the analysis layers and stores data in DB.
        """
        loaded = self.load_images(path1, path2)
        img1 = loaded['img1']
        img2 = loaded['img2']
        img1_rgb = loaded['img1_rgb']
        img2_resized = loaded['img2_resized']
        
        # --- Database: Create Case ---
        case_id = self.db.create_case(f"Analysis of {os.path.basename(path1)} vs {os.path.basename(path2)}")
        
        print("Running Layer 1: Hashes...")
        res_hashes = hashes.analyze_hashes(img1, img2)
        
        res_ai = {}
        emb1_bytes = None
        emb2_bytes = None
        
        if self.use_ai:
            print("Running Layer 2: Semantic AI (CLIP)...")
            res_ai = ai.analyze_semantic(img1, img2)
            if 'error' in res_ai:
                print(f"  Warning: AI Layer failed: {res_ai['error']}")
            else:
                emb1_bytes = res_ai.get('emb1_bytes')
                emb2_bytes = res_ai.get('emb2_bytes')
        else:
            print("Skipping Layer 2: Semantic AI (Disabled)")

        print("Running Layer 3: Pixels & Features...")
        res_pixels = visual.analyze_pixels(img1_rgb, img2_resized, self.tolerance)
        res_feat = visual.analyze_features(img1_rgb, img2_resized)
        
        print("Running Layer 4: Metadata (Extraction & Storage)...")
        # Extract individual metadata
        meta1 = metadata.extract_metadata(path1)
        meta2 = metadata.extract_metadata(path2)
        
        # Prepare hashes for DB
        h1 = {
            "phash": res_hashes.get("phash1"),
            "ahash": res_hashes.get("ahash1"),
            "dhash": res_hashes.get("dhash1"),
            "whash": res_hashes.get("whash1")
        }
        h2 = {
            "phash": res_hashes.get("phash2"),
            "ahash": res_hashes.get("ahash2"),
            "dhash": res_hashes.get("dhash2"),
            "whash": res_hashes.get("whash2")
        }
        
        # --- Database: Store Images & Metadata ---
        id1 = self.db.store_image(os.path.abspath(path1), os.path.basename(path1), h1, emb1_bytes, meta1['all_tags'])
        id2 = self.db.store_image(os.path.abspath(path2), os.path.basename(path2), h2, emb2_bytes, meta2['all_tags'])
        
        self.db.link_image_to_case(case_id, id1, 'original')
        self.db.link_image_to_case(case_id, id2, 'suspect')
        
        # Legacy compat for report
        res_meta = {
            "source_1": "DB Stored",
            "source_2": "DB Stored",
            "meta1_summary": meta1['all_tags'],
            "meta2_summary": meta2['all_tags'],
            "match_details": [], 
            "mismatch_details": [] 
        }
        
        final_score, conclusion, notes = self.calculate_confidence({
            "hashes": res_hashes,
            "pixels": res_pixels,
            "features": res_feat,
            "ai": res_ai,
            "metadata": res_meta
        })
        
        # --- Database: Store Result ---
        self.db.store_result(case_id, final_score, conclusion, "Report generated")
        
        results = {
            "hashes": res_hashes,
            "ai": res_ai,
            "pixel_metrics": res_pixels,
            "features": res_feat,
            "metadata": res_meta
        }
        
        return ForensicsReport(
            confidence_score=final_score,
            conclusion=conclusion,
            notes=notes,
            **results
        )

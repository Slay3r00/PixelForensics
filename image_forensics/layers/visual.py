import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim
from skimage.feature import ORB, match_descriptors
from skimage.measure import ransac
from skimage.transform import ProjectiveTransform
from typing import Dict, Any

def analyze_pixels(img1: Image.Image, img2: Image.Image, tolerance: float = 0.05) -> Dict[str, Any]:
    """Vectorized Pixel Comparison (Tolerance-based) + SSIM."""
    # Ensure numpy arrays are int16 to prevent overflow on subtraction
    arr1 = np.array(img1, dtype=np.int16)
    arr2 = np.array(img2, dtype=np.int16)
    
    diff = np.abs(arr1 - arr2)
    max_diff_per_pixel = np.max(diff, axis=2)
    allowable_diff = int(255 * tolerance)
    
    matches_mask = max_diff_per_pixel <= allowable_diff
    total_pixels = matches_mask.size
    match_percentage = (np.sum(matches_mask) / total_pixels) * 100
    
    # Diff Map
    matches_mask_3d = np.repeat(matches_mask[:, :, np.newaxis], 3, axis=2)
    diff_map = np.where(matches_mask_3d, arr1.astype(np.uint8), 0)
    
    # SSIM
    img1_gray = np.array(img1.convert("L"))
    img2_gray = np.array(img2.convert("L"))
    ssim_score = ssim(img1_gray, img2_gray)
    
    return {
        "pixel_match_percent": match_percentage,
        "ssim_score": ssim_score,
        "diff_map": diff_map
    }

def analyze_features(img1: Image.Image, img2: Image.Image) -> Dict[str, Any]:
    """ORB + RANSAC Robust Feature Matching."""
    img1_gray = np.array(img1.convert("L"))
    img2_gray = np.array(img2.convert("L"))

    orb = ORB(n_keypoints=500)
    
    orb.detect_and_extract(img1_gray)
    k1, d1 = orb.keypoints, orb.descriptors
    
    orb.detect_and_extract(img2_gray)
    k2, d2 = orb.keypoints, orb.descriptors
    
    if d1 is None or d2 is None or len(d1) == 0 or len(d2) == 0:
        return {"raw_matches": 0, "verified_matches": 0, "is_match": False}
    
    matches = match_descriptors(d1, d2, cross_check=True)
    raw_count = len(matches)
    
    verified_count = 0
    if raw_count > 10:
        src = k2[matches[:, 1]][:, ::-1]
        dst = k1[matches[:, 0]][:, ::-1]
        try:
            # Relaxed RANSAC for distorted images (residual_threshold=10)
            _, inliers = ransac((src, dst), ProjectiveTransform, min_samples=4,
                                residual_threshold=10, max_trials=500)
            if inliers is not None:
                verified_count = np.sum(inliers)
        except:
            pass
    else:
        verified_count = raw_count
        
    # Thresholds
    strong = verified_count >= 5
    probable = raw_count > 50 and verified_count > 2
    
    return {
        "raw_matches": raw_count,
        "verified_matches": verified_count,
        "is_match": strong or probable
    }

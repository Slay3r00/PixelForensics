import imagehash
from PIL import Image
from typing import Dict, Any

def analyze_hashes(img1: Image.Image, img2: Image.Image) -> Dict[str, Any]:
    """
    Compres pHash, aHash, dHash, wHash.
    """
    # 1. pHash (Perceptual)
    phash1 = imagehash.phash(img1)
    phash2 = imagehash.phash(img2)
    p_dist = phash1 - phash2
    
    # 2. aHash (Average)
    ahash1 = imagehash.average_hash(img1)
    ahash2 = imagehash.average_hash(img2)
    a_dist = ahash1 - ahash2
    
    # 3. dHash (Difference)
    dhash1 = imagehash.dhash(img1)
    dhash2 = imagehash.dhash(img2)
    d_dist = dhash1 - dhash2
    
    # 4. wHash (Wavelet) - good for frequency domain
    whash1 = imagehash.whash(img1)
    whash2 = imagehash.whash(img2)
    w_dist = whash1 - whash2
    
    # Voting Logic
    # Thresholds: pHash<=10, aHash<=10, dHash<=10, wHash<=12 usually means similar
    matches = 0
    if p_dist <= 10: matches += 1
    if a_dist <= 10: matches += 1
    if d_dist <= 10: matches += 1
    if w_dist <= 12: matches += 1 # wHash can be looser
    
    return {
        "p_dist": p_dist,
        "a_dist": a_dist,
        "d_dist": d_dist,
        "w_dist": w_dist,
        "match_count": matches, # Out of 4
        "is_match": matches >= 2,
        # Raw Hashes for DB
        "phash1": str(phash1), "phash2": str(phash2),
        "ahash1": str(ahash1), "ahash2": str(ahash2),
        "dhash1": str(dhash1), "dhash2": str(dhash2),
        "whash1": str(whash1), "whash2": str(whash2),
    }

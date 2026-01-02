import argparse
from PIL import Image
from .core import ImageForensicsTool

def main():
    parser = argparse.ArgumentParser(description="ImageForensicsTool: AI-Assisted Infringement Detection")
    parser.add_argument("-i", "--image", dest="img1", required=True)
    parser.add_argument("-c", "--compare", dest="img2", required=True)
    parser.add_argument("-o", "--output-file", dest="outfile")
    parser.add_argument("--tolerance", type=float, default=0.05)
    parser.add_argument("--enable-ai", action="store_true", help="Enable semantic AI analysis (High CPU usage)")
    parser.add_argument("--show-diff", action="store_true")
    parser.add_argument("--save-diff", dest="diff_out")
    
    args = parser.parse_args()
    
    tool = ImageForensicsTool(tolerance=args.tolerance, use_ai=args.enable_ai)
    report = tool.run_analysis(args.img1, args.img2)
    
    # Print Report
    out_lines = []
    out_lines.append("="*50)
    out_lines.append("FORENSIC ANALYSIS REPORT")
    out_lines.append("="*50)
    
    out_lines.append(f"\nCONFIDENCE SCORE: {report.confidence_score:.1f}%")
    out_lines.append(f"CONCLUSION: {report.conclusion}")
    for n in report.notes:
        out_lines.append(f"  - {n}")
        
    out_lines.append("\n--- Layer 1: Perceptual Hashes ---")
    h = report.hashes
    out_lines.append(f"  Matches: {h['match_count']}/4")
    out_lines.append(f"  pHash Dist: {h['p_dist']} | aHash Dist: {h['a_dist']} | dHash Dist: {h['d_dist']} | wHash Dist: {h['w_dist']}")
    
    out_lines.append("\n--- Layer 2: Semantic AI (CLIP) ---")
    a = report.ai
    if not a:
        out_lines.append(f"  (Disabled)")
    elif 'error' in a:
        out_lines.append(f"  Error: {a['error']}")
    else:
        status = "MATCH" if a.get('is_match') else "DIFFERENT"
        out_lines.append(f"  Cosine Similarity: {a.get('similarity_score', 0):.4f} ({status})")
        out_lines.append(f"  Model: {a.get('model', 'Unknown')}")

    out_lines.append("\n--- Layer 3: Visual Similarity ---")
    p = report.pixel_metrics
    f = report.features
    out_lines.append(f"  Pixel Match (Tol {args.tolerance}): {p['pixel_match_percent']:.2f}%")
    out_lines.append(f"  SSIM: {p['ssim_score']:.4f}")
    out_lines.append(f"  ORB Feature Matches: {f['raw_matches']} (Raw) -> {f['verified_matches']} (Verified/RANSAC)")
    
    out_lines.append("\n--- Layer 4: Metadata (Archived to DB) ---")
    m = report.metadata
    out_lines.append("  [img1] Top tags:")
    for k,v in list(m.get('meta1_summary', {}).items())[:5]:
        out_lines.append(f"    {k}: {v}")
    out_lines.append("  [img2] Top tags:")
    for k,v in list(m.get('meta2_summary', {}).items())[:5]:
        out_lines.append(f"    {k}: {v}")
    out_lines.append("\n  > Full metadata and embeddings stored in 'forensics.db'")
        
    output_str = "\n".join(out_lines)
    print(output_str)
    
    if args.outfile:
        with open(args.outfile, "w") as f:
            f.write(output_str)
            print(f"\nReport saved to {args.outfile}")
            
    # Visuals
    if args.diff_out or args.show_diff:
        diff_img = Image.fromarray(report.pixel_metrics['diff_map'], 'RGB')
        if args.diff_out: diff_img.save(args.diff_out)
        if args.show_diff: diff_img.show()

if __name__ == "__main__":
    main()

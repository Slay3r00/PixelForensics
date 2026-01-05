'use client';

interface AnalysisResult {
    confidence_score: number;
    conclusion: string;
    notes: string[];
    hashes: {
        match_count: number;
        p_dist: number;
        a_dist: number;
        d_dist: number;
        w_dist: number;
    };
    ai: {
        similarity_score?: number;
        is_match?: boolean;
        model?: string;
        error?: string;
    } | null;
    pixel_metrics: {
        pixel_match_percent: number;
        ssim_score: number;
    };
    features: {
        raw_matches: number;
        verified_matches: number;
    };
    metadata: Record<string, unknown>;
    diff_image_base64?: string;
}

interface ResultsPanelProps {
    result: AnalysisResult;
}

export default function ResultsPanel({ result }: ResultsPanelProps) {
    const getBadgeClass = (score: number) => {
        if (score >= 70) return 'high';
        if (score >= 40) return 'medium';
        return 'low';
    };

    return (
        <div className="results-container">
            <div className="results-header">
                <div>
                    <h2 style={{ fontSize: '1.25rem', fontWeight: 600 }}>Forensic Analysis Report</h2>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
                        Confidence Score: {result.confidence_score.toFixed(1)}%
                    </p>
                </div>
                <span className={`badge ${getBadgeClass(result.confidence_score)}`}>
                    {result.conclusion}
                </span>
            </div>

            <div className="metric-grid">
                <div className="metric-card">
                    <h4>Perceptual Hashes</h4>
                    <div className="value">{result.hashes.match_count}/4</div>
                    <div className="sub-text">Matches Found</div>
                </div>

                <div className="metric-card">
                    <h4>Pixel Match</h4>
                    <div className="value">{result.pixel_metrics.pixel_match_percent?.toFixed(1)}%</div>
                    <div className="sub-text">Tolerance {result.pixel_metrics.ssim_score?.toFixed(4)}</div>
                </div>

                <div className="metric-card">
                    <h4>Feature Match</h4>
                    <div className="value">{result.features.verified_matches}</div>
                    <div className="sub-text">Verified Keypoints</div>
                </div>

                <div className="metric-card">
                    <h4>Semantic AI</h4>
                    {result.ai ? (
                        result.ai.error ? (
                            <div className="value" style={{ color: 'var(--error)', fontSize: '1rem' }}>Error</div>
                        ) : (
                            <>
                                <div className="value">{(result.ai.similarity_score! * 100).toFixed(1)}%</div>
                                <div className="sub-text">{result.ai.model}</div>
                            </>
                        )
                    ) : (
                        <div className="value" style={{ color: 'var(--text-muted)' }}>--</div>
                    )}
                </div>
            </div>

            <div className="results-grid">
                <div className="card" style={{ padding: '0', overflow: 'hidden' }}>
                    <div style={{ padding: '16px', borderBottom: '1px solid var(--border-color)', background: 'var(--bg-tertiary)' }}>
                        <h4 style={{ margin: 0, fontSize: '0.875rem', color: 'var(--text-primary)' }}>Technical Details</h4>
                    </div>
                    <div style={{ padding: '16px' }}>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', fontSize: '0.875rem' }}>
                            <div>
                                <p style={{ color: 'var(--text-secondary)' }}>pHash Distance</p>
                                <p style={{ fontWeight: 500 }}>{result.hashes.p_dist}</p>
                            </div>
                            <div>
                                <p style={{ color: 'var(--text-secondary)' }}>aHash Distance</p>
                                <p style={{ fontWeight: 500 }}>{result.hashes.a_dist}</p>
                            </div>
                            <div>
                                <p style={{ color: 'var(--text-secondary)' }}>dHash Distance</p>
                                <p style={{ fontWeight: 500 }}>{result.hashes.d_dist}</p>
                            </div>
                            <div>
                                <p style={{ color: 'var(--text-secondary)' }}>wHash Distance</p>
                                <p style={{ fontWeight: 500 }}>{result.hashes.w_dist}</p>
                            </div>
                        </div>
                    </div>
                </div>

                {result.notes.length > 0 && (
                    <div className="notes-section" style={{ margin: 0 }}>
                        <h4 style={{ fontSize: '0.875rem', color: 'var(--text-primary)', marginBottom: '12px' }}>Analysis Notes</h4>
                        <ul className="notes-list">
                            {result.notes.map((note, i) => (
                                <li key={i}>{note}</li>
                            ))}
                        </ul>
                    </div>
                )}
            </div>

            {result.diff_image_base64 && (
                <div className="diff-container">
                    <div style={{ padding: '12px', background: 'var(--bg-tertiary)', borderBottom: '1px solid var(--border-color)' }}>
                        <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>Difference Map</span>
                    </div>
                    <img
                        src={`data:image/png;base64,${result.diff_image_base64}`}
                        alt="Difference map"
                        className="diff-image"
                    />
                </div>
            )}
        </div>
    );
}

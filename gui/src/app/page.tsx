'use client';

import { useState } from 'react';
import FileDropzone from '@/components/FileDropzone';
import OptionsPanel from '@/components/OptionsPanel';
import ResultsPanel from '@/components/ResultsPanel';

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

export default function Home() {
    const [image1Path, setImage1Path] = useState<string>('');
    const [image2Path, setImage2Path] = useState<string>('');
    const [tolerance, setTolerance] = useState(0.05);
    const [enableAI, setEnableAI] = useState(false);
    const [showDiff, setShowDiff] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [result, setResult] = useState<AnalysisResult | null>(null);
    const [error, setError] = useState<string>('');

    const canAnalyze = image1Path && image2Path && !isLoading;

    const handleAnalyze = async () => {
        setIsLoading(true);
        setError('');
        setResult(null);

        try {
            const response = await fetch('http://127.0.0.1:8000/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    image1_path: image1Path,
                    image2_path: image2Path,
                    tolerance,
                    enable_ai: enableAI,
                    show_diff: showDiff,
                }),
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || 'Analysis failed');
            }

            const data = await response.json();
            setResult(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'An error occurred');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="app-container">
            <header className="header">
                <div>
                    <h1>PixelForensics</h1>
                    <p>Enterprise Image Analysis</p>
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    v1.0.0
                </div>
            </header>

            <div className="main-grid">
                <div className="card">
                    <h3>Source Image</h3>
                    <FileDropzone
                        label="Original File"
                        filePath={image1Path}
                        onFileSelect={setImage1Path}
                    />
                </div>

                <div className="card">
                    <h3>Comparison Image</h3>
                    <FileDropzone
                        label="Suspect File"
                        filePath={image2Path}
                        onFileSelect={setImage2Path}
                    />
                </div>
            </div>

            <div className="options-section">
                <div className="card">
                    <h3>Configuration</h3>
                    <OptionsPanel
                        tolerance={tolerance}
                        onToleranceChange={setTolerance}
                        enableAI={enableAI}
                        onEnableAIChange={setEnableAI}
                        showDiff={showDiff}
                        onShowDiffChange={setShowDiff}
                    />

                    <button
                        className="btn-primary"
                        disabled={!canAnalyze}
                        onClick={handleAnalyze}
                    >
                        {isLoading ? 'Processing Analysis...' : 'Run Forensic Analysis'}
                    </button>

                    {error && (
                        <div className="badge error" style={{ marginTop: '16px', width: '100%', justifyContent: 'center' }}>
                            {error}
                        </div>
                    )}
                </div>
            </div>

            {result && (
                <ResultsPanel result={result} />
            )}
        </div>
    );
}

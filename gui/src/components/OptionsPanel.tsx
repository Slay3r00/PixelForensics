'use client';

interface OptionsPanelProps {
    tolerance: number;
    onToleranceChange: (value: number) => void;
    enableAI: boolean;
    onEnableAIChange: (value: boolean) => void;
    showDiff: boolean;
    onShowDiffChange: (value: boolean) => void;
}

export default function OptionsPanel({
    tolerance,
    onToleranceChange,
    enableAI,
    onEnableAIChange,
    showDiff,
    onShowDiffChange,
}: OptionsPanelProps) {
    return (
        <div className="options-panel">
            <div className="option-row">
                <div className="option-label">
                    <span>Pixel Tolerance</span>
                    <span>Matching threshold ({tolerance.toFixed(2)})</span>
                </div>
                <div className="slider-container">
                    <input
                        type="range"
                        className="slider"
                        min="0"
                        max="0.5"
                        step="0.01"
                        value={tolerance}
                        onChange={(e) => onToleranceChange(parseFloat(e.target.value))}
                    />
                </div>
            </div>

            <div className="option-row">
                <div className="option-label">
                    <span>Semantic AI</span>
                    <span>Deep concept matching (CLIP)</span>
                </div>
                <label className="toggle">
                    <input
                        type="checkbox"
                        checked={enableAI}
                        onChange={(e) => onEnableAIChange(e.target.checked)}
                    />
                    <span className="toggle-slider" />
                </label>
            </div>

            <div className="option-row">
                <div className="option-label">
                    <span>Difference Map</span>
                    <span>Visualize pixel deviations</span>
                </div>
                <label className="toggle">
                    <input
                        type="checkbox"
                        checked={showDiff}
                        onChange={(e) => onShowDiffChange(e.target.checked)}
                    />
                    <span className="toggle-slider" />
                </label>
            </div>
        </div>
    );
}

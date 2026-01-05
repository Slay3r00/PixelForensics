'use client';

declare global {
    interface Window {
        electronAPI?: {
            selectFile: () => Promise<string | null>;
        };
    }
}

interface FileDropzoneProps {
    label: string;
    filePath: string;
    onFileSelect: (path: string) => void;
}

export default function FileDropzone({ label, filePath, onFileSelect }: FileDropzoneProps) {
    const handleClick = async () => {
        // Use Electron's native file dialog if available
        if (window.electronAPI?.selectFile) {
            const selectedPath = await window.electronAPI.selectFile();
            if (selectedPath) {
                onFileSelect(selectedPath);
            }
        } else {
            // Electron API not available - show error
            alert(
                'Native file picker is not available.\n\n' +
                'The Electron preload script may not be loaded correctly.\n' +
                'Please restart the application or check the console for errors.'
            );
        }
    };

    const fileName = filePath ? filePath.split('/').pop() : null;

    return (
        <div
            className={`dropzone ${filePath ? 'has-file' : ''}`}
            onClick={handleClick}
        >
            {filePath ? (
                <>
                    <div className="dropzone-icon">✅</div>
                    <h3>Selected</h3>
                    <p className="file-name">{fileName}</p>
                    <p style={{ fontSize: '0.75rem', marginTop: '8px', color: 'var(--text-muted)' }}>
                        Click to change
                    </p>
                </>
            ) : (
                <>
                    <div className="dropzone-icon">📁</div>
                    <h3>{label}</h3>
                    <p>Click to select an image file</p>
                </>
            )}
        </div>
    );
}

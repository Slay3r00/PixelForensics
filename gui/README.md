# PixelForensics GUI

Desktop application for AI-assisted image infringement detection.

## Requirements

- Node.js 18+
- Python 3.8+ (with the main project's virtual environment set up)

## Setup

```bash
# From the gui/ directory
npm install
```

## Running the Application

**Start the full application (recommended):**
```bash
npm run dev
```

This starts:
1. Next.js frontend (port 3000)
2. FastAPI backend (port 8000)  
3. Electron window

**Run components separately:**
```bash
# Backend only
npm run backend

# Frontend only (browser)
npm run next-dev

# Electron only (requires frontend running)
npm run electron-dev
```

## Usage

1. Click the dropzones to select source and comparison images
2. Adjust analysis options:
   - **Tolerance**: Pixel matching threshold (0-0.5)
   - **Semantic AI**: Enable CLIP-based deep analysis (slower)
   - **Show Diff**: Generate visual difference map
3. Click "Run Forensic Analysis"
4. Review the forensic report

## Architecture

- **Frontend**: Next.js 14 + React 18 (TypeScript)
- **Desktop**: Electron 28
- **Backend**: FastAPI (wraps existing `ImageForensicsTool`)
- **Styling**: Custom CSS with glassmorphism dark theme

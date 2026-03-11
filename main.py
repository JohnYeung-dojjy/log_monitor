import subprocess
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional

# Initialize FastAPI app
app = FastAPI(
    title="Log Monitor API",
    description="REST API to fetch logs from /var/log directory",
    version="0.1.0"
)

# Base directory for logs - using relative var/log folder
BASE_LOG_DIR = Path(__file__).parent / "var" / "log"


def validate_file_path(filename: str) -> Path:
    """
    Validate that the requested file path is within the log directory.
    Prevents directory traversal attacks.
    """
    # Resolve the requested file path
    requested_path = (BASE_LOG_DIR / filename).resolve()

    # Ensure the resolved path is within BASE_LOG_DIR
    try:
        requested_path.relative_to(BASE_LOG_DIR.resolve())
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid file path. Access denied."
        )

    # Check if file exists
    if not requested_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Log file not found: {filename}"
        )

    # Check if it's a file (not a directory)
    if not requested_path.is_file():
        raise HTTPException(
            status_code=400,
            detail=f"Path is not a file: {filename}"
        )

    return requested_path


@app.get("/")
def read_root():
    """
    Serve the interactive web UI for browsing logs.
    """
    ui_file = Path(__file__).parent / "static" / "index.html"
    return FileResponse(ui_file, media_type="text/html")


@app.get("/logs")
def get_logs(
    filename: str = Query(..., description="Log file name (e.g., 'log1.txt' or 'apache/log3.txt')"),
    entries: int = Query(10, ge=1, le=1000, description="Number of log entries to fetch (max 1000)"),
    keyword: Optional[str] = Query(None, description="Filter logs by keyword")
) -> JSONResponse:
    """
    Fetch log entries from a specified file.

    Query Parameters:
    - filename: Path to log file relative to /var/log (e.g., 'log1.txt' or 'apache/log3.txt')
    - entries: Number of most recent entries to fetch (default: 10, max: 1000)
    - keyword: Optional keyword to filter log entries

    Returns:
    - logs: List of log lines (newest first)
    - total_entries: Number of entries returned
    - filename: The requested filename
    """
    try:
        # Validate and get the full file path
        file_path = validate_file_path(filename)

        # Build the tail command
        #TODO: pipe the output to grep if keyword is provided to optimize performance
        cmd = ["tail", "-n", str(entries), str(file_path)]

        # Execute tail command
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=5
        )

        if result.returncode != 0:
            raise HTTPException(
                status_code=500,
                detail=f"Error reading log file: {result.stderr}"
            )

        # Get all lines from tail output
        lines = result.stdout.strip().split('\n') if result.stdout.strip() else []

        # Reverse to show newest entries first
        lines.reverse()

        # Filter by keyword if provided
        if keyword:
            lines = [line for line in lines if keyword.lower() in line.lower()]

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "filename": filename,
                "requested_entries": entries,
                "total_entries_returned": len(lines),
                "keyword_filter": keyword,
                "logs": lines
            }
        )

    except HTTPException:
        raise
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=408,
            detail="Request timeout while reading log file"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/list")
def list_log_files():
    """
    List all available log files in the log directory.
    """
    try:
        log_files = []

        for root, dirs, files in os.walk(BASE_LOG_DIR):
            for file in sorted(files):
                full_path = Path(root) / file
                relative_path = full_path.relative_to(BASE_LOG_DIR)
                log_files.append(str(relative_path))

        return JSONResponse(
            status_code=200,
            content={
                "success": True,
                "total_files": len(log_files),
                "files": sorted(log_files)
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing log files: {str(e)}"
        )


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Log Monitor API"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

# Log Monitor API

A FastAPI-based REST API for fetching and filtering logs from the `/var/log` directory structure.

## Installation

1. Install dependencies:
```bash
pip install -e .
```

## Running the Server

Start the API server:
```bash
python main.py
```

The server will start on `http://localhost:8000`

Access the interactive API documentation at `http://localhost:8000/docs`

## API Endpoints

### 1. **GET /logs** - Fetch log entries

Fetch log entries from a specified file with filtering and pagination.

**Query Parameters:**
- `filename` (required): Path to log file relative to `var/log/`
  - Examples: `log1.txt`, `apache/log3.txt`
- `entries` (optional): Number of most recent entries to fetch 
  - Default: 10
  - Max: 1000
- `keyword` (optional): Filter log entries containing this keyword (case-insensitive)

**Example Requests:**

```bash
# Fetch last 10 entries from log1.txt
curl "http://localhost:8000/logs?filename=log1.txt"

# Fetch last 20 entries from log1.txt
curl "http://localhost:8000/logs?filename=log1.txt&entries=20"

# Fetch last 5 entries containing "ERROR"
curl "http://localhost:8000/logs?filename=log1.txt&entries=5&keyword=ERROR"

# Fetch from nested log file
curl "http://localhost:8000/logs?filename=apache/log3.txt&entries=15"

# Fetch with keyword filter
curl "http://localhost:8000/logs?filename=apache/log3.txt&keyword=GET&entries=50"
```

**Response:**
```json
{
  "success": true,
  "filename": "log1.txt",
  "requested_entries": 10,
  "total_entries_returned": 10,
  "keyword_filter": null,
  "logs": [
    "2026-03-11 08:20:10 WARNING Cache miss detected",
    "2026-03-11 08:19:45 INFO Request completed successfully",
    "..."
  ]
}
```

### 2. **GET /list** - List available log files

Get a list of all available log files in the log directory.

**Example Request:**
```bash
curl "http://localhost:8000/list"
```

**Response:**
```json
{
  "success": true,
  "total_files": 3,
  "files": [
    "apache/log3.txt",
    "log1.txt",
    "log2.txt"
  ]
}
```

### 3. **GET /health** - Health check

Check if the API is running.

**Example Request:**
```bash
curl "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Log Monitor API"
}
```

### 4. **GET /** - Welcome endpoint

Welcome message with available endpoints.

## Features

- ✅ **Fetch Recent Logs**: Get the most recent N log entries
- ✅ **Newest First**: Entries are returned with newest entries first
- ✅ **Keyword Filtering**: Filter logs by keyword (case-insensitive)
- ✅ **Nested Directory Support**: Read logs from subdirectories (e.g., `apache/log3.txt`)
- ✅ **Security**: Path validation prevents directory traversal attacks
- ✅ **File Listing**: List all available log files
- ✅ **Interactive Documentation**: Built-in Swagger UI at `/docs`

## Directory Structure

```
log_monitor/
├─ var/
│  ├─ log/
│  │  ├─ apache/
│  │  │  ├─ log3.txt       # Nested log file
│  │  ├─ log1.txt          # Root log file
│  │  ├─ log2.txt          # Root log file
├─ main.py                  # FastAPI application
├─ pyproject.toml          # Project configuration
└─ README.md               # This file
```

## Implementation Details

- **Command Execution**: Uses `tail -n` command to efficiently fetch recent entries
- **Filtering**: Implements keyword filtering in Python (post-processing)
- **Security**: Validates file paths to prevent traversal attacks
- **Error Handling**: Comprehensive error responses with meaningful messages
- **Timeout Protection**: 5-second timeout on log file operations

## Error Handling

The API returns appropriate HTTP status codes:
- `200 OK`: Successful request
- `400 Bad Request`: Invalid parameters or path traversal attempt
- `404 Not Found`: Log file doesn't exist
- `408 Request Timeout`: Operation took too long
- `500 Internal Server Error`: Server error

## Example Usage

```python
import requests

# Fetch logs with keyword filter
response = requests.get(
    "http://localhost:8000/logs",
    params={
        "filename": "apache/log3.txt",
        "entries": 20,
        "keyword": "404"
    }
)

data = response.json()
print(f"Found {data['total_entries_returned']} entries")
for log in data['logs']:
    print(log)
```

## Requirements

- Python 3.11+
- FastAPI
- Uvicorn
- Unix-like operating system (Linux, macOS) with `tail` command

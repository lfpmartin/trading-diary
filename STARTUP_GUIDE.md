# Trading Diary - Startup Guide

This guide will help you start both the frontend and backend of the Trading Diary application.

## Quick Start

### Option 1: Start Backend Only
```bash
cd C:\Users\Felipe\Documents\GitHub\trading-diary
start_backend.bat
```
- Backend will run on: `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

### Option 2: Start Frontend Only
```bash
cd C:\Users\Felipe\Documents\GitHub\trading-diary
start_frontend.bat
```
- Frontend will run on: `http://localhost:3000`

### Option 2b: Manual Frontend Start (if batch file doesn't work)
```bash
cd C:\Users\Felipe\Documents\GitHub\trading-diary\frontend
npm install  # Only needed first time
npm start
```

### Option 3: Start Both (Recommended)
1. Open **two command prompt windows**
2. In the first window, start the backend:
   ```bash
   cd C:\Users\Felipe\Documents\GitHub\trading-diary
   start_backend.bat
   ```
3. In the second window, start the frontend:
   ```bash
   cd C:\Users\Felipe\Documents\GitHub\trading-diary
   start_frontend.bat
   ```

## Application URLs

- **Frontend (User Interface)**: `http://localhost:3000`
- **Backend (API)**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs`

## What Each Component Does

### Backend (Python/FastAPI)
- Handles PDF file uploads and processing
- Manages database operations
- Provides REST API endpoints
- Processes trade data extraction

### Frontend (React/TypeScript)
- User interface for uploading PDFs
- Data visualization and charts
- Trade and operation management
- Analysis and reporting views

## Troubleshooting

### Backend Issues
- **"No module named 'app'"**: Make sure you're running from the correct directory
- **Port already in use**: Check if another application is using port 8000
- **Database errors**: The application will create the database automatically on first run

### Frontend Issues
- **"npm not found"**: Install Node.js from https://nodejs.org
- **"Module not found"**: Run `npm install` in the frontend directory
- **Port already in use**: Check if another application is using port 3000

### Common Solutions
1. **Clean start**: Close all terminals and restart both applications
2. **Check dependencies**: Ensure Python and Node.js are properly installed
3. **Firewall**: Make sure your firewall allows connections to localhost

## Development Workflow

1. **Start backend first** - It needs to be running for the frontend to work
2. **Start frontend second** - It will connect to the backend API
3. **Make changes** - Both applications support hot reloading
4. **Test functionality** - Upload PDFs and explore the interface

## File Structure Reference

```
trading-diary/
├── start_backend.bat      # Backend startup script
├── start_frontend.bat     # Frontend startup script
├── backend/               # Python FastAPI backend
│   └── start_server.py    # Backend server script
└── frontend/              # React frontend
    └── package.json       # Frontend dependencies
```

## Next Steps

Once both applications are running:
1. Open `http://localhost:3000` in your browser
2. Navigate to the "Upload" page
3. Upload a PDF trade note from your broker
4. View your trades in the "Trades" page
5. Analyze performance in the "Analysis" page
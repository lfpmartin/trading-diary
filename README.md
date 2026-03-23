# Trading Diary

A web application for tracking Brazilian stock market trades. Import PDF trade notes and analyze your trading performance.

## Application Overview

This is a **Trading Diary** system for tracking and analyzing your trades. The application provides:

1. **📊 Dashboard** - Overview of your trading performance
2. **📤 Upload** - Import trade data from files
3. **💼 Trades** - View and manage individual trades
4. **⚙️ Operations** - Manage trading operations
5. **📈 Analysis** - Generate reports and analysis

The foundation is now solid - both servers are running and ready for development! The current implementation provides the basic structure and backend API endpoints. To make the application fully functional, you would need to create the frontend components that connect to the backend APIs.

## Features

- **PDF Import**: Upload and automatically parse PDF trade notes from Brazilian brokers
- **Multi-Document Support**: Handle BMF/Futures, Options, and SPOT/Stocks documents
- **Complex Operations**: Group multiple trades into complex operations (strategies)
- **Trade Analysis**: Daily, monthly, and custom period analysis
- **Labels & Categories**: Organize operations with custom labels and categories
- **P&L Tracking**: Track profits and losses across different time periods
- **Data Export**: Complete data preservation with raw PDF storage

## Architecture

### Backend (Python/FastAPI)
- **Framework**: FastAPI with async support
- **Database**: SQLite (development) / PostgreSQL (production)
- **PDF Processing**: pdfplumber for structured PDF extraction
- **ORM**: SQLAlchemy with async support
- **API**: RESTful API with proper error handling

### Frontend (React/TypeScript)
- **Framework**: React with TypeScript
- **UI Library**: Material-UI (MUI) for consistent design
- **Charts**: MUI X Charts for data visualization
- **State Management**: React Query for data fetching
- **Routing**: React Router for navigation

## Project Structure

```
trading-diary/
├── backend/                    # Python FastAPI Backend
│   ├── app/
│   │   ├── main.py            # FastAPI application entry point
│   │   ├── models/            # Database models (SQLAlchemy)
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic
│   │   └── api/               # API endpoints
│   ├── requirements.txt       # Python dependencies
│   └── alembic/              # Database migrations
├── frontend/                   # React TypeScript Frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API service calls
│   │   ├── hooks/             # Custom hooks
│   │   ├── types/             # TypeScript type definitions
│   │   ├── utils/             # Utility functions
│   │   └── i18n/              # Internationalization
│   ├── package.json
│   └── tsconfig.json
├── docs/                      # Documentation
└── README.md
```

## Database Schema

The application uses a comprehensive database schema to handle all trade types:

### Core Tables
- **import_logs**: Track PDF imports and processing status
- **bmf_trades_header**: Header information for BMF/Futures documents
- **bmf_trades**: Individual BMF/Futures trades
- **bmf_trades_footer**: Summary data for BMF/Futures documents
- **options_trades_header**: Header information for Options documents
- **options_trades**: Individual Options trades
- **options_trades_footer**: Summary data for Options documents
- **spot_trades_header**: Header information for SPOT/Stocks documents
- **spot_trades**: Individual SPOT/Stocks trades
- **spot_trades_footer**: Summary data for SPOT/Stocks documents
- **operations**: Complex multi-leg operations
- **operation_legs**: Individual legs within operations
- **labels**: Custom labels for organization
- **raw_pdf_data**: Complete PDF content for audit and debugging

## Installation

### Prerequisites
- Python 3.9+
- Node.js 18+
- Git

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # or
   source venv/bin/activate  # On macOS/Linux
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start development server:
   ```bash
   npm start
   ```

## Usage

1. **Start Backend**: Run the FastAPI server on `http://localhost:8000`
2. **Start Frontend**: Run the React development server on `http://localhost:3000`
3. **Upload PDFs**: Use the Upload page to import your trade notes
4. **View Data**: Navigate to Trades, Operations, and Analysis pages
5. **Analyze Performance**: Use the Analysis page for detailed insights

## API Endpoints

### Imports
- `POST /api/v1/upload` - Upload and process PDF
- `GET /api/v1/imports` - List all imports
- `GET /api/v1/imports/{id}` - Get import details
- `GET /api/v1/imports/{id}/status` - Get import status

### Trades
- `GET /api/v1/trades` - List all trades
- `GET /api/v1/trades/{id}` - Get trade details
- `GET /api/v1/trades/bmf` - List BMF trades
- `GET /api/v1/trades/options` - List Options trades
- `GET /api/v1/trades/spot` - List SPOT trades

### Operations
- `GET /api/v1/operations` - List all operations
- `GET /api/v1/operations/{id}` - Get operation details
- `POST /api/v1/operations` - Create new operation
- `PUT /api/v1/operations/{id}` - Update operation

### Analysis
- `GET /api/v1/analysis/daily` - Daily P&L analysis
- `GET /api/v1/analysis/monthly` - Monthly P&L analysis
- `GET /api/v1/analysis/operations` - Operation performance
- `GET /api/v1/analysis/labels` - Analysis by labels

## PDF Processing

The application automatically detects and processes three types of PDF documents:

### BMF/Futures Documents
- Detects symbols like VWDOJ26, CWINJ26, VWINJ26
- Extracts trade details including quantity, price, and P&L
- Processes footer summary information

### Options Documents
- Detects symbols like BOVAC182W, BOVAO165
- Handles complex option strategies
- Extracts strike prices, expiration dates, and premiums

### SPOT/Stocks Documents
- Detects stock symbols like LFTB11, ITUB4
- Processes regular stock trades
- Handles ETF and stock transactions

## Development

### Adding New Document Types
1. Update `DocumentTypeEnum` in `models/import_logs.py`
2. Add detection logic in `pdf_processor.py`
3. Create new models for the document structure
4. Add processing methods in the PDF processor
5. Update API endpoints as needed

### Adding New Analysis Features
1. Create new endpoints in the analysis API
2. Implement business logic in services
3. Add frontend components for visualization
4. Update TypeScript types as needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Next Steps - Features to Implement

The application foundation is complete with working backend API and frontend server. To make it fully functional, the following frontend components need to be implemented:

### Frontend Components Required

1. **📤 Upload Page**
   - File upload interface for PDF trade notes
   - Drag and drop functionality
   - Upload progress and status indicators
   - Error handling for failed uploads

2. **💼 Trades Page**
   - List view of all individual trades
   - Filtering and search capabilities
   - Trade details modal/view
   - Export functionality

3. **⚙️ Operations Page**
   - View and manage complex trading operations
   - Create new operations from individual trades
   - Operation details and performance tracking
   - Strategy management

4. **📊 Dashboard Page**
   - Overview of trading performance metrics
   - Key statistics (total P&L, win rate, number of trades)
   - Recent activity summary
   - Quick links to main features

5. **📈 Analysis Page**
   - Daily, monthly, and custom period P&L charts
   - Performance metrics and KPIs
   - Export reports functionality
   - Advanced filtering options

### Additional Features to Implement

6. **Database Integration**
   - Set up proper database connection (SQLite/PostgreSQL)
   - Database migration scripts
   - Data seeding for testing

7. **Authentication & Authorization**
   - User registration and login
   - Session management
   - Protected routes and API endpoints

8. **Data Validation**
   - Frontend form validation
   - API input validation
   - Error handling and user feedback

9. **Advanced PDF Processing**
   - Support for more broker formats
   - Error recovery for malformed PDFs
   - Batch processing capabilities

10. **Performance Optimization**
    - Pagination for large datasets
    - Caching strategies
    - Bundle optimization

### Implementation Priority

**High Priority:**
1. Upload page with PDF processing
2. Dashboard and Trades pages (core functionality)
3. Database integration
4. Basic authentication

**Medium Priority:**
5. Operations management
6. Analysis and reporting (with rich insights)

**Low Priority:**
7. Advanced features and optimizations
8. Additional broker support
9. Mobile responsiveness improvements

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Create an issue in the GitHub repository
- Include detailed information about the problem
- Provide sample PDFs if related to processing issues

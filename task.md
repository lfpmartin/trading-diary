# Task: Upload & Trades Features Implementation

## Planning
- [x] Review existing codebase
- [x] Write & approve implementation plan

## Backend
- [x] Extend [ImportLog](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/types/imports.ts#1-18) model (7 new columns)
- [x] Write SQLite migration script
- [x] Update [ImportLogResponse](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/backend/app/schemas/imports.py#5-24) Pydantic schema
- [x] Add `uploaded_by` form field to [imports.py](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/backend/app/api/imports.py) upload endpoint
- [x] Create [schemas/trades.py](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/backend/app/schemas/trades.py) with [UnifiedTradeResponse](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/backend/app/schemas/trades.py#6-34)
- [x] Add unified `GET /trades` endpoint to [trades.py](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/backend/app/api/trades.py)
- [x] Complete Options & SPOT PDF parser stubs + backfill [ImportLog](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/types/imports.ts#1-18)

## Frontend
- [x] Update [types/imports.ts](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/types/imports.ts) with new fields
- [x] Create [types/trades.ts](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/types/trades.ts)
- [x] Update [services/api.ts](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/services/api.ts) (getTrades, uploaded_by in upload)
- [x] Update [UploadPage.tsx](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/pages/Upload/UploadPage.tsx) table columns
- [x] Create [pages/Trades/TradesPage.tsx](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/pages/Trades/TradesPage.tsx)
- [x] Wire [TradesPage](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/pages/Trades/TradesPage.tsx#185-519) into [App.tsx](file:///c:/Users/Felipe/Documents/GitHub/trading-diary/frontend/src/App.tsx)

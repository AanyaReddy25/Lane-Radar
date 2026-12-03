# Lane Radar – Frontend

React (Vite) frontend for Lane Radar. It contains **no AI logic and no sample predictions**; every result comes from your FastAPI backend.

## Run locally
```bash
npm install
cp .env.example .env      # set VITE_API_BASE_URL to your FastAPI server
npm run dev               # http://localhost:5173
```
With no `VITE_API_BASE_URL`, the app shows a development placeholder and disables analysis.

## Backend contract (edit paths in `.env`, field names in `src/services/api.js`)
**POST `/analyze`** – `multipart/form-data`, file field `file`.
**POST `/recalculate`** – JSON:
```json
{"people_count":3,"trolley_count":4,"full_trolleys":1,"half_trolleys":2,"light_trolleys":1}
```
Both return:
```json
{"people_count":3,"trolley_count":4,"full_trolleys":1,"half_trolleys":2,"light_trolleys":1,
 "estimated_wait_minutes":12.5,"queue_category":"Medium","annotated_image":"data:image/jpeg;base64,..."}
```
`annotated_image` is needed on `/analyze` only. Non-2xx responses may include `{"detail": "..."}`, which is shown to the user.

## FastAPI CORS
```python
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
```

## Structure
`src/config.js` (config) · `src/services/api.js` (all backend calls) · `src/components/` (Welcome, Upload, Loading, Results, ReviewPanel, Recommendation, ...)

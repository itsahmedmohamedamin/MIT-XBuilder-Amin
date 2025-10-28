# MIT-HPI-XBUILDER - Architecture Analysis

## Project Overview

This is a **Sustainable Business Model Assistant** application that analyzes companies using either pitch decks (PDFs) or website URLs. It provides comprehensive business analysis including predictions, similar companies, business models, and business model canvas generation.

---

## 🏗️ Architecture Overview

### **Three-Tier Architecture:**
1. **Backend API (FastAPI)** - Port 8000
2. **Frontend Application (Flask)** - Port 5000  
3. **Database (MongoDB)** - Port 27017
4. **Reverse Proxy (Nginx)** - Ports 80/443

---

## 📦 Backend Structure

### **1. FastAPI Backend (`src/extraction/main.py`)**

**Port:** 8000  
**Purpose:** ML/AI processing, data extraction, and predictions

#### **Key Components:**

##### **Authentication System**
- JWT-based authentication using `jose` library
- OAuth2 with password flow
- Token expiration: 60 minutes
- Credentials stored in `config.ini`:
  - Username: `mithpi`
  - Password: `mithpi123`

##### **Core API Endpoints:**

```python
POST /token
- Authentication endpoint
- Returns JWT access token
- Required for all other endpoints

GET /url_master_data
- Extracts company data from website URL
- Parameters:
  * url: Company website URL
  * full_analysis: bool (default: False)
  * pipeline_configuration: WebsitePipelineConfiguration
  * use_rag: bool (default: False)
  * use_offline_data: bool (default: False)
- Uses wayback machine for historical data
- Returns: FeatureSet with company information

POST /pitch_deck_master_data
- Extracts company data from PDF pitch deck
- Parameters:
  * file: UploadFile (PDF)
  * full_analysis: bool (default: False)
  * pipeline_configuration: PitchPipelineConfiguration
  * use_rag: bool (default: False)
- Converts PDF to images using pdf2image
- Uses OCR (Tesseract) for text extraction
- Returns: FeatureSet with company information

POST /predict
- Generates business predictions
- Input: FeatureSet (company data)
- Returns: PredictionSet with:
  * innovativeness
  * scalability
  * competition_intensity
  * feasibility
  * environmental_sustainability
  * desirability
  * viability
  * success_score_llm
  * problem_solution_fit_score
  * success_score_ml
  * success_score_calculated
  * archetype classification
  * business models (Harvard, St. Gallen, Sustainable)
  * revenue and sales models
  * similar companies

POST /business_model_canvas
- Generates Business Model Canvas
- Input: feature_data + prediction_data
- Returns: BusinessModelCanvasSet with 9 building blocks:
  * key_partners
  * key_activities
  * key_resources
  * value_propositions
  * customer_relationships
  * channels
  * customer_segments
  * cost_structure
  * revenue_streams
```

##### **LLM Integration**
- **Current Model:** `Gemini25` (gemini-2.5-flash-preview-05-20)
- **Available Models:**
  - LLama3
  - LLava
  - Gemini15 (gemini-1.5-flash)
  - GPT4 (gpt-4o-mini)
  - Gemini25 (default)

##### **Data Processing Pipeline**

```
pitch_deck/ directory:
├── pipeline.py - Main orchestration
├── pitch_ocr.py - OCR processing using Tesseract
├── combine_images.py - Image preprocessing
└── images/ - Stored images

url/ directory:
├── pipeline.py - Website extraction orchestration
├── extractor.py - HTML/content extraction
├── screenshot.py - Website screenshots using Selenium
├── crunchbase_client.py - Crunchbase API integration
├── add_urls_to_mongo.py - MongoDB operations
└── dataset_collector.py - Data aggregation

common/ directory:
├── llm.py - LLM interaction wrapper (TextFeatureExtractor)
├── models.py - Pydantic/TypedDict models
├── utils.py - Utility functions
├── graph.py - Neo4j graph database operations
├── mongo_db_client.py - MongoDB client
├── output_postprocessor.py - Response formatting
└── paths.py - Path configurations
```

##### **Dependencies (Key Libraries):**
- **FastAPI** - Web framework
- **Uvicorn** - ASGI server
- **pdf2image** - PDF processing (requires Poppler)
- **pytesseract** - OCR (requires Tesseract)
- **Pillow** - Image processing
- **langchain** - LLM orchestration
- **google-generativeai** - Gemini integration
- **openai** - OpenAI API
- **chromadb** - Vector database for RAG
- **selenium** - Web scraping
- **beautifulsoup4** - HTML parsing
- **pymongo** - MongoDB driver
- **neo4j** - Graph database driver
- **tensorflow/keras** - ML models
- **scikit-learn** - ML utilities

---

### **2. Flask Frontend Application (`src/app.py`)**

**Port:** 5000  
**Purpose:** User interface, session management, and routing

#### **Key Features:**

##### **Session Management**
- Flask sessions store:
  - `json_path` - Path to company features JSON
  - `dendro_path` - Path to dendrogram (similar companies) JSON
  - `pdf_file_path` - Path to uploaded PDF

##### **Routes:**

```python
GET /
- Login page (currently just renders template, no auth)
- Template: login.html

GET /home
- Main upload page
- Upload pitch deck OR enter URL
- Template: home.html

POST /upload
- Processes uploaded file or URL
- Workflow:
  1. Get FastAPI token
  2. Call /pitch_deck_master_data or /url_master_data
  3. Call /predict with extracted data
  4. Call /business_model_canvas
  5. Combine all data
  6. Add hype cycle and archetype descriptions
  7. Create dendrogram for similar companies
  8. Save to outputs/ folder
  9. Store paths in session
  10. Redirect to /company_details

GET /company_details
- Display company information
- Show pitch deck and BMC documents
- Template: company_details.html

GET /similar_companies
- Display dendrogram of similar companies
- Interactive visualization with D3.js
- Template: similar_companies.html

GET /business_models
- Display business model information
- Shows archetypes, St. Gallen models
- Template: business_models.html

GET /models
- Display AI models information
- Template: models.html

GET /predictions
- Display prediction scores and explanations
- Shows success metrics
- Template: predictions.html

GET /business_model_canvas
- Display Business Model Canvas
- 9 building blocks visualization
- Template: business_model_canvas.html

GET /outputs/<filename>
- Serve JSON output files
- From outputs/ directory

GET /uploads/<filename>
- Serve uploaded PDF files
- From uploads/ directory

GET /api/dendrogram
- Dynamic dendrogram generation
- Parameters:
  * features: comma-separated feature list
  * top_n: number of similar companies (default: 2)
- Returns: JSON dendrogram data
```

##### **Business Logic (`src/model.py`):**

**Dendrogram Class:**
- Finds similar companies based on features
- Uses `sustainable_companies.csv` as reference dataset
- Similarity algorithms:
  - **Exact match:** sales_model, funding_stage, num_employees_enum
  - **Numeric similarity:** employee count, founders, etc.
  - **TF-IDF + Cosine similarity:** Text fields (descriptions)
  - **Fuzzy matching (rapidfuzz):** Categorical fields
- Configurable strictness levels for different fields

**8 Sustainable Business Archetypes:**
1. Maximize material and energy efficiency
2. Create value from waste
3. Substitute with renewables and natural processes
4. Deliver functionality rather than ownership
5. Adopt a stewardship role
6. Encourage Efficiency
7. Re-purpose the business for society/environment
8. Develop scale-up solutions

**Hype Cycle Categories:**
1. Innovation Trigger
2. Peak of Inflated Expectations
3. Trough of Disillusionment
4. Slope of Enlightenment
5. Plateau of Productivity

**Business Model Mappings:**
- St. Gallen Business Models (55 patterns)
- Harvard Business Models
- Sustainable Business Models

##### **Dependencies:**
- **Flask** - Web framework
- **requests** - HTTP client for FastAPI calls
- **pandas** - Data manipulation
- **scikit-learn** - TF-IDF vectorization
- **rapidfuzz** - Fuzzy string matching
- **numpy** - Numerical operations

---

## 🎨 Frontend Structure (Current)

### **Technology Stack:**
- **Template Engine:** Jinja2
- **CSS Framework:** Bootstrap 4.5.2
- **JavaScript:** Vanilla JS + jQuery 3.5.1
- **Icons:** Font Awesome 6.5.2
- **Visualization:** D3.js (for dendrogram)
- **PDF Generation:** jsPDF

### **Layout Structure:**

```
templates/
├── base.html          # Base template with navbar and sidebar
├── login.html         # Login page
├── home.html          # Upload page
├── company_details.html    # Company information
├── similar_companies.html  # Dendrogram visualization
├── business_models.html    # Business models display
├── models.html        # AI models information
├── predictions.html   # Prediction scores
└── business_model_canvas.html  # BMC visualization

static/
├── css/
│   ├── base.css
│   ├── home.css
│   ├── company_details.css
│   ├── similar_companies.css
│   ├── business_models.css
│   ├── models.css
│   ├── predictions.css
│   └── business_model_canvas.css
├── js/
│   ├── base.js        # Global functions, PDF generation
│   ├── home.js        # Upload logic
│   ├── company_details.js   # Company data display
│   ├── similar_companies.js # D3.js dendrogram
│   ├── business_models.js   # Business model display
│   ├── models.js      # Models display
│   ├── predictions.js # Predictions display
│   └── business_model_canvas.js # BMC display
└── images/
    ├── logo_transparent.png
    ├── favicon.png
    └── [various icons and images]
```

### **UI Components:**

#### **Navigation (base.html):**
- **Sidebar:** Fixed left sidebar (240px wide)
  - General section: Home, Business Models
  - My Company section (conditional):
    - Company Overview
    - Related Companies
    - Models
    - Predictions
    - Business Model Canvas
- **Top Navbar:** Logo and user icon
- **Loading Overlay:** Fullscreen spinner for async operations

#### **Home Page (home.html):**
- Two-column layout:
  - **Left:** Pitch Deck upload (PDF files)
  - **Right:** URL input
- **OR** separator between options
- Validation: Ensures only one input method
- Modal dialog if both provided
- Loading state on submit button

#### **Company Details (company_details.html):**
- **Left Column:**
  - Company name and logo
  - Editable fields:
    - Company URL
    - Solution description
    - Location
    - Industry focus
    - Founding year
    - Team size
    - Investment status
  - Save button
- **Right Column:**
  - Business Model Documents section:
    - Pitch Deck (view link)
    - Business Model Canvas (generated PDF)
  - X Builder AI Assistant section:
    - Business Model
    - Archetypes
    - Company Features
  - "Go to X Builder Assistant" button

#### **Similar Companies (similar_companies.html):**
- **Interactive Dendrogram:**
  - D3.js tree visualization
  - Root node: Current company
  - Child nodes: Feature categories
  - Leaf nodes: Similar companies
- **Feature Selection:**
  - Multi-select checkboxes for features:
    - Short description
    - Funding stage
    - Revenue model
    - Sales model
    - Number of employees
    - Industry type
    - Problem
  - "Update Dendrogram" button
  - Top N slider (2-10 companies)
- **Company Cards:**
  - Display similar companies in grid
  - Show: name, description, website, matching feature value

#### **Business Models (business_models.html):**
- Display archetype classification
- St. Gallen business model patterns
- Harvard business model framework
- Sustainable business model category
- Visual icons and descriptions

#### **Predictions (predictions.html):**
- **Score Cards:**
  - Innovativeness (1-100)
  - Scalability (1-100)
  - Competition Intensity (1-100)
  - Feasibility (1-100)
  - Environmental Sustainability (1-100)
  - Desirability (1-100)
  - Viability (1-100)
  - Success Score (LLM, ML, Calculated)
  - Problem-Solution Fit
- **Visual Indicators:**
  - Color-coded (red/yellow/green)
  - Progress bars
- **Explanations:** AI-generated reasoning for each score

#### **Business Model Canvas (business_model_canvas.html):**
- **9 Building Blocks Layout:**
  - Top row: Key Partners, Key Activities, Value Propositions, Customer Relationships, Customer Segments
  - Middle row: Key Resources (spans left), Channels (spans right)
  - Bottom row: Cost Structure (left half), Revenue Streams (right half)
- **Interactive:**
  - Editable fields
  - AI-generated suggestions
  - Explanations for each block
- **Export:** PDF download with jsPDF

---

## 📊 Data Flow

### **Complete Request Flow:**

```
1. USER uploads PDF/URL → Flask (/upload)
   ↓
2. Flask gets JWT token → FastAPI (/token)
   ↓
3. Flask sends data → FastAPI (/pitch_deck_master_data or /url_master_data)
   ↓
4. FastAPI processes:
   - PDF → images → OCR → text extraction
   - OR URL → scraping → HTML parsing
   ↓
5. FastAPI → LLM (Gemini 2.5) → FeatureSet extraction
   ↓
6. FastAPI returns FeatureSet → Flask
   ↓
7. Flask sends FeatureSet → FastAPI (/predict)
   ↓
8. FastAPI → LLM predictions → PredictionSet
   ↓
9. Flask combines data → sends to FastAPI (/business_model_canvas)
   ↓
10. FastAPI → LLM → BusinessModelCanvasSet
    ↓
11. Flask combines all data:
    - Add hype cycle descriptions
    - Add archetype details
    - Create dendrogram (similar companies from CSV)
    ↓
12. Flask saves:
    - features_{uuid}.json → outputs/
    - dendro_{random}.json → outputs/
    - {uuid}{filename}.pdf → uploads/
    ↓
13. Flask stores paths in session
    ↓
14. Redirect to /company_details
    ↓
15. User navigates through pages
    ↓
16. JavaScript fetches JSON files via:
    - /outputs/<filename>
    - /uploads/<filename>
    ↓
17. JavaScript renders data dynamically
```

### **Session Data:**
```javascript
{
  "json_path": "outputs/features_abc123.json",
  "dendro_path": "outputs/dendro_45678.json",
  "pdf_file_path": "uploads/xyz789file.pdf"
}
```

### **Example JSON Structure (features_*.json):**
```json
{
  "name": "Company Name",
  "website": "https://example.com",
  "short_summary": "Brief description...",
  "solution": "The solution to the problem...",
  "problem": "The problem being solved...",
  "locations": ["San Francisco, CA", "New York, NY"],
  "industry": "Technology",
  "cb_industry": "Software",
  "funding_stage": "seed",
  "employee_count": 25,
  "number_of_founders": 2,
  "has_already_customers": true,
  "has_free_tier": false,
  "product_features": ["Feature 1", "Feature 2"],
  "innovativeness": 85,
  "scalability": 90,
  "competition_intensity": 45,
  "feasibility": 80,
  "environmental_sustainability": 70,
  "desirability": 88,
  "viability": 82,
  "success_score_llm": 85,
  "success_score_ml": 83,
  "success_score_calculated": 84,
  "archetype": "Deliver functionality rather than ownership",
  "revenue_model": "subscription",
  "sales_model": "b2b",
  "st_gallen_business_model": "48 - Subscription",
  "product_hype_cycle_category": "slope of enlightenment",
  "similar_companies": ["Company A", "Company B", "Company C"],
  "similar_companies_urls": ["https://a.com", "https://b.com", "https://c.com"],
  "key_partners": ["Partner 1", "Partner 2"],
  "key_activities": ["Activity 1", "Activity 2"],
  "key_resources": ["Resource 1", "Resource 2"],
  "value_propositions": ["Proposition 1", "Proposition 2"],
  "customer_relationships": ["Relationship 1", "Relationship 2"],
  "channels": ["Channel 1", "Channel 2"],
  "customer_segments": ["Segment 1", "Segment 2"],
  "cost_structure": ["Cost 1", "Cost 2"],
  "revenue_streams": ["Stream 1", "Stream 2"],
  "hype_cycle": {
    "type_cycle": "slope of enlightenment",
    "description": "More instances of how the technology can benefit...",
    "graph_image": "static/images/4_Slope-Of-Enlightenment.png",
    "type_image": "static/images/triger.png"
  },
  "value_proposition": "Offering product access...",
  "value_creation": "Developing product-service systems...",
  "value_capture": "Recurring revenue from leasing..."
}
```

---

## 🗄️ Database Structure

### **MongoDB (Port 27017):**

**Database Name:** `mithpi_xbuilder`

**Collections:**
- `website_collection` - Website extraction results
- `website_gpt_collection` - GPT-processed website data
- `pitch_deck_collection` - Pitch deck extraction results
- `web_data_collection` - Raw web data
- `human_evaluation_collection` - Human evaluation feedback

**Connection URI:** `mongodb://localhost:27017` (local)

### **Neo4j (Graph Database):**
- Used for knowledge graph relationships
- Configuration in `config.ini` (currently empty)
- Integration in `src/extraction/common/graph.py`

### **Vector Database:**
- **ChromaDB** - For RAG (Retrieval Augmented Generation)
- Stores document embeddings
- Used when `use_rag=True` parameter

### **CSV Datasets:**
- `sustainable_companies.csv` - Reference dataset for similar companies (root directory)
- Contains columns:
  - name
  - short_description
  - funding_stage
  - num_founders
  - num_employees_enum
  - revenue_model
  - sales_model
  - industry_type
  - problem
  - website
  - And more...

---

## 🐳 Deployment Architecture

### **Docker Compose Setup:**

```yaml
services:
  mongodb:
    - Port: 27017
    - Volume: mongodb_data
    - Init script: mongodb-init.js
  
  backend:
    - Dockerfile: deploy/Dockerfile.backend
    - Port: 8000
    - Depends: mongodb
    - Volumes: uploads/, outputs/, config.ini
  
  frontend:
    - Dockerfile: deploy/Dockerfile.frontend
    - Port: 5000
    - Depends: backend
    - Volumes: uploads/, outputs/, config.ini
    - Env: API_URI=http://backend:8000
  
  nginx:
    - Ports: 80, 443
    - Depends: frontend, backend
    - Volumes: nginx.conf, ssl/, static/, uploads/, outputs/
    - Routes:
      * /api/ → backend:8000
      * /static/ → static files
      * /uploads/ → uploaded files
      * /outputs/ → output files
      * / → frontend:5000
  
  redis:
    - Port: 6379
    - Volume: redis_data
```

### **Nginx Configuration:**

```nginx
Upstream servers:
- backend:8000 (FastAPI)
- frontend:5000 (Flask)

Routes:
- /api/* → backend (rate limited: 10 req/s)
- /login → frontend (rate limited: 1 req/s)
- /static/* → static files (cached 1 year)
- /uploads/* → upload files (cached 1 hour)
- /outputs/* → output files (cached 1 hour)
- /* → frontend

Security:
- Force HTTPS redirect
- SSL/TLS 1.2, 1.3
- Security headers (X-Frame-Options, CSP, HSTS)
- Rate limiting
- Client max body size: 100MB
```

### **System Dependencies:**

**Backend Container:**
- Python 3.11
- Tesseract OCR (tesseract-ocr, tesseract-ocr-eng)
- Poppler (poppler-utils)
- OpenGL/Graphics libs (libgl1-mesa-glx, libglib2.0-0, libsm6)

**Frontend Container:**
- Python 3.11
- curl (for health checks)

---

## 🔑 Configuration Files

### **config.ini:**
```ini
[Database]
uri = mongodb://localhost:27017
db = mithpi_xbuilder
# Collections and export paths

[Flask]
secret_key = mithpi_xbuilder_secret_key_2024
upload_folder = uploads/
output_folder = outputs/

[API]
uri = http://localhost:8000
username = mithpi
password = mithpi123

[Google]
developer_api_key = [Gemini API Key]

[OpenAI]
api_key = [OpenAI API Key]

[Neo4J]
NEO4J_URI = 
NEO4J_USERNAME = 
NEO4J_PASSWORD = 

[Crunchbase]
api_key = 
```

---

## 📁 Directory Structure

```
MIT-HPI-XBUILDER/
├── src/
│   ├── __init__.py
│   ├── app.py                 # Flask frontend application
│   ├── model.py               # Business logic (Dendrogram, archetypes)
│   ├── extraction/            # FastAPI backend
│   │   ├── main.py           # FastAPI endpoints
│   │   ├── requirements.txt
│   │   ├── requirements_ba.txt
│   │   ├── common/           # Shared utilities
│   │   │   ├── llm.py        # LLM wrapper
│   │   │   ├── models.py     # Data models
│   │   │   ├── utils.py
│   │   │   ├── graph.py      # Neo4j
│   │   │   ├── mongo_db_client.py
│   │   │   └── output_postprocessor.py
│   │   ├── pitch_deck/       # PDF processing
│   │   │   ├── pipeline.py
│   │   │   ├── pitch_ocr.py
│   │   │   └── combine_images.py
│   │   └── url/              # Website processing
│   │       ├── pipeline.py
│   │       ├── extractor.py
│   │       ├── screenshot.py
│   │       └── crunchbase_client.py
│   ├── templates/            # Jinja2 templates
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── company_details.html
│   │   └── ...
│   └── static/               # Static assets
│       ├── css/
│       ├── js/
│       └── images/
├── deploy/                   # Deployment files
│   ├── docker-compose.yml
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── nginx.conf
│   ├── mongodb-init.js
│   └── setup-ec2.sh
├── uploads/                  # Uploaded PDFs
├── outputs/                  # Generated JSON files
├── files/                    # Sample PDFs
├── config.ini               # Configuration
├── requirements.txt         # Flask requirements
├── sustainable_companies.csv  # Reference dataset
└── poppler/                 # Poppler binaries (Windows)
```

---

## 🔄 API Integration Points

### **External APIs:**
1. **Google Gemini API**
   - Used for: LLM text generation, predictions
   - Configuration: `config.ini` → `[Google]` → `developer_api_key`
   - Model: gemini-2.5-flash-preview-05-20

2. **OpenAI API**
   - Backup LLM option
   - Configuration: `config.ini` → `[OpenAI]` → `api_key`
   - Model: gpt-4o-mini

3. **Crunchbase API**
   - Company data enrichment
   - Configuration: `config.ini` → `[Crunchbase]` → `api_key`
   - File: `src/extraction/url/crunchbase_client.py`

4. **Internet Archive Wayback Machine**
   - Historical website snapshots
   - No API key required
   - Used in URL pipeline

### **Internal API Communication:**
```
Flask (Frontend) → FastAPI (Backend)

Authentication:
POST /token
  Request: {"username": "mithpi", "password": "mithpi123"}
  Response: {"access_token": "JWT_TOKEN", "token_type": "bearer"}

All subsequent requests:
  Headers: {"Authorization": "Bearer JWT_TOKEN"}
```

---

## 🛡️ Security Considerations

### **Current Implementation:**
1. **JWT Authentication** - FastAPI endpoints protected
2. **Session Management** - Flask server-side sessions
3. **File Upload Validation** - Accepts .pdf, .doc, .docx, .ppt, .pptx
4. **Nginx Rate Limiting:**
   - API: 10 requests/second
   - Login: 1 request/second
5. **HTTPS Enforcement** - Redirect HTTP to HTTPS
6. **Security Headers** - CSP, HSTS, X-Frame-Options

### **Areas for Enhancement (for new frontend):**
1. **User Authentication** - Currently login page is just a template
2. **CORS Configuration** - Will need to configure for new frontend
3. **Input Sanitization** - Enhance for XSS prevention
4. **File Size Limits** - Currently 100MB in Nginx
5. **API Key Management** - Consider secrets manager

---

## 🎯 Key Features Summary

### **What the Application Does:**
1. ✅ **Analyzes Startups** from pitch decks or websites
2. ✅ **Extracts Features** using AI (company info, problem, solution, etc.)
3. ✅ **Predicts Success** using multiple models and metrics
4. ✅ **Classifies Business Models:**
   - 8 Sustainable Archetypes
   - 55 St. Gallen Patterns
   - Harvard Business Model Framework
   - Revenue & Sales Models
5. ✅ **Finds Similar Companies** using intelligent matching
6. ✅ **Generates Business Model Canvas** automatically
7. ✅ **Visualizes Data** with interactive dendrograms
8. ✅ **Tracks Hype Cycle** position for products
9. ✅ **Exports PDFs** of Business Model Canvas

---

## 🔌 Integration Points for New Frontend

### **What Your New Frontend Will Need:**

#### **1. Backend API Endpoints (FastAPI - Port 8000):**
All endpoints require JWT token in header:
```
Authorization: Bearer {token}
```

**Authentication:**
```http
POST /token
Content-Type: application/x-www-form-urlencoded

username=mithpi&password=mithpi123

→ Returns: {"access_token": "...", "token_type": "bearer"}
```

**Upload & Extract Data:**
```http
POST /pitch_deck_master_data
Authorization: Bearer {token}
Content-Type: multipart/form-data

file: <PDF file>
full_analysis: false
pipeline_configuration: "OCR And Images"
use_rag: false

→ Returns: {
  "meta_data": {...},
  "master_data": FeatureSet
}
```

```http
GET /url_master_data?url=https://example.com&full_analysis=false&pipeline_configuration=Text%20And%20HTML&use_rag=false
Authorization: Bearer {token}

→ Returns: {
  "meta_data": {...},
  "master_data": FeatureSet
}
```

**Generate Predictions:**
```http
POST /predict
Authorization: Bearer {token}
Content-Type: application/json

{
  "name": "Company Name",
  "short_summary": "...",
  "problem": "...",
  "solution": "...",
  ... (all FeatureSet fields)
}

→ Returns: PredictionSet (with all scores and explanations)
```

**Generate Business Model Canvas:**
```http
POST /business_model_canvas
Authorization: Bearer {token}
Content-Type: application/json

{
  "feature_data": {...},
  "prediction_data": {...}
}

→ Returns: BusinessModelCanvasSet (9 building blocks)
```

#### **2. Frontend Routes (Flask - Port 5000):**

If you want to reuse Flask backend for routing:
```http
GET /
GET /home
GET /company_details
GET /similar_companies
GET /business_models
GET /models
GET /predictions
GET /business_model_canvas

POST /upload
  - Handles file/URL upload
  - Calls FastAPI endpoints
  - Saves to outputs/
  - Manages session

GET /outputs/<filename>
GET /uploads/<filename>

GET /api/dendrogram?features=...&top_n=2
  - Dynamic dendrogram generation
```

**Or directly call FastAPI from your new frontend.**

#### **3. Data Models (TypeScript Interfaces):**

```typescript
interface FeatureSet {
  name?: string;
  website?: string;
  short_summary?: string;
  problem?: string;
  solution?: string;
  locations?: string[];
  industry?: string;
  cb_industry?: string;
  cb_company_type?: string;
  funding_stage?: string;
  employee_count?: number;
  number_of_founders?: number;
  has_already_customers?: boolean;
  has_free_tier?: boolean;
  product_features?: string[];
  product_category?: string;
  advise_for_success?: string;
}

interface PredictionSet {
  innovativeness?: number;
  scalability?: number;
  competition_intensity?: number;
  feasibility?: number;
  environmental_sustainability?: number;
  desirability?: number;
  viability?: number;
  success_score_llm?: number;
  success_score_ml?: number;
  success_score_calculated?: number;
  problem_solution_fit_score?: number;
  product_hype_cycle_category?: string;
  archetype?: string;
  revenue_model?: string;
  sales_model?: string;
  st_gallen_business_model?: string;
  harvard_business_model?: string;
  sustainable_business_model?: string;
  similar_companies?: string[];
  similar_companies_urls?: string[];
  // ... with _explanation fields for each
}

interface BusinessModelCanvasSet {
  key_partners?: string[];
  key_activities?: string[];
  key_resources?: string[];
  value_propositions?: string[];
  customer_relationships?: string[];
  channels?: string[];
  customer_segments?: string[];
  cost_structure?: string[];
  revenue_streams?: string[];
  // ... with _explanation arrays for each
}

interface CombinedData extends FeatureSet, PredictionSet, BusinessModelCanvasSet {
  hype_cycle?: {
    type_cycle: string;
    description: string;
    graph_image: string;
    type_image: string;
  };
  value_proposition?: string;
  value_creation?: string;
  value_capture?: string;
}
```

#### **4. State Management:**

Your new frontend should maintain:
```javascript
{
  // Authentication
  authToken: string,
  
  // Current company analysis
  currentCompany: {
    featureData: FeatureSet,
    predictionData: PredictionSet,
    businessModelCanvas: BusinessModelCanvasSet,
    combinedData: CombinedData,
    pdfPath: string,
    dendrogramData: DendrogramData
  },
  
  // UI State
  isLoading: boolean,
  currentPage: string,
  
  // Feature for dendrogram
  selectedFeatures: string[],
  topN: number
}
```

#### **5. File Handling:**

**Upload Flow:**
```javascript
// 1. Get token
const tokenResponse = await fetch('http://backend:8000/token', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: 'username=mithpi&password=mithpi123'
});
const { access_token } = await tokenResponse.json();

// 2. Upload file
const formData = new FormData();
formData.append('file', pdfFile);
formData.append('full_analysis', 'false');
formData.append('pipeline_configuration', 'OCR And Images');
formData.append('use_rag', 'false');

const extractResponse = await fetch('http://backend:8000/pitch_deck_master_data', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${access_token}` },
  body: formData
});
const { master_data } = await extractResponse.json();

// 3. Get predictions
const predictionResponse = await fetch('http://backend:8000/predict', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(master_data)
});
const predictions = await predictionResponse.json();

// 4. Get business model canvas
const bmcResponse = await fetch('http://backend:8000/business_model_canvas', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    feature_data: master_data,
    prediction_data: predictions
  })
});
const bmc = await bmcResponse.json();

// 5. Combine and use
const combinedData = { ...master_data, ...predictions, ...bmc };
```

#### **6. Similar Companies Dendrogram:**

**Option A:** Use Flask endpoint (recommended for easier integration):
```javascript
const response = await fetch(`/api/dendrogram?features=funding_stage,revenue_model&top_n=3`);
const dendrogramData = await response.json();
```

**Option B:** Implement similarity algorithm in your frontend:
- Load `sustainable_companies.csv`
- Implement matching logic from `src/model.py` → `Dendrogram.find_most_similar_for_each_property`

#### **7. Static Assets:**

**Current location:** `src/static/`

**Your options:**
1. **Reuse existing assets** - Copy `src/static/images/` to your new frontend
2. **Serve via Nginx** - Already configured to serve `/static/*`
3. **Bundle in your app** - Include in your build process

**Important images:**
- Logo: `logo_transparent.png`
- Hype cycle graphs: `1_innovation-trigger.png` through `5_Plateau-Of-Productivity.png`
- Industry icons: `1-Effiency.png` through `8-Scalability.png`
- UI icons: Various in `static/images/`

---

## 📝 Data Reference

### **Archetype IDs:**
```
0: Maximize material and energy efficiency
1: Create value from waste
2: Substitute with renewables and natural processes
3: Deliver functionality rather than ownership
4: Adopt a stewardship role
5: Encourage Efficiency
6: Re-purpose the business for society/environment
7: Develop scale-up solutions
```

### **Hype Cycle Categories:**
```
"innovation trigger"
"peak of inflated expectations"
"trough of disillusionment"
"slope of enlightenment"
"plateau of productivity"
```

### **Funding Stages:**
```
"seed"
"early_stage_venture"
"late_stage_venture"
"private_equity"
```

### **Sales Models:**
```
"b2b"
"b2c"
"b2b2c"
"marketplace"
```

### **Employee Ranges:**
```
"c_00001_00010": "1-10"
"c_00011_00050": "11-50"
"c_00051_00100": "51-100"
"c_00101_00250": "101-250"
"c_00251_00500": "251-500"
"c_00501_01000": "501-1000"
"c_01001_05000": "1001-5000"
"c_05001_10000": "5001-10000"
"c_10001_max": "10001+"
```

---

## 🚀 Performance Considerations

### **Current Bottlenecks:**
1. **PDF Processing** - Can take 30-60 seconds for large decks
   - pdf2image conversion
   - OCR processing
   - LLM analysis

2. **LLM API Calls** - Sequential calls add latency
   - Feature extraction: ~10-20 seconds
   - Predictions: ~15-30 seconds
   - Business Model Canvas: ~10-20 seconds
   - **Total: ~35-70 seconds**

3. **Dendrogram Generation** - CPU intensive for large datasets
   - TF-IDF vectorization
   - Cosine similarity calculations
   - Fuzzy matching

### **Optimization Strategies for New Frontend:**
1. **Show Progress Indicators** - Multi-step progress bar
2. **Chunked Updates** - Show partial results as they arrive
3. **WebSocket Connection** - Real-time updates from backend
4. **Caching** - Cache analysis results by hash of input
5. **Background Jobs** - Queue long-running tasks (Celery/Redis)
6. **Lazy Loading** - Load dendrogram only when viewing similar companies
7. **Client-Side Rendering** - Render visualizations in browser

---

## 🔧 Development Environment

### **Local Development:**

**Start Backend:**
```bash
cd src/extraction
python main.py
# Runs on http://localhost:8000
```

**Start Frontend:**
```bash
cd src
python -m app
# or
flask run
# Runs on http://localhost:5000
```

**Start MongoDB:**
```bash
mongod --dbpath ./data
# Runs on localhost:27017
```

### **Environment Variables:**
```bash
# Flask
FLASK_APP=src.app
FLASK_ENV=development

# MongoDB
MONGODB_URI=mongodb://localhost:27017/mithpi_xbuilder

# Paths
UPLOAD_FOLDER=uploads/
OUTPUT_FOLDER=outputs/

# API
API_URI=http://localhost:8000
```

---

## 📊 Testing Endpoints

### **Test Authentication:**
```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=mithpi&password=mithpi123"
```

### **Test URL Extraction:**
```bash
TOKEN="your_token_here"
curl -X GET "http://localhost:8000/url_master_data?url=https://airbnb.com&full_analysis=false&pipeline_configuration=Text%20Only&use_rag=false" \
  -H "Authorization: Bearer $TOKEN"
```

### **Test File Upload:**
```bash
TOKEN="your_token_here"
curl -X POST http://localhost:8000/pitch_deck_master_data \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@/path/to/pitch.pdf" \
  -F "full_analysis=false" \
  -F "pipeline_configuration=OCR And Images" \
  -F "use_rag=false"
```

---

## 🎨 UI/UX Patterns (Current Frontend)

### **Color Scheme:**
- Primary: Bootstrap primary (blue)
- Success: Green
- Warning: Yellow/Orange
- Danger: Red
- Backgrounds: White, light grays
- Sidebar: White with hover states
- Active sections: Blue highlight

### **Layout:**
- **Desktop:** Fixed sidebar (240px) + main content (fluid)
- **Responsive:** Bootstrap grid system
- **Typography:** System fonts, Bootstrap defaults
- **Icons:** Font Awesome 6.5.2
- **Spacing:** Bootstrap spacing utilities

### **Interactions:**
- **Loading States:** Spinner overlays
- **Form Validation:** Client-side + inline errors
- **Modals:** Bootstrap modals for confirmations
- **Tooltips:** (not currently implemented, but can add)
- **Animations:** (minimal, mostly CSS transitions)

### **Visualizations:**
- **Dendrogram:** D3.js tree layout (vertical)
- **Scores:** Progress bars with color coding
- **BMC:** Grid layout with cards
- **Hype Cycle:** Static images with descriptions

---

## 🔮 Future Enhancements (Suggestions)

### **For Backend:**
1. ✨ **Async Processing** - Use Celery/RQ for background jobs
2. ✨ **Caching Layer** - Redis for API response caching
3. ✨ **Batch Processing** - Analyze multiple companies at once
4. ✨ **Webhooks** - Notify on completion of analysis
5. ✨ **GraphQL API** - Alternative to REST for flexible queries
6. ✨ **Model Versioning** - Track different LLM model versions
7. ✨ **A/B Testing** - Compare different prompts/models

### **For Frontend:**
1. 🎨 **Real-time Updates** - WebSocket for live progress
2. 🎨 **Advanced Filtering** - Filter similar companies by criteria
3. 🎨 **Comparison View** - Compare multiple companies side-by-side
4. 🎨 **Export Options** - CSV, Excel, PDF reports
5. 🎨 **Collaboration** - Share analyses with team members
6. 🎨 **History** - View past analyses
7. 🎨 **Dashboard** - Overview of all analyzed companies
8. 🎨 **Dark Mode** - Toggle dark/light theme
9. 🎨 **Mobile App** - Native iOS/Android apps
10. 🎨 **AI Chat** - Ask questions about the analysis

---

## 📞 Support & Documentation

### **Key Files to Reference:**
1. **Backend API:** `src/extraction/main.py`
2. **Data Models:** `src/extraction/common/models.py`
3. **Business Logic:** `src/model.py`
4. **Frontend Routes:** `src/app.py`
5. **Config:** `config.ini`
6. **Deployment:** `deploy/docker-compose.yml`, `deploy/nginx.conf`

### **Useful Commands:**
```bash
# View logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Restart services
docker-compose restart backend
docker-compose restart frontend

# View running containers
docker ps

# Check Nginx config
docker exec xbuilder-nginx nginx -t

# Access MongoDB
docker exec -it xbuilder-mongodb mongosh

# View Python packages
docker exec xbuilder-backend pip list
```

---

## 🎯 Quick Start for New Frontend Integration

### **Minimal Integration Steps:**

1. **Setup Authentication:**
   ```javascript
   const token = await getAuthToken('mithpi', 'mithpi123');
   ```

2. **Create Upload Form:**
   ```jsx
   <form onSubmit={handleUpload}>
     <input type="file" accept=".pdf" />
     <input type="text" placeholder="Or enter URL" />
     <button type="submit">Analyze</button>
   </form>
   ```

3. **Process Upload:**
   ```javascript
   const masterData = await uploadAndExtract(file, token);
   const predictions = await getPredictions(masterData, token);
   const bmc = await getBusinessModelCanvas(masterData, predictions, token);
   const combined = { ...masterData, ...predictions, ...bmc };
   ```

4. **Display Results:**
   ```jsx
   <CompanyDetails data={combined} />
   <PredictionsView scores={predictions} />
   <BusinessModelCanvas data={bmc} />
   <SimilarCompanies company={combined} />
   ```

5. **Handle State:**
   ```javascript
   const [currentAnalysis, setCurrentAnalysis] = useState(null);
   const [loading, setLoading] = useState(false);
   const [error, setError] = useState(null);
   ```

---

## 📚 Glossary

- **FeatureSet**: Company information extracted from PDF/URL
- **PredictionSet**: AI-generated predictions and classifications
- **BusinessModelCanvasSet**: 9 building blocks of BMC
- **Dendrogram**: Tree visualization of similar companies
- **Archetype**: One of 8 sustainable business model categories
- **Hype Cycle**: Technology adoption lifecycle position
- **St. Gallen**: Business model pattern framework (55 patterns)
- **RAG**: Retrieval Augmented Generation (using vector DB)
- **OCR**: Optical Character Recognition (Tesseract)
- **TF-IDF**: Term Frequency-Inverse Document Frequency (text similarity)

---

## 🏁 Conclusion

This application is a **comprehensive business analysis platform** that combines:
- 🤖 **AI/ML** (Gemini 2.5, OpenAI)
- 📊 **Data Science** (scikit-learn, pandas)
- 🌐 **Web Technologies** (FastAPI, Flask, React-ready)
- 🗄️ **Databases** (MongoDB, Neo4j, ChromaDB)
- 🐳 **DevOps** (Docker, Nginx)

The **backend is well-structured** and ready for a modern frontend. All API endpoints are documented and working. The data flow is clear and the models are well-defined.

When integrating your new frontend:
1. **Focus on the FastAPI endpoints** (`/token`, `/pitch_deck_master_data`, `/url_master_data`, `/predict`, `/business_model_canvas`)
2. **Reuse the data models** (FeatureSet, PredictionSet, BusinessModelCanvasSet)
3. **Implement the same workflow** (upload → extract → predict → BMC → display)
4. **Consider keeping Flask** as a backend-for-frontend (BFF) layer to handle sessions and file management
5. **Or go direct to FastAPI** from your new frontend (recommended for SPA)

**Good luck with the integration! 🚀**

---

*Document Generated: 2025-10-10*  
*Architecture Analysis for MIT-HPI-XBUILDER*





# API Quick Reference Guide

## 🔐 Authentication

### Get Access Token
```http
POST http://localhost:8000/token
Content-Type: application/x-www-form-urlencoded

username=mithpi&password=mithpi123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Token Expiration:** 60 minutes

---

## 📤 Upload & Extract

### Extract from Pitch Deck (PDF)
```http
POST http://localhost:8000/pitch_deck_master_data
Authorization: Bearer {access_token}
Content-Type: multipart/form-data

file: [PDF file]
full_analysis: false (optional)
pipeline_configuration: "OCR And Images" (optional)
use_rag: false (optional)
```

**Pipeline Configuration Options:**
- `"OCR And Images"` (default) - Uses OCR + image analysis
- `"OCR Only"` - Text extraction only
- `"Images Only"` - Visual analysis only

**Response:**
```json
{
  "meta_data": {
    "llm_type": "Gemini25",
    "input_type": "pitch_deck",
    "extraction_time": "2025-10-10T12:34:56"
  },
  "master_data": {
    "name": "Company Name",
    "website": "https://example.com",
    "short_summary": "Brief company description",
    "problem": "The problem being solved",
    "solution": "The solution offered",
    "industry": "Technology",
    "cb_industry": "Software",
    "funding_stage": "seed",
    "employee_count": 25,
    "number_of_founders": 2,
    "has_already_customers": true,
    "has_free_tier": false,
    "product_features": ["Feature 1", "Feature 2"],
    "locations": ["San Francisco, CA"],
    "product_category": "SaaS",
    "advise_for_success": "AI-generated advice..."
  }
}
```

### Extract from Website URL
```http
GET http://localhost:8000/url_master_data
Authorization: Bearer {access_token}

Query Parameters:
  url: https://example.com (required)
  full_analysis: false (optional)
  pipeline_configuration: "Text Only" (optional)
  use_rag: false (optional)
  use_offline_data: false (optional)
```

**Pipeline Configuration Options:**
- `"Text Only"` (default) - Text extraction only
- `"Text And Screenshot"` - Text + visual analysis
- `"Text And HTML"` - Text + HTML structure analysis

**Response:** Same format as pitch deck extraction

---

## 🔮 Generate Predictions

### Get Business Predictions
```http
POST http://localhost:8000/predict
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "name": "Company Name",
  "short_summary": "...",
  "problem": "...",
  "solution": "...",
  "industry": "Technology",
  "funding_stage": "seed",
  "employee_count": 25,
  "number_of_founders": 2,
  "has_already_customers": true,
  "product_features": ["Feature 1", "Feature 2"]
}
```

**Request Body:** Any FeatureSet object (from previous extraction)

**Response:**
```json
{
  "archetype": "Deliver functionality rather than ownership",
  "archetype_explanation": "This company provides...",
  
  "competition_intensity": 45,
  "competition_intensity_explanation": "The market has...",
  
  "desirability": 88,
  "desirability_explanation": "Customers desire this because...",
  
  "environmental_sustainability": 70,
  "environmental_sustainability_explanation": "The environmental impact...",
  
  "feasibility": 80,
  "feasibility_explanation": "This solution is feasible because...",
  
  "harvard_business_model": "Subscription Model",
  "harvard_business_model_explanation": "The company follows...",
  
  "innovativeness": 85,
  "innovativeness_explanation": "The innovation level is high due to...",
  
  "problem_solution_fit_score": 87,
  "problem_solution_fit_score_explanation": "The solution fits the problem...",
  
  "product_hype_cycle_category": "slope of enlightenment",
  "product_hype_cycle_category_explanation": "The technology is at...",
  
  "revenue_model": "subscription",
  "revenue_model_explanation": "The company generates revenue through...",
  
  "sales_model": "b2b",
  "sales_model_explanation": "The company sells to...",
  
  "scalability": 90,
  "scalability_explanation": "The business can scale because...",
  
  "similar_companies": ["Airbnb", "Uber", "WeWork"],
  "similar_companies_explanation": ["Similar marketplace model", "Platform approach", "Asset-light model"],
  "similar_companies_urls": ["https://airbnb.com", "https://uber.com", "https://wework.com"],
  
  "st_gallen_business_model": "48 - Subscription",
  "st_gallen_business_model_explanation": "Following the subscription pattern...",
  
  "success_score_calculated": 84,
  "success_score_llm": 85,
  "success_score_ml": 83,
  "success_score_llm_explanation": "The overall success potential...",
  
  "sustainable_business_model": "Functionality over Ownership",
  "sustainable_business_model_explanation": "The sustainable approach...",
  
  "viability": 82,
  "viability_explanation": "The business is viable because...",
  
  "innovativeness_score_mapping": "High",
  "scalability_score_mapping": "High",
  "competition_intensity_score_mapping": "Medium",
  "feasibility_score_mapping": "High",
  "environmental_sustainability_score_mapping": "High",
  "desirability_score_mapping": "High",
  "viability_score_mapping": "High",
  "success_score_llm_score_mapping": "High",
  "problem_solution_fit_score_score_mapping": "High"
}
```

**Score Ranges:**
- All scores: 1-100
- Score Mapping: "Low" (1-33), "Medium" (34-66), "High" (67-100)

---

## 🎨 Generate Business Model Canvas

### Create BMC
```http
POST http://localhost:8000/business_model_canvas
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "feature_data": {
    "name": "Company Name",
    "solution": "...",
    "problem": "...",
    ...
  },
  "prediction_data": {
    "revenue_model": "subscription",
    "sales_model": "b2b",
    "archetype": "...",
    ...
  }
}
```

**Request Body:**
- `feature_data`: FeatureSet object
- `prediction_data`: PredictionSet object

**Response:**
```json
{
  "channels": ["Website", "Mobile App", "API"],
  "channels_explanation": [
    "Direct sales through website",
    "Mobile app for user engagement",
    "API for integrations"
  ],
  
  "cost_structure": ["Cloud Infrastructure", "Engineering Salaries", "Marketing"],
  "cost_structure_explanation": [
    "AWS hosting costs",
    "Team compensation",
    "Customer acquisition"
  ],
  
  "customer_relationships": ["Self-Service", "Automated Support", "Community"],
  "customer_relationships_explanation": [
    "Users can self-serve through platform",
    "Chatbot provides 24/7 support",
    "Active user community forum"
  ],
  
  "customer_segments": ["SMBs", "Enterprise", "Developers"],
  "customer_segments_explanation": [
    "Small to medium businesses",
    "Large corporations",
    "Individual developers"
  ],
  
  "key_activities": ["Product Development", "Customer Support", "Marketing"],
  "key_activities_explanation": [
    "Continuous feature development",
    "Responsive customer service",
    "Content marketing and SEO"
  ],
  
  "key_partners": ["Cloud Providers", "Payment Processors", "Technology Partners"],
  "key_partners_explanation": [
    "AWS for infrastructure",
    "Stripe for payments",
    "Integration partners"
  ],
  
  "key_resources": ["Technology Platform", "Brand", "Team"],
  "key_resources_explanation": [
    "Proprietary software platform",
    "Strong brand recognition",
    "Experienced team"
  ],
  
  "revenue_streams": ["Subscription Fees", "Enterprise Licenses", "API Usage"],
  "revenue_streams_explanation": [
    "Monthly subscription plans",
    "Annual enterprise contracts",
    "Pay-per-use API calls"
  ],
  
  "value_propositions": ["Easy to Use", "Cost Effective", "Scalable"],
  "value_propositions_explanation": [
    "Intuitive user interface",
    "Lower cost than alternatives",
    "Grows with business needs"
  ]
}
```

---

## 🌐 Frontend Routes (Flask - Port 5000)

### HTML Pages

```http
GET http://localhost:5000/
# Login page

GET http://localhost:5000/home
# Upload page (PDF or URL)

GET http://localhost:5000/company_details
# Company overview page
# Requires: session['json_path']

GET http://localhost:5000/similar_companies
# Similar companies dendrogram
# Requires: session['json_path'] or query param 'json_path'

GET http://localhost:5000/business_models
# Business model archetypes
# Requires: session['json_path']

GET http://localhost:5000/models
# AI models information
# Requires: session['json_path']

GET http://localhost:5000/predictions
# Prediction scores
# Requires: session['json_path']

GET http://localhost:5000/business_model_canvas
# Business Model Canvas
# Requires: session['json_path']
```

### Data Endpoints

```http
POST http://localhost:5000/upload
Content-Type: multipart/form-data

file: [PDF file] (optional)
url: https://example.com (optional)
```
**Note:** Provide either file OR url, not both

**Process:**
1. Validates input
2. Gets FastAPI token
3. Calls FastAPI endpoints (extract → predict → BMC)
4. Combines data
5. Generates dendrogram
6. Saves to `outputs/` folder
7. Stores paths in session
8. Redirects to `/company_details`

**Session Data Set:**
- `session['json_path']` - Path to features JSON
- `session['dendro_path']` - Path to dendrogram JSON
- `session['pdf_file_path']` - Path to uploaded PDF (if applicable)

```http
GET http://localhost:5000/api/dendrogram
Query Parameters:
  features: short_description,funding_stage,revenue_model (comma-separated)
  top_n: 2 (default)
```

**Response:** Dendrogram JSON
```json
{
  "name": "Company Name",
  "children": [
    {
      "name": "funding stage",
      "children": [
        {
          "name": "Similar Company 1",
          "short_description": "...",
          "feature_value": "seed",
          "website": "https://..."
        },
        {
          "name": "Similar Company 2",
          "short_description": "...",
          "feature_value": "seed",
          "website": "https://..."
        }
      ]
    },
    {
      "name": "revenue model",
      "children": [...]
    }
  ],
  "similar_companies": ["Company A", "Company B", "Company C"]
}
```

### File Serving

```http
GET http://localhost:5000/outputs/<filename>
# Serves JSON files from outputs/ directory
# Example: /outputs/features_abc123.json

GET http://localhost:5000/uploads/<filename>
# Serves uploaded PDF files from uploads/ directory
# Example: /uploads/xyz789pitch.pdf
```

---

## 📊 Data Types Reference

### FeatureSet (Input for /predict)
```typescript
{
  name?: string;
  website?: string;
  short_summary?: string;
  problem?: string;
  solution?: string;
  advise_for_success?: string;
  locations?: string[];
  industry?: string;
  cb_industry?: string;
  cb_company_type?: string;
  product_category?: string;
  product_features?: string[];
  funding_stage?: string; // "seed", "early_stage_venture", "late_stage_venture", "private_equity"
  employee_count?: number;
  number_of_founders?: number;
  has_already_customers?: boolean;
  has_free_tier?: boolean;
}
```

### PredictionSet (Output from /predict)
```typescript
{
  // Scores (1-100)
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
  
  // Score Mappings ("Low", "Medium", "High")
  innovativeness_score_mapping?: string;
  scalability_score_mapping?: string;
  competition_intensity_score_mapping?: string;
  feasibility_score_mapping?: string;
  environmental_sustainability_score_mapping?: string;
  desirability_score_mapping?: string;
  viability_score_mapping?: string;
  success_score_llm_score_mapping?: string;
  problem_solution_fit_score_score_mapping?: string;
  
  // Explanations
  innovativeness_explanation?: string;
  scalability_explanation?: string;
  competition_intensity_explanation?: string;
  feasibility_explanation?: string;
  environmental_sustainability_explanation?: string;
  desirability_explanation?: string;
  viability_explanation?: string;
  success_score_llm_explanation?: string;
  problem_solution_fit_score_explanation?: string;
  
  // Classifications
  archetype?: string;
  archetype_explanation?: string;
  product_hype_cycle_category?: string;
  product_hype_cycle_category_explanation?: string;
  
  // Business Models
  harvard_business_model?: string;
  harvard_business_model_explanation?: string;
  st_gallen_business_model?: string;
  st_gallen_business_model_explanation?: string;
  sustainable_business_model?: string;
  sustainable_business_model_explanation?: string;
  
  // Revenue & Sales
  revenue_model?: string;
  revenue_model_explanation?: string;
  sales_model?: string;
  sales_model_explanation?: string;
  
  // Similar Companies
  similar_companies?: string[];
  similar_companies_explanation?: string[];
  similar_companies_urls?: string[];
}
```

### BusinessModelCanvasSet (Output from /business_model_canvas)
```typescript
{
  key_partners?: string[];
  key_partners_explanation?: string[];
  
  key_activities?: string[];
  key_activities_explanation?: string[];
  
  key_resources?: string[];
  key_resources_explanation?: string[];
  
  value_propositions?: string[];
  value_propositions_explanation?: string[];
  
  customer_relationships?: string[];
  customer_relationships_explanation?: string[];
  
  channels?: string[];
  channels_explanation?: string[];
  
  customer_segments?: string[];
  customer_segments_explanation?: string[];
  
  cost_structure?: string[];
  cost_structure_explanation?: string[];
  
  revenue_streams?: string[];
  revenue_streams_explanation?: string[];
}
```

---

## 🔄 Complete Workflow Example

### JavaScript/TypeScript Example

```javascript
// Step 1: Authenticate
async function getAuthToken() {
  const response = await fetch('http://localhost:8000/token', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: 'username=mithpi&password=mithpi123'
  });
  const data = await response.json();
  return data.access_token;
}

// Step 2: Upload and Extract
async function extractFromPDF(file, token) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('full_analysis', 'false');
  formData.append('pipeline_configuration', 'OCR And Images');
  formData.append('use_rag', 'false');
  
  const response = await fetch('http://localhost:8000/pitch_deck_master_data', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`
    },
    body: formData
  });
  
  const data = await response.json();
  return data.master_data;
}

// Step 3: Get Predictions
async function getPredictions(featureData, token) {
  const response = await fetch('http://localhost:8000/predict', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(featureData)
  });
  
  return await response.json();
}

// Step 4: Get Business Model Canvas
async function getBusinessModelCanvas(featureData, predictionData, token) {
  const response = await fetch('http://localhost:8000/business_model_canvas', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      feature_data: featureData,
      prediction_data: predictionData
    })
  });
  
  return await response.json();
}

// Complete Flow
async function analyzeCompany(pdfFile) {
  try {
    // 1. Get token
    const token = await getAuthToken();
    
    // 2. Extract features
    const features = await extractFromPDF(pdfFile, token);
    console.log('Features extracted:', features);
    
    // 3. Get predictions
    const predictions = await getPredictions(features, token);
    console.log('Predictions generated:', predictions);
    
    // 4. Get BMC
    const bmc = await getBusinessModelCanvas(features, predictions, token);
    console.log('Business Model Canvas generated:', bmc);
    
    // 5. Combine all data
    const completeAnalysis = {
      ...features,
      ...predictions,
      ...bmc
    };
    
    return completeAnalysis;
  } catch (error) {
    console.error('Analysis failed:', error);
    throw error;
  }
}

// Usage
const fileInput = document.getElementById('pdfFile');
fileInput.addEventListener('change', async (e) => {
  const file = e.target.files[0];
  if (file) {
    const analysis = await analyzeCompany(file);
    displayResults(analysis);
  }
});
```

### Python Example

```python
import requests
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
USERNAME = "mithpi"
PASSWORD = "mithpi123"

def get_auth_token() -> str:
    """Get JWT authentication token"""
    response = requests.post(
        f"{BASE_URL}/token",
        data={"username": USERNAME, "password": PASSWORD}
    )
    response.raise_for_status()
    return response.json()["access_token"]

def extract_from_pdf(pdf_path: str, token: str) -> Dict[str, Any]:
    """Extract features from PDF pitch deck"""
    headers = {"Authorization": f"Bearer {token}"}
    
    with open(pdf_path, 'rb') as f:
        files = {"file": f}
        params = {
            "full_analysis": False,
            "pipeline_configuration": "OCR And Images",
            "use_rag": False
        }
        
        response = requests.post(
            f"{BASE_URL}/pitch_deck_master_data",
            headers=headers,
            files=files,
            params=params
        )
    
    response.raise_for_status()
    return response.json()["master_data"]

def get_predictions(feature_data: Dict[str, Any], token: str) -> Dict[str, Any]:
    """Get business predictions"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        headers=headers,
        json=feature_data
    )
    
    response.raise_for_status()
    return response.json()

def get_business_model_canvas(
    feature_data: Dict[str, Any],
    prediction_data: Dict[str, Any],
    token: str
) -> Dict[str, Any]:
    """Generate Business Model Canvas"""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{BASE_URL}/business_model_canvas",
        headers=headers,
        json={
            "feature_data": feature_data,
            "prediction_data": prediction_data
        }
    )
    
    response.raise_for_status()
    return response.json()

def analyze_company(pdf_path: str) -> Dict[str, Any]:
    """Complete company analysis workflow"""
    # 1. Authenticate
    token = get_auth_token()
    
    # 2. Extract features
    features = extract_from_pdf(pdf_path, token)
    print("Features extracted")
    
    # 3. Get predictions
    predictions = get_predictions(features, token)
    print("Predictions generated")
    
    # 4. Get BMC
    bmc = get_business_model_canvas(features, predictions, token)
    print("Business Model Canvas generated")
    
    # 5. Combine
    return {**features, **predictions, **bmc}

# Usage
if __name__ == "__main__":
    analysis = analyze_company("files/Airbnb.pdf")
    print(f"Company: {analysis['name']}")
    print(f"Success Score: {analysis['success_score_calculated']}")
    print(f"Archetype: {analysis['archetype']}")
```

---

## ⚡ Rate Limits (Nginx)

- **API Endpoints:** 10 requests/second (burst: 20)
- **Login Endpoint:** 1 request/second (burst: 5)

**Response when rate limited:**
```json
{
  "detail": "Too Many Requests"
}
```
**Status Code:** 429

---

## 🐛 Error Responses

### Authentication Error (401)
```json
{
  "detail": "Could not validate credentials"
}
```

### Validation Error (422)
```json
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### Server Error (500)
```json
{
  "detail": "Could not process the provided data."
}
```

### File Processing Error (500)
```json
{
  "detail": "Error converting PDF to images: ..."
}
```

---

## 🔧 Configuration

### Backend URL
```
Development: http://localhost:8000
Production: https://your-domain.com/api
```

### Frontend URL
```
Development: http://localhost:5000
Production: https://your-domain.com
```

### Timeouts
- **Connection:** 30 seconds
- **Read:** 30 seconds
- **Send:** 30 seconds

### Max File Size
- **Nginx:** 100 MB
- **FastAPI:** Unlimited (constrained by Nginx)

---

## 📝 Notes

1. **Token Expiration:** Tokens expire after 60 minutes. Implement refresh logic in production.
2. **Session Storage:** Flask uses server-side sessions. Consider Redis for production.
3. **File Storage:** Uploaded files and outputs are stored locally. Consider S3/cloud storage for production.
4. **LLM Processing:** Analysis takes 30-90 seconds. Implement loading indicators.
5. **CORS:** Configure CORS headers in FastAPI for frontend integration.

---

## 🚀 Production Considerations

### Environment Variables
```bash
# Backend
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
MONGODB_URI=mongodb://...
NEO4J_URI=...

# Security
JWT_SECRET_KEY=...
FLASK_SECRET_KEY=...

# Services
API_BASE_URL=https://api.yourdomain.com
FRONTEND_URL=https://yourdomain.com
```

### CORS Configuration (FastAPI)
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

*Quick Reference Guide - MIT-HPI-XBUILDER*  
*Generated: 2025-10-10*





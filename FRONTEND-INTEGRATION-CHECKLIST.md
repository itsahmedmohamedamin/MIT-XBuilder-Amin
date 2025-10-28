# Frontend Integration Checklist

This checklist will help you integrate your new frontend with the existing backend.

---

## 📋 Pre-Integration Assessment

### ✅ Backend Review
- [ ] Read `ARCHITECTURE-ANALYSIS.md` completely
- [ ] Review `API-QUICK-REFERENCE.md` for endpoint details
- [ ] Test all API endpoints using Postman/Insomnia
- [ ] Verify backend is running on port 8000
- [ ] Verify Flask app is running on port 5000 (if keeping)
- [ ] Check MongoDB connection (port 27017)
- [ ] Confirm Gemini API key is configured in `config.ini`

### ✅ Frontend Technology Stack Decision
- [ ] Choose framework: React / Vue / Angular / Svelte / Next.js
- [ ] Choose state management: Redux / Zustand / Context API / Pinia
- [ ] Choose UI library: Material-UI / Ant Design / Chakra UI / Tailwind
- [ ] Choose HTTP client: Axios / Fetch API / React Query
- [ ] Choose routing: React Router / Vue Router / Next.js routing
- [ ] Choose data visualization: D3.js / Recharts / Chart.js / Plotly

---

## 🏗️ Setup Phase

### ✅ Project Initialization
- [ ] Create new frontend project
- [ ] Install dependencies
- [ ] Setup ESLint/Prettier
- [ ] Configure TypeScript (recommended)
- [ ] Setup Git repository (separate or monorepo)
- [ ] Create `.env` files for environment variables

### ✅ Environment Configuration
```bash
# .env.development
REACT_APP_API_URL=http://localhost:8000
REACT_APP_FLASK_URL=http://localhost:5000
REACT_APP_AUTH_USERNAME=mithpi
REACT_APP_AUTH_PASSWORD=mithpi123

# .env.production
REACT_APP_API_URL=https://api.yourdomain.com
REACT_APP_FLASK_URL=https://yourdomain.com
REACT_APP_AUTH_USERNAME=your_production_username
REACT_APP_AUTH_PASSWORD=your_production_password
```

### ✅ CORS Configuration
- [ ] Add CORS middleware to FastAPI (`src/extraction/main.py`)
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 💻 Core Development

### ✅ Authentication Module

#### Create Auth Service
- [ ] Implement `getAuthToken()` function
- [ ] Store token in localStorage/sessionStorage
- [ ] Implement token expiration handling (60 min)
- [ ] Create axios/fetch interceptor for auth header
- [ ] Handle 401 errors (token refresh/re-login)

```typescript
// services/auth.service.ts
export interface AuthToken {
  access_token: string;
  token_type: string;
}

export const authService = {
  async login(username: string, password: string): Promise<AuthToken> {
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await fetch(`${API_URL}/token`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData.toString()
    });
    
    if (!response.ok) throw new Error('Authentication failed');
    return response.json();
  },
  
  getToken(): string | null {
    return localStorage.getItem('auth_token');
  },
  
  setToken(token: string): void {
    localStorage.setItem('auth_token', token);
    localStorage.setItem('token_timestamp', Date.now().toString());
  },
  
  clearToken(): void {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('token_timestamp');
  },
  
  isTokenExpired(): boolean {
    const timestamp = localStorage.getItem('token_timestamp');
    if (!timestamp) return true;
    const elapsed = Date.now() - parseInt(timestamp);
    return elapsed > 60 * 60 * 1000; // 60 minutes
  }
};
```

#### Create HTTP Client
- [ ] Setup axios instance with interceptors
- [ ] Add request interceptor to attach token
- [ ] Add response interceptor for error handling

```typescript
// services/http.client.ts
import axios from 'axios';
import { authService } from './auth.service';

const httpClient = axios.create({
  baseURL: process.env.REACT_APP_API_URL,
  timeout: 120000, // 2 minutes for long-running operations
});

httpClient.interceptors.request.use(
  (config) => {
    const token = authService.getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

httpClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      authService.clearToken();
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default httpClient;
```

### ✅ Data Type Definitions

- [ ] Create TypeScript interfaces for all data models
- [ ] Match backend Pydantic models exactly

```typescript
// types/company.types.ts

export interface FeatureSet {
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
  funding_stage?: 'seed' | 'early_stage_venture' | 'late_stage_venture' | 'private_equity';
  employee_count?: number;
  number_of_founders?: number;
  has_already_customers?: boolean;
  has_free_tier?: boolean;
}

export interface PredictionSet {
  // Scores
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
  
  // Score Mappings
  innovativeness_score_mapping?: 'Low' | 'Medium' | 'High';
  scalability_score_mapping?: 'Low' | 'Medium' | 'High';
  // ... add all other _score_mapping fields
  
  // Explanations
  innovativeness_explanation?: string;
  scalability_explanation?: string;
  // ... add all other _explanation fields
  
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

export interface BusinessModelCanvasSet {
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

export interface CompanyAnalysis extends FeatureSet, PredictionSet, BusinessModelCanvasSet {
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

export interface DendrogramNode {
  name: string;
  short_description?: string;
  feature_value?: string;
  website?: string;
  children?: DendrogramNode[];
}

export interface DendrogramData {
  name: string;
  children: DendrogramNode[];
  similar_companies: string[];
}
```

### ✅ API Service Layer

- [ ] Create API service for each backend endpoint
- [ ] Implement error handling
- [ ] Add loading states

```typescript
// services/analysis.service.ts
import httpClient from './http.client';
import { FeatureSet, PredictionSet, BusinessModelCanvasSet, CompanyAnalysis } from '../types';

export const analysisService = {
  async extractFromPDF(
    file: File,
    options = {
      full_analysis: false,
      pipeline_configuration: 'OCR And Images',
      use_rag: false
    }
  ): Promise<FeatureSet> {
    const formData = new FormData();
    formData.append('file', file);
    Object.entries(options).forEach(([key, value]) => {
      formData.append(key, value.toString());
    });
    
    const response = await httpClient.post('/pitch_deck_master_data', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    
    return response.data.master_data;
  },
  
  async extractFromURL(
    url: string,
    options = {
      full_analysis: false,
      pipeline_configuration: 'Text Only',
      use_rag: false,
      use_offline_data: false
    }
  ): Promise<FeatureSet> {
    const response = await httpClient.get('/url_master_data', {
      params: { url, ...options }
    });
    
    return response.data.master_data;
  },
  
  async getPredictions(featureData: FeatureSet): Promise<PredictionSet> {
    const response = await httpClient.post('/predict', featureData);
    return response.data;
  },
  
  async getBusinessModelCanvas(
    featureData: FeatureSet,
    predictionData: PredictionSet
  ): Promise<BusinessModelCanvasSet> {
    const response = await httpClient.post('/business_model_canvas', {
      feature_data: featureData,
      prediction_data: predictionData
    });
    
    return response.data;
  },
  
  async analyzeCompany(input: File | string): Promise<CompanyAnalysis> {
    // Get auth token first
    const token = authService.getToken();
    if (!token || authService.isTokenExpired()) {
      const auth = await authService.login(
        process.env.REACT_APP_AUTH_USERNAME!,
        process.env.REACT_APP_AUTH_PASSWORD!
      );
      authService.setToken(auth.access_token);
    }
    
    // Extract features
    const features = input instanceof File
      ? await this.extractFromPDF(input)
      : await this.extractFromURL(input);
    
    // Get predictions
    const predictions = await this.getPredictions(features);
    
    // Get BMC
    const bmc = await this.getBusinessModelCanvas(features, predictions);
    
    // Combine
    return { ...features, ...predictions, ...bmc };
  }
};
```

### ✅ State Management

- [ ] Setup global state (Redux/Zustand/Context)
- [ ] Create slices/stores for:
  - Authentication
  - Company Analysis
  - UI State (loading, errors)

```typescript
// store/analysisStore.ts (Example using Zustand)
import create from 'zustand';
import { CompanyAnalysis } from '../types';

interface AnalysisState {
  currentAnalysis: CompanyAnalysis | null;
  isLoading: boolean;
  error: string | null;
  setAnalysis: (analysis: CompanyAnalysis) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearAnalysis: () => void;
}

export const useAnalysisStore = create<AnalysisState>((set) => ({
  currentAnalysis: null,
  isLoading: false,
  error: null,
  setAnalysis: (analysis) => set({ currentAnalysis: analysis, error: null }),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error, isLoading: false }),
  clearAnalysis: () => set({ currentAnalysis: null, error: null })
}));
```

---

## 🎨 UI Components Development

### ✅ Layout Components
- [ ] `Layout` - Main app layout
- [ ] `Sidebar` - Navigation sidebar
- [ ] `Header` - Top navigation bar
- [ ] `Footer` - Footer (if needed)

### ✅ Page Components
- [ ] `LoginPage` - Authentication page
- [ ] `HomePage` - Upload/input page
- [ ] `CompanyDetailsPage` - Company overview
- [ ] `PredictionsPage` - Prediction scores
- [ ] `BusinessModelsPage` - Business model classification
- [ ] `SimilarCompaniesPage` - Dendrogram visualization
- [ ] `BusinessModelCanvasPage` - BMC visualization
- [ ] `ModelsPage` - AI models information

### ✅ Feature Components

#### Upload Form
- [ ] File upload with drag-and-drop
- [ ] URL input field
- [ ] Validation (file OR URL, not both)
- [ ] Progress indicator
- [ ] Error handling

```tsx
// components/UploadForm.tsx
import React, { useState } from 'react';
import { analysisService } from '../services/analysis.service';
import { useAnalysisStore } from '../store/analysisStore';

export const UploadForm: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [url, setUrl] = useState('');
  const { setAnalysis, setLoading, setError } = useAnalysisStore();
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!file && !url) {
      setError('Please provide either a PDF file or a URL');
      return;
    }
    
    if (file && url) {
      setError('Please provide only one input method');
      return;
    }
    
    try {
      setLoading(true);
      const input = file || url;
      const analysis = await analysisService.analyzeCompany(input);
      setAnalysis(analysis);
      // Navigate to results page
    } catch (error) {
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* Implementation */}
    </form>
  );
};
```

#### Prediction Scores Display
- [ ] Score cards for each metric
- [ ] Color-coded indicators (red/yellow/green)
- [ ] Progress bars
- [ ] Expandable explanations
- [ ] Export functionality

#### Business Model Canvas
- [ ] 9-block grid layout
- [ ] Editable fields
- [ ] Tooltip explanations
- [ ] Export to PDF
- [ ] Print functionality

#### Dendrogram Visualization
- [ ] D3.js tree chart
- [ ] Feature selection checkboxes
- [ ] Top N slider
- [ ] Interactive nodes (click to view company)
- [ ] Zoom and pan
- [ ] Export as image

### ✅ Shared Components
- [ ] `LoadingSpinner` - Loading indicator
- [ ] `ErrorMessage` - Error display
- [ ] `ScoreCard` - Reusable score display
- [ ] `Modal` - Modal dialog
- [ ] `Tooltip` - Information tooltips
- [ ] `Button` - Styled buttons
- [ ] `Input` - Form inputs
- [ ] `Card` - Content cards

---

## 🔄 Data Flow Implementation

### ✅ Upload & Analysis Flow
1. [ ] User uploads PDF or enters URL
2. [ ] Validate input
3. [ ] Show loading state
4. [ ] Call `analysisService.analyzeCompany()`
5. [ ] Store result in state
6. [ ] Navigate to results page
7. [ ] Display success message

### ✅ Navigation Flow
- [ ] Implement routing
- [ ] Protected routes (require analysis data)
- [ ] Breadcrumbs
- [ ] Back/forward navigation
- [ ] Deep linking support

### ✅ Error Handling
- [ ] Network errors
- [ ] API errors (4xx, 5xx)
- [ ] Validation errors
- [ ] Timeout errors
- [ ] Display user-friendly messages
- [ ] Retry mechanisms

---

## 📊 Visualization Integration

### ✅ Dendrogram (D3.js)
- [ ] Install D3.js dependencies
- [ ] Create dendrogram component
- [ ] Implement tree layout
- [ ] Add interactivity (hover, click)
- [ ] Add zoom/pan functionality
- [ ] Style nodes based on data
- [ ] Add legends

### ✅ Score Charts
- [ ] Choose charting library
- [ ] Create score visualization components
- [ ] Implement radar chart for scores
- [ ] Bar charts for comparisons
- [ ] Pie charts for distributions

### ✅ Hype Cycle Visualization
- [ ] Display hype cycle graph
- [ ] Highlight current position
- [ ] Show description
- [ ] Add animation (optional)

---

## 🎨 Styling & Theming

### ✅ Design System
- [ ] Define color palette
- [ ] Define typography scale
- [ ] Define spacing system
- [ ] Define breakpoints
- [ ] Create theme configuration

### ✅ Responsive Design
- [ ] Mobile layout (< 768px)
- [ ] Tablet layout (768px - 1024px)
- [ ] Desktop layout (> 1024px)
- [ ] Test on multiple devices
- [ ] Optimize images for different sizes

### ✅ Accessibility
- [ ] Semantic HTML
- [ ] ARIA labels
- [ ] Keyboard navigation
- [ ] Color contrast (WCAG AA)
- [ ] Screen reader testing

---

## 🧪 Testing

### ✅ Unit Tests
- [ ] Test API service functions
- [ ] Test utility functions
- [ ] Test data transformations
- [ ] Test validation logic

### ✅ Integration Tests
- [ ] Test complete analysis flow
- [ ] Test authentication flow
- [ ] Test error scenarios
- [ ] Test with mock API

### ✅ E2E Tests
- [ ] Test user journeys (Cypress/Playwright)
- [ ] Test file upload
- [ ] Test URL submission
- [ ] Test navigation
- [ ] Test data display

### ✅ Performance Tests
- [ ] Measure bundle size
- [ ] Lighthouse audit
- [ ] Load time optimization
- [ ] Image optimization

---

## 🚀 Deployment Preparation

### ✅ Build Configuration
- [ ] Configure build scripts
- [ ] Optimize production build
- [ ] Setup environment variables
- [ ] Configure proxy (if needed)

### ✅ Static Assets
- [ ] Copy static images from `src/static/images/`
- [ ] Optimize image sizes
- [ ] Setup CDN (optional)
- [ ] Configure asset paths

### ✅ Docker Integration
- [ ] Create Dockerfile for frontend
- [ ] Update docker-compose.yml
- [ ] Test Docker build locally
- [ ] Configure nginx for SPA routing

```dockerfile
# Dockerfile.frontend-new
FROM node:18-alpine as build

WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### ✅ Nginx Configuration for SPA
```nginx
server {
  listen 80;
  root /usr/share/nginx/html;
  index index.html;
  
  location / {
    try_files $uri $uri/ /index.html;
  }
  
  location /api {
    proxy_pass http://backend:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
  }
}
```

---

## 🔧 Integration with Existing System

### ✅ Option 1: Replace Flask Frontend Completely
- [ ] Remove Flask templates (`src/templates/`)
- [ ] Remove Flask static files (`src/static/`)
- [ ] Keep Flask for session management (optional)
- [ ] Update nginx to route to new frontend
- [ ] Migrate any server-side logic to frontend

### ✅ Option 2: Hybrid Approach
- [ ] Keep Flask for backend-for-frontend (BFF)
- [ ] New frontend calls Flask endpoints
- [ ] Flask handles sessions, file uploads
- [ ] Flask proxies to FastAPI
- [ ] Gradual migration path

### ✅ Option 3: Direct to FastAPI
- [ ] Frontend calls FastAPI directly
- [ ] Remove Flask dependency
- [ ] Handle authentication in frontend
- [ ] Handle file uploads in frontend
- [ ] Update docker-compose.yml

**Recommended:** Option 3 (Direct to FastAPI) for maximum flexibility

---

## 📝 Documentation

### ✅ Code Documentation
- [ ] Add JSDoc/TSDoc comments
- [ ] Document complex functions
- [ ] Add README for frontend
- [ ] Create component documentation

### ✅ User Documentation
- [ ] User guide
- [ ] FAQ
- [ ] Troubleshooting guide
- [ ] API documentation (if public)

---

## ✅ Pre-Launch Checklist

### Security
- [ ] Environment variables secured
- [ ] No hardcoded secrets
- [ ] HTTPS enforced
- [ ] CORS configured correctly
- [ ] Input validation
- [ ] XSS prevention
- [ ] CSRF protection (if needed)

### Performance
- [ ] Bundle size < 500KB (gzipped)
- [ ] First contentful paint < 2s
- [ ] Time to interactive < 5s
- [ ] Lazy loading implemented
- [ ] Code splitting configured

### Browser Support
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile browsers tested

### Monitoring
- [ ] Error tracking (Sentry, etc.)
- [ ] Analytics (Google Analytics, etc.)
- [ ] Performance monitoring
- [ ] User behavior tracking

---

## 🎯 Post-Integration Tasks

### ✅ Optimization
- [ ] Code review
- [ ] Performance optimization
- [ ] Bundle size reduction
- [ ] Image optimization
- [ ] Caching strategy

### ✅ User Feedback
- [ ] Gather user feedback
- [ ] Fix bugs
- [ ] Improve UX
- [ ] Add requested features

### ✅ Maintenance
- [ ] Setup CI/CD pipeline
- [ ] Automated testing
- [ ] Dependency updates
- [ ] Security patches

---

## 📞 Support Resources

### Documentation
- `ARCHITECTURE-ANALYSIS.md` - Complete system architecture
- `API-QUICK-REFERENCE.md` - API endpoints reference
- Backend code: `src/app.py`, `src/extraction/main.py`
- Data models: `src/extraction/common/models.py`

### Testing Endpoints
Use the Python/JavaScript examples in `API-QUICK-REFERENCE.md` to test each endpoint.

### Common Issues
1. **CORS errors:** Add CORS middleware to FastAPI
2. **Token expiration:** Implement token refresh
3. **Long processing times:** Add progress indicators
4. **File upload size:** Check Nginx client_max_body_size

---

## ✨ Nice-to-Have Features

### Future Enhancements
- [ ] Real-time collaboration
- [ ] Company comparison tool
- [ ] Historical analysis tracking
- [ ] Export to various formats (PDF, Excel, PowerPoint)
- [ ] AI chat assistant
- [ ] Custom report generation
- [ ] Email notifications
- [ ] Webhook integrations
- [ ] API for third-party integrations
- [ ] Mobile app
- [ ] Dark mode
- [ ] Multi-language support

---

## 🎉 Launch Checklist

- [ ] All core features working
- [ ] All tests passing
- [ ] Documentation complete
- [ ] Security audit passed
- [ ] Performance benchmarks met
- [ ] Browser testing complete
- [ ] User acceptance testing done
- [ ] Production environment ready
- [ ] Monitoring configured
- [ ] Backup strategy in place
- [ ] Rollback plan prepared
- [ ] Team training complete

---

**Ready to integrate? Start with the Pre-Integration Assessment and work through each section systematically!**

*Frontend Integration Checklist - MIT-HPI-XBUILDER*  
*Generated: 2025-10-10*







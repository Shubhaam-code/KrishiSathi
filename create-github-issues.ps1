# PowerShell Script to Create GitHub Issues from ISSUES.md
# KrishiSathi AI Project

Write-Host "🚀 Starting GitHub Issues Creation..." -ForegroundColor Green
Write-Host ""

# Array of all issues with their details
$issues = @(
    # Nayansi Anand - 8 Issues
    @{
        title = "Create comprehensive literature review document for AI in Agriculture"
        body = @"
Create a detailed literature review document covering:
- Existing AI-based agriculture platforms (Plantix, Agrio, Farmonaut, etc.)
- Crop disease detection techniques and datasets
- Yield prediction models and approaches
- Fertilizer recommendation systems
- Weather-based advisory systems
- Market intelligence platforms

**Acceptance Criteria:**
- [ ] Document covers all major research areas
- [ ] Minimum 25-30 research papers reviewed
- [ ] Comparison table of existing solutions
- [ ] Research gaps identified
- [ ] References properly cited (IEEE format)
- [ ] Added to `/docs/literature-review.md`

**Branch:** ``feature/literature-review-docs``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "documentation,research,high-priority"
        assignee = "nayansi-anand"
    },
    @{
        title = "Setup comprehensive documentation structure for KrishiSathi AI"
        body = @"
Create a well-organized documentation structure including:
- `/docs` folder setup
- README templates
- API documentation structure
- User guides outline
- Technical documentation framework

**Acceptance Criteria:**
- [ ] `/docs` folder created with subdirectories
- [ ] README.md updated with documentation links
- [ ] Templates created for each doc type
- [ ] Documentation guidelines added
- [ ] Table of contents created

**Branch:** ``feature/docs-structure``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "documentation"
        assignee = "nayansi-anand"
    },
    @{
        title = "Research and document datasets for ML models"
        body = @"
Research and document available datasets for:
- PlantVillage dataset for disease detection
- Indian crop yield historical data
- Soil health data sources
- Weather data APIs
- AGMARKNET market data

**Acceptance Criteria:**
- [ ] Dataset sources documented with links
- [ ] Data format and structure documented
- [ ] Access methods noted
- [ ] Data preprocessing requirements listed
- [ ] Added to `/docs/datasets.md`

**Branch:** ``feature/dataset-research``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "research,data,ml"
        assignee = "nayansi-anand"
    },
    @{
        title = "Conduct detailed competitor analysis of agricultural platforms"
        body = @"
Analyze existing agricultural platforms:
- Feature comparison matrix
- Technology stack analysis
- Pricing models
- User feedback analysis
- Gaps and opportunities

**Acceptance Criteria:**
- [ ] At least 8-10 platforms analyzed
- [ ] Comparison matrix created
- [ ] SWOT analysis for each
- [ ] Recommendations documented
- [ ] Added to `/docs/competitor-analysis.md`

**Branch:** ``feature/competitor-analysis``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "research,analysis"
        assignee = "nayansi-anand"
    },
    @{
        title = "Design API documentation template and structure"
        body = @"
Create comprehensive API documentation template:
- Endpoint documentation format
- Request/response examples
- Authentication documentation
- Error handling documentation
- API versioning guidelines

**Acceptance Criteria:**
- [ ] Template created with examples
- [ ] Swagger/OpenAPI specification setup
- [ ] Authentication flow documented
- [ ] Error codes documented
- [ ] Added to `/docs/api-documentation-template.md`

**Branch:** ``feature/api-docs-template``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "documentation,api"
        assignee = "nayansi-anand"
    },
    @{
        title = "Research and document IoT sensor options for soil moisture monitoring"
        body = @"
Research IoT hardware options:
- Capacitive vs resistive soil moisture sensors
- ESP32 alternatives (ESP8266, Arduino)
- Communication protocols (MQTT, HTTP)
- Power consumption analysis
- Cost-benefit analysis

**Acceptance Criteria:**
- [ ] Sensor comparison table created
- [ ] Microcontroller options documented
- [ ] Protocol pros/cons listed
- [ ] Cost analysis included
- [ ] Recommendations provided
- [ ] Added to `/docs/iot-hardware-research.md`

**Branch:** ``feature/iot-research``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "research,iot,hardware"
        assignee = "nayansi-anand"
    },
    @{
        title = "Develop user personas and user journey maps for farmers"
        body = @"
Create detailed user personas:
- Small farmer persona
- Marginal farmer persona
- User journey from crop planning to selling
- Pain points identification
- Feature prioritization based on user needs

**Acceptance Criteria:**
- [ ] 3-4 detailed personas created
- [ ] User journey maps designed
- [ ] Pain points documented
- [ ] Feature mapping completed
- [ ] Added to `/docs/user-research.md`

**Branch:** ``feature/user-personas``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "research,ux,documentation"
        assignee = "nayansi-anand"
    },
    @{
        title = "Research and document technology stack decisions with justifications"
        body = @"
Document technology choices with detailed justification:
- Frontend framework selection (React vs React Native vs Flutter)
- Backend framework (FastAPI vs Flask vs Django)
- Database choices (PostgreSQL vs MongoDB)
- ML framework selection
- Cloud platform options

**Acceptance Criteria:**
- [ ] Each technology choice justified
- [ ] Alternatives compared
- [ ] Pros/cons documented
- [ ] Scalability considerations noted
- [ ] Added to `/docs/technology-stack-decision.md`

**Branch:** ``feature/tech-stack-research``

**Assignee:** Nayansi Anand (24MEI10051)
"@
        labels = "research,documentation,architecture"
        assignee = "nayansi-anand"
    },

    # Alok Nath Singh - 7 Issues
    @{
        title = "Setup comprehensive testing framework for backend and ML models"
        body = @"
Setup testing infrastructure:
- pytest for backend API testing
- unittest for ML model testing
- Test coverage tools (coverage.py)
- CI/CD integration for automated testing
- Test data fixtures

**Acceptance Criteria:**
- [ ] pytest configured
- [ ] Test directory structure created (`/tests`)
- [ ] Sample test cases written
- [ ] Coverage reporting setup
- [ ] CI/CD integration added
- [ ] Documentation in `/docs/testing-guide.md`

**Branch:** ``feature/testing-framework``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "testing,infrastructure,high-priority"
        assignee = "alok-singh"
    },
    @{
        title = "Develop performance benchmarking suite for ML models"
        body = @"
Create benchmarking tools to measure:
- Disease detection model accuracy, precision, recall
- Yield prediction MAE, RMSE, R²
- Fertilizer recommendation accuracy
- API response times
- Database query performance

**Acceptance Criteria:**
- [ ] Benchmarking scripts created
- [ ] Performance metrics defined
- [ ] Automated testing scripts
- [ ] Results visualization
- [ ] Added to `/tests/benchmarks/`

**Branch:** ``feature/performance-benchmarks``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "testing,ml,performance"
        assignee = "alok-singh"
    },
    @{
        title = "Create data validation pipeline for input data quality"
        body = @"
Implement data validation:
- Input data validation schemas
- Image quality checks (blur, lighting, size)
- Soil data range validation
- Weather data integrity checks
- Error handling and logging

**Acceptance Criteria:**
- [ ] Validation schemas defined (Pydantic)
- [ ] Image quality checker implemented
- [ ] Data range validators created
- [ ] Error handling implemented
- [ ] Tests written
- [ ] Added to `/src/validators/`

**Branch:** ``feature/data-validation``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "data,testing,validation"
        assignee = "alok-singh"
    },
    @{
        title = "Implement profit estimation and cost analysis module"
        body = @"
Develop profit estimation module:
- Cultivation cost calculator
- Revenue estimation based on yield and market price
- Profit/loss calculation
- Comparative analysis (traditional vs AI-assisted)
- Visualization charts

**Acceptance Criteria:**
- [ ] Cost calculator implemented
- [ ] Revenue calculator implemented
- [ ] Profit analysis logic completed
- [ ] API endpoints created
- [ ] Unit tests written
- [ ] Added to `/src/modules/profit_analysis/`

**Branch:** ``feature/profit-analysis``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "feature,analytics,backend"
        assignee = "alok-singh"
    },
    @{
        title = "Implement comprehensive logging and monitoring infrastructure"
        body = @"
Setup logging and monitoring:
- Structured logging (JSON format)
- Log levels (DEBUG, INFO, WARNING, ERROR)
- Request/response logging
- ML model prediction logging
- Error tracking setup

**Acceptance Criteria:**
- [ ] Logging framework configured (Python logging)
- [ ] Log rotation setup
- [ ] Structured logging implemented
- [ ] Error tracking integrated
- [ ] Documentation added
- [ ] Added to `/src/utils/logging.py`

**Branch:** ``feature/logging-monitoring``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "infrastructure,monitoring,devops"
        assignee = "alok-singh"
    },
    @{
        title = "Create data visualization dashboard for results and analytics"
        body = @"
Create visualization dashboard:
- Yield prediction charts
- Disease detection confidence graphs
- Market price trends
- Profit/loss comparisons
- Dashboard layout design

**Acceptance Criteria:**
- [ ] Chart components created
- [ ] Dashboard layout designed
- [ ] Real-time data integration
- [ ] Export functionality added
- [ ] Responsive design
- [ ] Added to `/frontend/src/components/Dashboard/`

**Branch:** ``feature/visualization-dashboard``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "frontend,visualization,analytics"
        assignee = "alok-singh"
    },
    @{
        title = "Develop end-to-end integration tests for complete workflow"
        body = @"
Create integration tests:
- End-to-end user flow testing
- API integration tests
- Database integration tests
- ML model integration tests
- IoT sensor mock integration

**Acceptance Criteria:**
- [ ] Integration test scenarios defined
- [ ] Test scripts written
- [ ] Mock data created
- [ ] CI/CD integration
- [ ] Test documentation
- [ ] Added to `/tests/integration/`

**Branch:** ``feature/integration-tests``

**Assignee:** Alok Nath Singh (24BCE10653)
"@
        labels = "testing,integration,high-priority"
        assignee = "alok-singh"
    },

    # Sudhanshu Singh - 7 Issues
    @{
        title = "Setup secure JWT-based authentication and authorization"
        body = @"
Implement JWT authentication:
- User registration and login
- JWT token generation and validation
- Token refresh mechanism
- Role-based access control (RBAC)
- Secure password hashing (bcrypt)

**Acceptance Criteria:**
- [ ] JWT auth endpoints created (`/auth/register`, `/auth/login`)
- [ ] Token generation implemented
- [ ] Token validation middleware
- [ ] Password hashing setup
- [ ] RBAC implemented
- [ ] Tests written
- [ ] Added to `/src/auth/`

**Branch:** ``feature/jwt-authentication``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "security,authentication,high-priority"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Configure HTTPS and implement security headers"
        body = @"
Implement security best practices:
- HTTPS configuration
- Security headers (CORS, CSP, HSTS)
- Rate limiting
- Input sanitization
- SQL injection prevention

**Acceptance Criteria:**
- [ ] HTTPS configured
- [ ] Security headers implemented
- [ ] Rate limiting added
- [ ] Input validation enhanced
- [ ] Security documentation
- [ ] Added to `/src/middleware/security.py`

**Branch:** ``feature/https-security``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "security,infrastructure,devops"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Setup data encryption for sensitive information"
        body = @"
Implement encryption:
- Database field encryption for sensitive data
- API communication encryption
- File storage encryption for images
- Key management setup
- Environment variable security

**Acceptance Criteria:**
- [ ] Encryption library integrated
- [ ] Sensitive fields encrypted
- [ ] Key management implemented
- [ ] Decryption logic added
- [ ] Tests written
- [ ] Added to `/src/security/encryption.py`

**Branch:** ``feature/data-encryption``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "security,data,encryption"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Configure GitHub Actions CI/CD pipeline for automated deployment"
        body = @"
Setup CI/CD pipeline:
- GitHub Actions workflow configuration
- Automated testing on PR
- Linting and code quality checks
- Automated deployment to staging
- Docker image building and publishing

**Acceptance Criteria:**
- [ ] `.github/workflows/` configured
- [ ] Test automation setup
- [ ] Linting (black, flake8) integrated
- [ ] Deployment workflow created
- [ ] Documentation added
- [ ] `.github/workflows/ci-cd.yml` created

**Branch:** ``feature/cicd-pipeline``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "devops,ci-cd,infrastructure"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Create Docker containers for application deployment"
        body = @"
Create Docker setup:
- Dockerfile for backend
- Dockerfile for ML models
- Docker Compose configuration
- Multi-stage builds for optimization
- Container orchestration setup

**Acceptance Criteria:**
- [ ] Dockerfile created for backend
- [ ] Dockerfile created for ML service
- [ ] docker-compose.yml configured
- [ ] Environment variables setup
- [ ] Documentation added
- [ ] Added to root directory

**Branch:** ``feature/docker-setup``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "devops,docker,infrastructure"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Setup API rate limiting to prevent abuse"
        body = @"
Implement rate limiting:
- Request rate limiting per user
- IP-based throttling
- Endpoint-specific limits
- Rate limit headers
- Redis integration for distributed limiting

**Acceptance Criteria:**
- [ ] Rate limiting middleware implemented
- [ ] Redis setup for rate limit storage
- [ ] Different limits for different endpoints
- [ ] Rate limit exceeded response
- [ ] Tests written
- [ ] Added to `/src/middleware/rate_limit.py`

**Branch:** ``feature/rate-limiting``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "security,api,backend"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Implement automated database backup and recovery system"
        body = @"
Create backup system:
- Automated daily backups
- Backup rotation policy
- Recovery procedures
- Backup encryption
- Backup monitoring and alerts

**Acceptance Criteria:**
- [ ] Backup scripts created
- [ ] Cron job or scheduler setup
- [ ] Recovery procedure documented
- [ ] Backup testing performed
- [ ] Monitoring setup
- [ ] Added to `/scripts/backup/`

**Branch:** ``feature/database-backup``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "devops,database,infrastructure"
        assignee = "sudhanshu-singh"
    },

    # Shivam Singh - 5 Issues
    @{
        title = "Create RESTful API architecture with FastAPI"
        body = @"
Design and implement backend architecture:
- FastAPI project structure
- Route organization
- Middleware setup
- Error handling framework
- API versioning strategy

**Acceptance Criteria:**
- [ ] Project structure created (`/src/api/`)
- [ ] Main FastAPI app configured
- [ ] Router modules created
- [ ] Error handling implemented
- [ ] API documentation (Swagger) setup
- [ ] README for backend added

**Branch:** ``feature/backend-architecture``

**Assignee:** Shivam Singh (24BCE11052)
"@
        labels = "backend,architecture,high-priority,api"
        assignee = "shivam-singh"
    },
    @{
        title = "Create database models using SQLAlchemy ORM"
        body = @"
Create database models:
- User model (farmers, buyers)
- Farm/Crop model
- Disease scan model
- Sensor reading model
- Recommendation model
- Market price model
- Group listing model

**Acceptance Criteria:**
- [ ] SQLAlchemy models created
- [ ] Relationships defined
- [ ] Database migrations setup (Alembic)
- [ ] Pydantic schemas created
- [ ] Database initialization script
- [ ] Added to `/src/models/`

**Branch:** ``feature/database-models``

**Assignee:** Shivam Singh (24BCE11052)
"@
        labels = "backend,database,high-priority"
        assignee = "shivam-singh"
    },
    @{
        title = "Implement core REST API endpoints for all modules"
        body = @"
Create API endpoints:
- `/api/v1/disease/detect` - Disease detection
- `/api/v1/yield/predict` - Yield prediction
- `/api/v1/fertilizer/recommend` - Fertilizer advice
- `/api/v1/irrigation/status` - Irrigation guidance
- `/api/v1/market/prices` - Market prices
- `/api/v1/profit/estimate` - Profit estimation

**Acceptance Criteria:**
- [ ] All endpoints implemented
- [ ] Request/response validation
- [ ] Error handling added
- [ ] API documentation updated
- [ ] Tests written
- [ ] Added to `/src/api/routes/`

**Branch:** ``feature/core-api-endpoints``

**Assignee:** Shivam Singh (24BCE11052)
"@
        labels = "backend,api,feature"
        assignee = "shivam-singh"
    },
    @{
        title = "Configure PostgreSQL database with connection pooling"
        body = @"
Setup database integration:
- PostgreSQL configuration
- Connection pooling (asyncpg)
- Database session management
- Migration system (Alembic)
- Database seeding scripts

**Acceptance Criteria:**
- [ ] PostgreSQL connected
- [ ] Connection pool configured
- [ ] Session management implemented
- [ ] Alembic migrations setup
- [ ] Seed data scripts created
- [ ] Added to `/src/database/`

**Branch:** ``feature/postgresql-setup``

**Assignee:** Shivam Singh (24BCE11052)
"@
        labels = "backend,database,infrastructure"
        assignee = "shivam-singh"
    },
    @{
        title = "Create service layer to integrate all AI/ML modules"
        body = @"
Create integration layer:
- Service classes for each module
- Data flow between modules
- Caching strategy (Redis)
- Background task management (Celery)
- Module dependency management

**Acceptance Criteria:**
- [ ] Service layer created
- [ ] Module integration implemented
- [ ] Caching added
- [ ] Background tasks setup
- [ ] Documentation added
- [ ] Added to `/src/services/`

**Branch:** ``feature/module-integration``

**Assignee:** Shivam Singh (24BCE11052)
"@
        labels = "backend,integration,architecture"
        assignee = "shivam-singh"
    },

    # Amrit Raj Singh - 5 Issues
    @{
        title = "Create market price aggregation and analysis module"
        body = @"
Implement market intelligence:
- AGMARKNET data scraping/API integration
- Price comparison across mandis
- Price trend analysis
- Historical price data storage
- Price prediction (optional ML)

**Acceptance Criteria:**
- [ ] Market data fetching implemented
- [ ] Multi-mandi comparison logic
- [ ] Price trend calculation
- [ ] Database storage setup
- [ ] API endpoints created
- [ ] Tests written
- [ ] Added to `/src/modules/market_intelligence/`

**Branch:** ``feature/market-intelligence``

**Assignee:** Amrit Raj Singh (24BCE10499)
"@
        labels = "feature,market-intelligence,data"
        assignee = "amrit-singh"
    },
    @{
        title = "Integrate weather API for farming advisories"
        body = @"
Integrate weather services:
- OpenWeatherMap or IMD API integration
- Current weather data fetching
- 5-7 day forecast retrieval
- Location-based weather queries
- Weather data caching

**Acceptance Criteria:**
- [ ] Weather API integrated
- [ ] Current and forecast endpoints
- [ ] Location-based queries working
- [ ] Data caching implemented
- [ ] Error handling added
- [ ] Tests written
- [ ] Added to `/src/integrations/weather_api.py`

**Branch:** ``feature/weather-integration``

**Assignee:** Amrit Raj Singh (24BCE10499)
"@
        labels = "feature,integration,api"
        assignee = "amrit-singh"
    },
    @{
        title = "Implement buyer matching and recommendation system"
        body = @"
Create buyer recommendation system:
- Buyer database management
- Matching algorithm (crop type, quantity, location)
- Proximity-based ranking
- Buyer profile management
- Recommendation API

**Acceptance Criteria:**
- [ ] Buyer model created
- [ ] Matching algorithm implemented
- [ ] Location-based filtering
- [ ] Ranking system working
- [ ] API endpoints created
- [ ] Tests written
- [ ] Added to `/src/modules/buyer_recommendation/`

**Branch:** ``feature/buyer-recommendation``

**Assignee:** Amrit Raj Singh (24BCE10499)
"@
        labels = "feature,recommendation,algorithm"
        assignee = "amrit-singh"
    },
    @{
        title = "Create group selling aggregation and coordination system"
        body = @"
Implement group selling:
- Farmer grouping logic (crop, location)
- Quantity aggregation
- Group creation and management
- Bulk buyer matching
- Communication system for group members

**Acceptance Criteria:**
- [ ] Group model created
- [ ] Aggregation logic implemented
- [ ] Group management APIs
- [ ] Bulk buyer matching
- [ ] Notification system
- [ ] Tests written
- [ ] Added to `/src/modules/group_selling/`

**Branch:** ``feature/group-selling``

**Assignee:** Amrit Raj Singh (24BCE10499)
"@
        labels = "feature,collaboration,market"
        assignee = "amrit-singh"
    },
    @{
        title = "Implement AI-based value addition recommendation system"
        body = @"
Create value addition system:
- Crop-to-product mapping database
- Processing methods documentation
- Cost-benefit analysis
- AI recommendation logic
- Market opportunity analysis

**Acceptance Criteria:**
- [ ] Product mapping database created
- [ ] Recommendation algorithm implemented
- [ ] Cost analysis calculator
- [ ] API endpoints created
- [ ] Tests written
- [ ] Added to `/src/modules/value_addition/`

**Branch:** ``feature/value-addition``

**Assignee:** Amrit Raj Singh (24BCE10499)
"@
        labels = "feature,ai,recommendation"
        assignee = "amrit-singh"
    },

    # Shubham Narayan - 5 Issues
    @{
        title = "Configure ML development environment and dependencies"
        body = @"
Setup ML environment:
- Create requirements.txt for ML dependencies
- TensorFlow/Keras installation
- scikit-learn, XGBoost installation
- OpenCV setup
- Jupyter notebook configuration

**Acceptance Criteria:**
- [ ] ``requirements-ml.txt`` created
- [ ] All ML libraries installable
- [ ] Version compatibility checked
- [ ] README for ML setup added
- [ ] Sample notebook created
- [ ] Added to `/ml/`

**Branch:** ``feature/ml-setup``

**Assignee:** Shubham Narayan (24BCE10894)
"@
        labels = "ml,setup,infrastructure"
        assignee = "Shubhaam-code"
    },
    @{
        title = "Download and prepare PlantVillage dataset for training"
        body = @"
Prepare disease detection dataset:
- Download PlantVillage dataset
- Organize data into train/val/test splits
- Create data loading scripts
- Document dataset structure
- Sample image visualization

**Acceptance Criteria:**
- [ ] Dataset downloaded
- [ ] Data organized (70/15/15 split)
- [ ] Data loader script created
- [ ] Dataset statistics documented
- [ ] Sample images saved
- [ ] Added to `/ml/data/`

**Branch:** ``feature/dataset-preparation``

**Assignee:** Shubham Narayan (24BCE10894)
"@
        labels = "ml,data,preprocessing"
        assignee = "Shubhaam-code"
    },
    @{
        title = "Create image preprocessing utilities for disease detection"
        body = @"
Create preprocessing functions:
- Image resizing (224x224)
- Normalization
- Noise removal (Gaussian filter)
- Color segmentation (HSV)
- Data augmentation (rotation, flip, zoom, brightness)

**Acceptance Criteria:**
- [ ] Preprocessing functions created
- [ ] Augmentation pipeline implemented
- [ ] Utility functions tested
- [ ] Sample outputs visualized
- [ ] Documentation added
- [ ] Added to `/ml/preprocessing/image_processing.py`

**Branch:** ``feature/image-preprocessing``

**Assignee:** Shubham Narayan (24BCE10894)
"@
        labels = "ml,preprocessing,computer-vision"
        assignee = "Shubhaam-code"
    },
    @{
        title = "Develop training scripts for disease detection model"
        body = @"
Create training pipeline:
- MobileNetV2 transfer learning setup
- Training loop implementation
- Validation during training
- Model checkpointing
- Training metrics logging

**Acceptance Criteria:**
- [ ] Training script created
- [ ] Transfer learning configured
- [ ] Checkpoint saving implemented
- [ ] Training logs generated
- [ ] Notebook with training process
- [ ] Added to `/ml/training/train_disease_model.py`

**Branch:** ``feature/model-training``

**Assignee:** Shubham Narayan (24BCE10894)
"@
        labels = "ml,training,deep-learning"
        assignee = "Shubhaam-code"
    },
    @{
        title = "Create model evaluation and metrics calculation module"
        body = @"
Implement evaluation metrics:
- Accuracy, Precision, Recall calculation
- F1-score computation
- Confusion matrix generation
- ROC curve plotting
- Model comparison utilities

**Acceptance Criteria:**
- [ ] Metrics calculation functions created
- [ ] Confusion matrix visualization
- [ ] Evaluation report generator
- [ ] Comparison utilities implemented
- [ ] Sample evaluation notebook
- [ ] Added to `/ml/evaluation/metrics.py`

**Branch:** ``feature/model-evaluation``

**Assignee:** Shubham Narayan (24BCE10894)
"@
        labels = "ml,evaluation,metrics"
        assignee = "Shubhaam-code"
    },

    # General Issues
    @{
        title = "Write comprehensive project README with setup instructions"
        body = @"
Create detailed README:
- Project overview and motivation
- Features list
- Technology stack
- Installation instructions
- Usage guide
- Contributing guidelines
- Team information

**Acceptance Criteria:**
- [ ] Comprehensive README created
- [ ] Installation steps documented
- [ ] Usage examples provided
- [ ] Screenshots/diagrams added
- [ ] Team credits added

**Branch:** ``feature/project-readme``

**Assignee:** Multiple (Nayansi + Alok)
"@
        labels = "documentation"
        assignee = "nayansi-anand"
    },
    @{
        title = "Configure linting and code formatting tools"
        body = @"
Setup code quality tools:
- Black for code formatting
- Flake8 for linting
- isort for import sorting
- pre-commit hooks
- VS Code settings

**Acceptance Criteria:**
- [ ] Black configured
- [ ] Flake8 configured
- [ ] pre-commit hooks setup
- [ ] ``.vscode/settings.json`` added
- [ ] Documentation added

**Branch:** ``feature/code-quality-tools``

**Assignee:** Sudhanshu Singh (24BCY10410)
"@
        labels = "devops,code-quality,infrastructure"
        assignee = "sudhanshu-singh"
    },
    @{
        title = "Setup React component library with common UI elements"
        body = @"
Create reusable components:
- Button, Input, Card components
- Form components
- Loading indicators
- Error boundaries
- Layout components

**Acceptance Criteria:**
- [ ] Component library structure created
- [ ] Common components implemented
- [ ] Storybook setup (optional)
- [ ] Component documentation
- [ ] Added to `/frontend/src/components/common/`

**Branch:** ``feature/component-library``

**Assignee:** Multiple (Shivam + Alok)
"@
        labels = "frontend,ui,components"
        assignee = "shivam-singh"
    }
)

# Counter for created issues
$successCount = 0
$failCount = 0
$issueNumbers = @()

# Create each issue
foreach ($issue in $issues) {
    try {
        Write-Host "Creating issue: $($issue.title)" -ForegroundColor Cyan
        
        # Note: GitHub username in assignee might not exist
        # Remove --assignee flag if users don't exist on GitHub yet
        $result = gh issue create `
            --title $issue.title `
            --body $issue.body `
            --label $issue.labels `
            --repo Shubhaam-code/KrishiSathi
        
        if ($LASTEXITCODE -eq 0) {
            $successCount++
            # Extract issue number from result
            if ($result -match '#(\d+)') {
                $issueNumbers += $matches[1]
                Write-Host "✅ Issue #$($matches[1]) created successfully" -ForegroundColor Green
            }
        } else {
            $failCount++
            Write-Host "❌ Failed to create issue" -ForegroundColor Red
        }
        
        # Small delay to avoid rate limiting
        Start-Sleep -Milliseconds 500
        
    } catch {
        $failCount++
        Write-Host "❌ Error creating issue: $_" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Yellow
Write-Host "Issue Creation Summary" -ForegroundColor Yellow
Write-Host "============================================" -ForegroundColor Yellow
Write-Host "✅ Successfully created: $successCount issues" -ForegroundColor Green
Write-Host "❌ Failed: $failCount issues" -ForegroundColor Red
Write-Host ""
Write-Host "🔗 View issues at: https://github.com/Shubhaam-code/KrishiSathi/issues" -ForegroundColor Cyan
Write-Host ""
Write-Host "Created issue numbers: $($issueNumbers -join ', ')" -ForegroundColor White

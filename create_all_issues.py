#!/usr/bin/env python3
"""
GitHub Issues Creator for KrishiSathi AI
Creates 40 issues using GitHub CLI
"""

import subprocess
import time

def create_issue(title, body):
    """Create a single GitHub issue"""
    try:
        cmd = [
            "gh", "issue", "create",
            "--title", title,
            "--body", body,
            "--repo", "Shubhaam-code/KrishiSathi"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ Created: {title[:50]}...")
            return True
        else:
            print(f"✗ Failed: {title[:50]}... - {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error: {title[:50]}... - {str(e)}")
        return False

# All 40 issues
issues = [
    # Nayansi Anand - 8 issues
    {
        "title": "Create comprehensive literature review document for AI in Agriculture",
        "body": """Create a detailed literature review document covering AI platforms, datasets, and techniques in agriculture.

**Acceptance Criteria:**
- Document covers all major research areas
- Minimum 25-30 research papers reviewed
- Comparison table of existing solutions

**Branch:** feature/literature-review-docs
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** documentation, research, high-priority"""
    },
    {
        "title": "Setup comprehensive documentation structure for KrishiSathi AI",
        "body": """Create a well-organized documentation structure including /docs folder, README templates, and API documentation.

**Acceptance Criteria:**
- /docs folder created with subdirectories
- README.md updated with documentation links
- Templates created for each doc type

**Branch:** feature/docs-structure
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** documentation"""
    },
    {
        "title": "Research and document datasets for ML models",
        "body": """Research and document available datasets for PlantVillage, crop yield data, soil health, weather APIs, and AGMARKNET.

**Acceptance Criteria:**
- Dataset sources documented with links
- Data format and structure documented
- Access methods noted

**Branch:** feature/dataset-research
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** research, data, ml"""
    },
    {
        "title": "Conduct detailed competitor analysis of agricultural platforms",
        "body": """Analyze existing agricultural platforms with feature comparison, technology stack, pricing models, and user feedback.

**Acceptance Criteria:**
- At least 8-10 platforms analyzed
- Comparison matrix created
- SWOT analysis for each

**Branch:** feature/competitor-analysis
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** research, analysis"""
    },
    {
        "title": "Design API documentation template and structure",
        "body": """Create comprehensive API documentation template with endpoint documentation, request/response examples, and authentication.

**Acceptance Criteria:**
- Template created with examples
- Swagger/OpenAPI specification setup
- Authentication flow documented

**Branch:** feature/api-docs-template
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** documentation, api"""
    },
    {
        "title": "Research and document IoT sensor options for soil moisture monitoring",
        "body": """Research IoT hardware options including sensors, microcontrollers, communication protocols, and cost analysis.

**Acceptance Criteria:**
- Sensor comparison table created
- Microcontroller options documented
- Protocol pros/cons listed

**Branch:** feature/iot-research
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** research, iot, hardware"""
    },
    {
        "title": "Develop user personas and user journey maps for farmers",
        "body": """Create detailed user personas for farmers with journey maps, pain points identification, and feature prioritization.

**Acceptance Criteria:**
- 3-4 detailed personas created
- User journey maps designed
- Pain points documented

**Branch:** feature/user-personas
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** research, ux, documentation"""
    },
    {
        "title": "Research and document technology stack decisions with justifications",
        "body": """Document technology choices with justification for frontend, backend, database, ML frameworks, and cloud platforms.

**Acceptance Criteria:**
- Each technology choice justified
- Alternatives compared
- Pros/cons documented

**Branch:** feature/tech-stack-research
**Assignee:** Nayansi Anand (24MEI10051)
**Labels:** research, documentation, architecture"""
    },
    
    # Alok Nath Singh - 7 issues
    {
        "title": "Setup comprehensive testing framework for backend and ML models",
        "body": """Setup testing infrastructure with pytest, unittest, test coverage tools, and CI/CD integration.

**Acceptance Criteria:**
- pytest configured
- Test directory structure created
- Sample test cases written

**Branch:** feature/testing-framework
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** testing, infrastructure, high-priority"""
    },
    {
        "title": "Develop performance benchmarking suite for ML models",
        "body": """Create benchmarking tools to measure model accuracy, API response times, and database performance.

**Acceptance Criteria:**
- Benchmarking scripts created
- Performance metrics defined
- Automated testing scripts

**Branch:** feature/performance-benchmarks
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** testing, ml, performance"""
    },
    {
        "title": "Create data validation pipeline for input data quality",
        "body": """Implement data validation with input schemas, image quality checks, and error handling.

**Acceptance Criteria:**
- Validation schemas defined
- Image quality checker implemented
- Data range validators created

**Branch:** feature/data-validation
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** data, testing, validation"""
    },
    {
        "title": "Implement profit estimation and cost analysis module",
        "body": """Develop profit estimation module with cultivation cost calculator and revenue estimation.

**Acceptance Criteria:**
- Cost calculator implemented
- Revenue calculator implemented
- Profit analysis logic completed

**Branch:** feature/profit-analysis
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** feature, analytics, backend"""
    },
    {
        "title": "Implement comprehensive logging and monitoring infrastructure",
        "body": """Setup logging and monitoring with structured logging, log levels, and error tracking.

**Acceptance Criteria:**
- Logging framework configured
- Log rotation setup
- Structured logging implemented

**Branch:** feature/logging-monitoring
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** infrastructure, monitoring, devops"""
    },
    {
        "title": "Create data visualization dashboard for results and analytics",
        "body": """Create visualization dashboard with yield prediction charts, disease detection graphs, and market price trends.

**Acceptance Criteria:**
- Chart components created
- Dashboard layout designed
- Real-time data integration

**Branch:** feature/visualization-dashboard
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** frontend, visualization, analytics"""
    },
    {
        "title": "Develop end-to-end integration tests for complete workflow",
        "body": """Create integration tests for end-to-end user flow, API integration, and database integration.

**Acceptance Criteria:**
- Integration test scenarios defined
- Test scripts written
- Mock data created

**Branch:** feature/integration-tests
**Assignee:** Alok Nath Singh (24BCE10653)
**Labels:** testing, integration, high-priority"""
    },
    
    # Sudhanshu Singh - 7 issues
    {
        "title": "Setup secure JWT-based authentication and authorization",
        "body": """Implement JWT authentication with user registration, login, token validation, and RBAC.

**Acceptance Criteria:**
- JWT auth endpoints created
- Token generation implemented
- Token validation middleware

**Branch:** feature/jwt-authentication
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** security, authentication, high-priority"""
    },
    {
        "title": "Configure HTTPS and implement security headers",
        "body": """Implement security best practices with HTTPS configuration, security headers, and rate limiting.

**Acceptance Criteria:**
- HTTPS configured
- Security headers implemented
- Rate limiting added

**Branch:** feature/https-security
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** security, infrastructure, devops"""
    },
    {
        "title": "Setup data encryption for sensitive information",
        "body": """Implement encryption for database fields, API communication, and file storage.

**Acceptance Criteria:**
- Encryption library integrated
- Sensitive fields encrypted
- Key management implemented

**Branch:** feature/data-encryption
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** security, data, encryption"""
    },
    {
        "title": "Configure GitHub Actions CI/CD pipeline for automated deployment",
        "body": """Setup CI/CD pipeline with GitHub Actions, automated testing, linting, and deployment.

**Acceptance Criteria:**
- .github/workflows/ configured
- Test automation setup
- Linting integrated

**Branch:** feature/cicd-pipeline
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** devops, ci-cd, infrastructure"""
    },
    {
        "title": "Create Docker containers for application deployment",
        "body": """Create Docker setup with Dockerfiles for backend and ML models, plus Docker Compose configuration.

**Acceptance Criteria:**
- Dockerfile created for backend
- Dockerfile created for ML service
- docker-compose.yml configured

**Branch:** feature/docker-setup
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** devops, docker, infrastructure"""
    },
    {
        "title": "Setup API rate limiting to prevent abuse",
        "body": """Implement rate limiting with request rate limiting per user, IP-based throttling, and Redis integration.

**Acceptance Criteria:**
- Rate limiting middleware implemented
- Redis setup for rate limit storage
- Different limits for different endpoints

**Branch:** feature/rate-limiting
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** security, api, backend"""
    },
    {
        "title": "Implement automated database backup and recovery system",
        "body": """Create backup system with automated daily backups, rotation policy, and recovery procedures.

**Acceptance Criteria:**
- Backup scripts created
- Cron job or scheduler setup
- Recovery procedure documented

**Branch:** feature/database-backup
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** devops, database, infrastructure"""
    },
    
    # Shivam Singh - 5 issues
    {
        "title": "Create RESTful API architecture with FastAPI",
        "body": """Design and implement backend architecture with FastAPI project structure, route organization, and middleware.

**Acceptance Criteria:**
- Project structure created
- Main FastAPI app configured
- Router modules created

**Branch:** feature/backend-architecture
**Assignee:** Shivam Singh (24BCE11052)
**Labels:** backend, architecture, high-priority, api"""
    },
    {
        "title": "Create database models using SQLAlchemy ORM",
        "body": """Create database models for users, farms, crops, disease scans, sensors, and market data.

**Acceptance Criteria:**
- SQLAlchemy models created
- Relationships defined
- Database migrations setup

**Branch:** feature/database-models
**Assignee:** Shivam Singh (24BCE11052)
**Labels:** backend, database, high-priority"""
    },
    {
        "title": "Implement core REST API endpoints for all modules",
        "body": """Create API endpoints for disease detection, yield prediction, fertilizer recommendation, irrigation, market prices, and profit estimation.

**Acceptance Criteria:**
- All endpoints implemented
- Request/response validation
- Error handling added

**Branch:** feature/core-api-endpoints
**Assignee:** Shivam Singh (24BCE11052)
**Labels:** backend, api, feature"""
    },
    {
        "title": "Configure PostgreSQL database with connection pooling",
        "body": """Setup database integration with PostgreSQL, connection pooling, session management, and migrations.

**Acceptance Criteria:**
- PostgreSQL connected
- Connection pool configured
- Session management implemented

**Branch:** feature/postgresql-setup
**Assignee:** Shivam Singh (24BCE11052)
**Labels:** backend, database, infrastructure"""
    },
    {
        "title": "Create service layer to integrate all AI/ML modules",
        "body": """Create integration layer with service classes, data flow between modules, caching, and background tasks.

**Acceptance Criteria:**
- Service layer created
- Module integration implemented
- Caching added

**Branch:** feature/module-integration
**Assignee:** Shivam Singh (24BCE11052)
**Labels:** backend, integration, architecture"""
    },
    
    # Amrit Raj Singh - 5 issues
    {
        "title": "Create market price aggregation and analysis module",
        "body": """Implement market intelligence with AGMARKNET data integration, price comparison, and trend analysis.

**Acceptance Criteria:**
- Market data fetching implemented
- Multi-mandi comparison logic
- Price trend calculation

**Branch:** feature/market-intelligence
**Assignee:** Amrit Raj Singh (24BCE10499)
**Labels:** feature, market-intelligence, data"""
    },
    {
        "title": "Integrate weather API for farming advisories",
        "body": """Integrate weather services with OpenWeatherMap or IMD API for current weather and forecast data.

**Acceptance Criteria:**
- Weather API integrated
- Current and forecast endpoints
- Location-based queries working

**Branch:** feature/weather-integration
**Assignee:** Amrit Raj Singh (24BCE10499)
**Labels:** feature, integration, api"""
    },
    {
        "title": "Implement buyer matching and recommendation system",
        "body": """Create buyer recommendation system with matching algorithm, proximity-based ranking, and buyer profiles.

**Acceptance Criteria:**
- Buyer model created
- Matching algorithm implemented
- Location-based filtering

**Branch:** feature/buyer-recommendation
**Assignee:** Amrit Raj Singh (24BCE10499)
**Labels:** feature, recommendation, algorithm"""
    },
    {
        "title": "Create group selling aggregation and coordination system",
        "body": """Implement group selling with farmer grouping logic, quantity aggregation, and bulk buyer matching.

**Acceptance Criteria:**
- Group model created
- Aggregation logic implemented
- Group management APIs

**Branch:** feature/group-selling
**Assignee:** Amrit Raj Singh (24BCE10499)
**Labels:** feature, collaboration, market"""
    },
    {
        "title": "Implement AI-based value addition recommendation system",
        "body": """Create value addition system with crop-to-product mapping, processing methods, and cost-benefit analysis.

**Acceptance Criteria:**
- Product mapping database created
- Recommendation algorithm implemented
- Cost analysis calculator

**Branch:** feature/value-addition
**Assignee:** Amrit Raj Singh (24BCE10499)
**Labels:** feature, ai, recommendation"""
    },
    
    # Shubham Narayan - 5 issues
    {
        "title": "Configure ML development environment and dependencies",
        "body": """Setup ML environment with requirements.txt, TensorFlow/Keras, scikit-learn, XGBoost, and OpenCV.

**Acceptance Criteria:**
- requirements-ml.txt created
- All ML libraries installable
- Version compatibility checked

**Branch:** feature/ml-setup
**Assignee:** Shubham Narayan (24BCE10894)
**Labels:** ml, setup, infrastructure"""
    },
    {
        "title": "Download and prepare PlantVillage dataset for training",
        "body": """Prepare disease detection dataset with PlantVillage data organized into train/val/test splits.

**Acceptance Criteria:**
- Dataset downloaded
- Data organized (70/15/15 split)
- Data loader script created

**Branch:** feature/dataset-preparation
**Assignee:** Shubham Narayan (24BCE10894)
**Labels:** ml, data, preprocessing"""
    },
    {
        "title": "Create image preprocessing utilities for disease detection",
        "body": """Create preprocessing functions with image resizing, normalization, noise removal, and data augmentation.

**Acceptance Criteria:**
- Preprocessing functions created
- Augmentation pipeline implemented
- Utility functions tested

**Branch:** feature/image-preprocessing
**Assignee:** Shubham Narayan (24BCE10894)
**Labels:** ml, preprocessing, computer-vision"""
    },
    {
        "title": "Develop training scripts for disease detection model",
        "body": """Create training pipeline with MobileNetV2 transfer learning, training loop, validation, and checkpointing.

**Acceptance Criteria:**
- Training script created
- Transfer learning configured
- Checkpoint saving implemented

**Branch:** feature/model-training
**Assignee:** Shubham Narayan (24BCE10894)
**Labels:** ml, training, deep-learning"""
    },
    {
        "title": "Create model evaluation and metrics calculation module",
        "body": """Implement evaluation metrics with accuracy, precision, recall, F1-score, confusion matrix, and ROC curves.

**Acceptance Criteria:**
- Metrics calculation functions created
- Confusion matrix visualization
- Evaluation report generator

**Branch:** feature/model-evaluation
**Assignee:** Shubham Narayan (24BCE10894)
**Labels:** ml, evaluation, metrics"""
    },
    
    # General Issues - 3
    {
        "title": "Write comprehensive project README with setup instructions",
        "body": """Create detailed README with project overview, features list, technology stack, installation instructions, and team information.

**Acceptance Criteria:**
- Comprehensive README created
- Installation steps documented
- Usage examples provided

**Branch:** feature/project-readme
**Labels:** documentation"""
    },
    {
        "title": "Configure linting and code formatting tools",
        "body": """Setup code quality tools with Black for formatting, Flake8 for linting, isort, and pre-commit hooks.

**Acceptance Criteria:**
- Black configured
- Flake8 configured
- pre-commit hooks setup

**Branch:** feature/code-quality-tools
**Assignee:** Sudhanshu Singh (24BCY10410)
**Labels:** devops, code-quality, infrastructure"""
    },
    {
        "title": "Setup React component library with common UI elements",
        "body": """Create reusable components including Button, Input, Card, Form components, loading indicators, and error boundaries.

**Acceptance Criteria:**
- Component library structure created
- Common components implemented
- Component documentation

**Branch:** feature/component-library
**Labels:** frontend, ui, components"""
    },
]

# Main execution
print("🚀 Starting GitHub Issues Creation for KrishiSathi AI")
print(f"Total Issues to Create: {len(issues)}")
print("=" * 60)

success_count = 0
fail_count = 0

for i, issue in enumerate(issues, 1):
    print(f"\n[{i}/40] ", end="")
    if create_issue(issue["title"], issue["body"]):
        success_count += 1
    else:
        fail_count += 1
    
    # Small delay to avoid rate limiting
    time.sleep(0.5)

print("\n" + "=" * 60)
print(f"✅ Successfully created: {success_count} issues")
print(f"❌ Failed: {fail_count} issues")
print(f"\n🔗 View all issues at:")
print(f"https://github.com/Shubhaam-code/KrishiSathi/issues")
print("=" * 60)

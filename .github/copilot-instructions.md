# Financial Advisory Portal - AI Coding Guidelines

## Project Overview
Microservices-based financial advisory portal with Docker containerization. Focus on security, compliance, and data accuracy for all financial operations.

## Architecture Overview
**Backend**: Event-driven microservices architecture with Docker containers
- **6 Microservices**: user-service, portfolio-service, advisor-service, report-service, notification-service, audit-service
- **Event Communication**: Kafka for asynchronous messaging between services
- **Data Storage**: Service-specific PostgreSQL databases + Redis for caching/notifications
- **Container Orchestration**: Docker Compose for local development, Kubernetes for production

### Microservices Bounded Contexts

Each service is an independent microservice with its own database and API:

**1. User Management Service**
- **Responsibilities**: Registration, login, roles, preferences
- **Entities**: `User`, `Role`, `Session`
- **Endpoints**: `POST /users/register`, `POST /users/login`, `GET /users/{id}`
- **Events**: `user.registered`, `user.logged_in`

**2. Portfolio Service**
- **Responsibilities**: Asset tracking, performance, risk profiling
- **Entities**: `Portfolio`, `Asset`, `Transaction`
- **Endpoints**: `GET /portfolio/{user_id}`, `POST /portfolio/assets`
- **Events**: `portfolio.updated`, `asset.added`

**3. Advisor Service**
- **Responsibilities**: Advisor profiles, scheduling, messaging
- **Entities**: `Advisor`, `Appointment`, `Message`
- **Endpoints**: `GET /advisors`, `POST /appointments`, `POST /messages`
- **Events**: `appointment.booked`, `message.sent`

**4. Report Service**
- **Responsibilities**: Generate financial reports asynchronously
- **Entities**: `Report`, `ReportRequest`
- **Endpoints**: `POST /reports/request`, `GET /reports/{id}`
- **Events**: `report.requested`, `report.generated`
- **Background Jobs**: Celery tasks for report generation

**5. Notification Service**
- **Responsibilities**: Deliver alerts via email, push, in-app
- **Entities**: `Notification`, `Channel`, `Template`
- **Kafka Consumers**: `report.generated`, `user.registered`
- **Delivery Channels**: SMTP (email), WebSocket (Angular), Redis pub/sub (in-app)

**6. Audit & Analytics Service**
- **Responsibilities**: Track events, generate insights
- **Entities**: `AuditLog`, `Metric`
- **Kafka Consumers**: `user.registered`, `report.requested`, `portfolio.updated`

### Database Schema (Per Service)

**user-service** (PostgreSQL):
```sql
users (id, name, email, password_hash, role, created_at)
sessions (id, user_id, jwt_token, expires_at)
roles (id, name, permissions)
```

**portfolio-service** (PostgreSQL):
```sql
portfolios (id, user_id, total_value, risk_score, created_at)
assets (id, portfolio_id, type, symbol, value, last_updated)
transactions (id, asset_id, action, amount, timestamp)
```

**advisor-service** (PostgreSQL):
```sql
advisors (id, name, specialization, availability)
appointments (id, user_id, advisor_id, scheduled_time, status)
messages (id, sender_id, receiver_id, content, timestamp)
```

**report-service** (PostgreSQL + S3):
```sql
reports (id, user_id, report_type, file_url, status, generated_on)
report_requests (id, user_id, report_type, requested_at, status)
```

### Event-Driven Communication (Kafka)

| Topic | Publisher | Subscribers |
|-------|-----------|-------------|
| `user.registered` | user-service | notification-service, audit-service |
| `portfolio.updated` | portfolio-service | audit-service |
| `report.generated` | report-service | notification-service, audit-service |
| `appointment.booked` | advisor-service | notification-service |

### Docker Container Strategy
- Each microservice runs in its own Docker container
- Service-specific databases (PostgreSQL per service)
- Shared Kafka cluster for event messaging
- Redis for caching and real-time notifications
- Nginx gateway for load balancing and routing

## Architecture Principles
- **Security First**: All financial data must be encrypted in transit and at rest
- **Compliance Ready**: Structure code to support regulatory reporting and audit trails
- **Data Integrity**: Implement validation layers for all financial calculations and user inputs
- **Scalable Design**: Design for multi-tenant architecture to support multiple advisory firms

## Development Patterns

### Microservices Conventions
- Each service is a separate FastAPI application with its own Docker container
- Use Pydantic models for request/response validation within each service
- Implement service-to-service communication via Kafka events
- Each service manages its own database and migrations
- Use async/await for database operations and Kafka message handling

### Docker & Container Patterns
- **One service per container**: Each microservice runs in isolated Docker container
- **Service discovery**: Use Docker Compose networking for local development
- **Environment configuration**: Use `.env` files per service for configuration
- **Health checks**: Implement `/health` endpoints for container orchestration
- **Database per service**: Each service has its own PostgreSQL instance

### Security Patterns
- **HTTPS everywhere** - enforce TLS for all service endpoints
- **JWT authentication** - validate tokens across service boundaries
- **Role-based access control** - implement admin, advisor, user roles per service
- **Service-to-service auth** - secure Kafka communication with SASL/TLS
- **Input validation** and sanitization in Pydantic models with validators
- **Database encryption** - PostgreSQL encryption at rest + Redis TLS

### 🔐 Security & Identity

| Component              | Technology     | Purpose                                      |
|------------------------|----------------|----------------------------------------------|
| Identity Provider      | OAuth2 / OpenID | Third-party login (Google, Microsoft, etc.) |
| JWT Authentication     | Python/Angular | Stateless user sessions                      |
| Role-Based Access      | Python         | Fine-grained permissions                     |
| TLS Everywhere         | Platform-native| Secure communication                         |

### 🌐 Frontend Layer

| Component              | Technology     | Purpose                                      |
|------------------------|----------------|----------------------------------------------|
| Angular App            | Angular        | UI/UX, user interaction                      |
| RxJS / NgRx            | Angular        | Reactive streams and state management        |
| WebSocket Client       | Angular        | Real-time notifications                      |
| Auth Guard             | Angular        | Route protection using JWT                   |

### Event-Driven Patterns
- **Publish events** when domain entities change (e.g., `portfolio.updated`)
- **Subscribe to events** from other services for cross-service coordination
- **Idempotent handlers** - ensure event processing can be safely retried
- **Event sourcing** for audit trails in audit-service
- **Eventual consistency** between services via event propagation

---

## 🧱 Architecture Components by Layer

### 1. 🌐 Frontend Layer (Angular)

| Component              | Purpose |
|------------------------|---------|
| Angular Modules        | Feature separation (Auth, Portfolio, Advisor, Reports, Notifications) |
| Angular Services       | API communication, WebSocket handling |
| NgRx Store             | State management across modules |
| RxJS Observables       | Reactive data streams |
| WebSocket Client       | Real-time notifications |
| Auth Guard             | Route protection based on JWT |
| UI Framework           | Material UI / Bootstrap for responsive design |

#### Frontend (Angular) Implementation Details

**Modules**:
- **User Module**: Registration, login, profile management
- **Dashboard Module**: Portfolio summary, financial health overview
- **Advisor Module**: Chat interface, appointment booking
- **Reports Module**: Investment reports, tax summaries

**Services**:
- **AuthService**: Handles login/logout and JWT token management
- **PortfolioService**: Fetches investment data from portfolio-service
- **AdvisorService**: Manages advisor interactions and messaging
- **ReportService**: Downloads and views reports from report-service

**State Management**:
- Use **RxJS** and **NgRx** for reactive data flow and centralized state

### 2. 🐍 Backend Layer (Python Microservices)

Each microservice is built using **FastAPI** or **Django REST Framework**, and includes:

| Component              | Purpose |
|------------------------|---------|
| REST API Layer         | Exposes endpoints for each bounded context |
| Domain Models          | Encapsulates business logic and aggregates |
| Service Layer          | Implements use cases and orchestrates domain logic |
| Repository Layer       | Interfaces with PostgreSQL or Redis |
| Kafka Producer/Consumer| Publishes and subscribes to domain events |
| Celery Worker          | Handles background tasks (e.g., report generation) |
| Redis Cache            | Stores session tokens, portfolio summaries, etc. |
| JWT Auth Middleware    | Validates tokens and user roles |
| API Gateway (optional) | Routes requests to appropriate services |

### 3. 🗄️ Data Layer

| Component              | Purpose |
|------------------------|---------|
| PostgreSQL             | Primary relational database for each service |
| Redis                  | Caching layer and pub/sub for notifications |
| SQLAlchemy             | Object-relational mapping |
| Alembic                | Schema versioning and migrations |

### 4. 🔄 Messaging Layer (Kafka)

| Component              | Purpose |
|------------------------|---------|
| Kafka Broker           | Central event bus for microservices |
| Kafka Topics           | `report.generated`, `user.registered`, etc. |
| Kafka Producers        | Emit domain events from services |
| Kafka Consumers        | React to events in Notification, Audit services |
| Kafka Connect (optional)| Integrate with external systems (e.g., Elasticsearch) |
| Schema Registry        | Manage Avro/JSON schemas for events |

### 5. 📣 Notification Layer

| Component              | Purpose |
|------------------------|---------|
| Notification Service   | Kafka consumer that sends alerts |
| SMTP Client            | Sends email notifications |
| WebSocket Server       | Pushes real-time updates to Angular |
| Redis Pub/Sub          | In-app alerts and inter-service signaling |
| Notification Templates | Predefined messages for different channels |


### 6. 🔐 Security Components

| Component              | Purpose |
|------------------------|---------|
| JWT Authentication     | Stateless user sessions |
| OAuth2 Integration     | Third-party login (Google, Microsoft) |
| Role-Based Access Control | Fine-grained permissions |
| HTTPS Everywhere       | Secure communication |
| Kafka ACLs + SASL      | Secure messaging layer |
| PostgreSQL Encryption  | Data-at-rest protection |

### Financial Data Handling
- Use `Decimal` type for all monetary calculations (especially in portfolio-service)
- Publish `portfolio.updated` events when financial data changes
- Implement audit logging by publishing events to audit-service
- Cache portfolio summaries in Redis within portfolio-service
- Validate financial calculations before publishing events

---

## ✅ User Management (`user-service`)

| User Story | API Endpoint | Acceptance Criteria |
|------------|--------------|---------------------|
| As a guest, I want to register with my email and password | `POST /users/register` | - Valid email and password are required<br>- User is created in the database<br>- Response includes user ID and JWT token |
| As a user, I want to log in securely | `POST /users/login` | - Valid credentials return JWT token<br>- Invalid credentials return 401<br>- Session is tracked |
| As a user, I want to update my profile | `PUT /users/{id}` | - Authenticated user can update name, preferences<br>- Changes are persisted<br>- Response confirms update |
| As an admin, I want to manage user roles | `PATCH /users/{id}/role` | - Only admin can change roles<br>- Role change is audited<br>- Response reflects new role |

## ✅ Portfolio Management (`portfolio-service`)

| User Story | API Endpoint | Acceptance Criteria |
|------------|--------------|---------------------|
| As a user, I want to view my portfolio | `GET /portfolio/{user_id}` | - Authenticated user sees their assets<br>- Includes total value and risk score<br>- Returns 200 with JSON payload |
| As a user, I want to add assets | `POST /portfolio/assets` | - Valid asset data is required<br>- Asset is linked to user portfolio<br>- Response includes asset ID |
| As a user, I want to see performance trends | `GET /portfolio/{user_id}/performance` | - Returns historical data<br>- Includes chart-ready metrics<br>- Response is paginated if needed |

## ✅ Advisory Interaction (`advisor-service`)

| User Story | API Endpoint | Acceptance Criteria |
|------------|--------------|---------------------|
| As a user, I want to browse advisor profiles | `GET /advisors` | - Returns list of advisors<br>- Includes specialization and availability<br>- Supports filtering |
| As a user, I want to book an appointment | `POST /appointments` | - Valid advisor ID and time required<br>- Conflicts are rejected<br>- Confirmation is returned |
| As a user, I want to send messages to my advisor | `POST /messages` | - Authenticated user can send message<br>- Message is stored and timestamped<br>- Advisor receives notification |

## ✅ Report Generation (`report-service`)

| User Story | API Endpoint | Acceptance Criteria |
|------------|--------------|---------------------|
| As a user, I want to request a report | `POST /reports/request` | - Valid report type and user ID required<br>- Job is queued via Celery<br>- Response includes request ID |
| As a user, I want to download past reports | `GET /reports/{id}` | - Authenticated user can access their reports<br>- File URL is returned<br>- Access is logged |
| As a user, I want to receive notification when report is ready | Kafka → `report.generated` | - Event is published on completion<br>- Notification service consumes event<br>- User receives alert via preferred channel |

## ✅ Notification System (`notification-service`)

| User Story | API Endpoint | Acceptance Criteria |
|------------|--------------|---------------------|
| As a user, I want to receive alerts | `POST /notifications/send` | - Valid user ID and message required<br>- Notification is queued and delivered<br>- Delivery status is tracked |
| As a user, I want to choose notification channels | `PUT /users/{id}/preferences` | - User can select email, push, in-app<br>- Preferences are stored<br>- Future alerts respect settings |

## ✅ Audit & Analytics (`audit-service`)

| User Story | API Endpoint | Acceptance Criteria |
|------------|--------------|---------------------|
| As an admin, I want to track user actions | `POST /audit/log` | - Events include user ID, type, timestamp<br>- Stored in audit database<br>- Queryable by admin |
| As an auditor, I want to export logs | `GET /audit/export?from=...&to=...` | - Authenticated auditor can export logs<br>- CSV or JSON format<br>- Includes filters and pagination |

---

## 🧩 Epics Overview

| Epic Name                  | Description                                                                 |
|----------------------------|-----------------------------------------------------------------------------|
| User Authentication        | Secure registration, login, and role-based access                          |
| Portfolio Management       | View, manage, and analyze investment portfolios                            |
| Advisor Interaction        | Connect users with advisors via profiles, booking, and messaging           |
| Report Generation          | Request and download financial reports asynchronously                      |
| Notification System        | Deliver alerts for reports, appointments, and messages                     |
| Audit & Logging            | Track user actions and system events for compliance                        |
| Frontend Integration       | Angular UI modules for each domain and backend integration                 |
| Infrastructure & CI/CD     | Provision services, set up CI/CD, and deploy containers                    |

## 🚀 Sprint Breakdown (MVP in 4 Sprints)

### 🟢 Sprint 1: Foundation & Authentication

| Story ID | User Story | API Endpoint | Acceptance Criteria | Status |
|----------|------------|--------------|---------------------|--|
| S1-01    | As a guest, I want to register | `POST /users/register` | Valid email/password, user created, JWT returned | Done |
| S1-02    | As a user, I want to log in | `POST /users/login` | Valid credentials return JWT, invalid returns 401 | Done |
| S1-03    | As a user, I want to update my profile | `PUT /users/{id}` | Authenticated update, persisted changes | Done |
| S1-04    | Set up PostgreSQL and Redis | — | Databases provisioned and accessible | Done |
| S1-05    | Build Angular login/register UI | — | Forms validate input, call backend | Done |
| S1-06    | Configure CI/CD pipeline | — | Code pushed triggers build/test/deploy | Not Started |

### 🟡 Sprint 2: Portfolio & Advisor Basics

| Story ID | User Story | API Endpoint | Acceptance Criteria |
|----------|------------|--------------|---------------------|
| S2-01    | As a user, I want to view my portfolio | `GET /portfolio/{user_id}` | Authenticated access, returns assets and value |
| S2-02    | As a user, I want to add assets | `POST /portfolio/assets` | Valid asset data, asset linked to portfolio |
| S2-03    | As a user, I want to browse advisors | `GET /advisors` | List returned with filtering |
| S2-04    | As a user, I want to book an appointment | `POST /appointments` | Valid advisor/time, conflict check, confirmation |
| S2-05    | Add Angular dashboard for portfolio | — | Displays assets, value, risk score |
| S2-06    | Add advisor search and booking UI | — | Search, filter, book advisor |

### 🟠 Sprint 3: Reporting & Notifications

| Story ID | User Story | API Endpoint | Acceptance Criteria |
|----------|------------|--------------|---------------------|
| S3-01    | As a user, I want to request a report | `POST /reports/request` | Valid type/user, job queued, ID returned |
| S3-02    | As a user, I want to download reports | `GET /reports/{id}` | Authenticated access, file URL returned |
| S3-03    | Publish `report.generated` event | Kafka | Event emitted on completion |
| S3-04    | Consume Kafka events in notification service | Kafka | Notification triggered on event |
| S3-05    | Send email/WebSocket alerts | `POST /notifications/send` | Message delivered, status tracked |
| S3-06    | Add report request/download UI | — | Request form, download link shown |

### 🔵 Sprint 4: Audit, Analytics & Polish

| Story ID | User Story | API Endpoint | Acceptance Criteria |
|----------|------------|--------------|---------------------|
| S4-01    | Log user actions | `POST /audit/log` | Event stored with metadata |
| S4-02    | Export audit logs | `GET /audit/export` | Filtered logs in CSV/JSON |
| S4-03    | Add metrics dashboard | — | Metrics visualized in UI or Grafana |
| S4-04    | Finalize UI styling and error handling | — | Consistent design, graceful errors |
| S4-05    | Write integration tests | — | Coverage across services |
| S4-06    | Prepare MVP deployment | — | All services deployed and documented |

## Critical Workflows

### Docker Development
```bash
# Start all microservices
docker-compose up -d

# Start specific service for development
docker-compose up user-service portfolio-service

# View service logs
docker-compose logs -f portfolio-service

# Rebuild service after code changes
docker-compose build portfolio-service && docker-compose up -d portfolio-service
```

### Service Testing
```bash
# Run tests for specific service
docker-compose exec portfolio-service pytest tests/

# Test cross-service integration
docker-compose exec portfolio-service pytest tests/integration/

# Test event publishing/consuming
docker-compose exec portfolio-service pytest tests/events/
```

### Kafka Operations
```bash
# View Kafka topics
docker-compose exec kafka kafka-topics --bootstrap-server localhost:9092 --list

# Monitor events on topic
docker-compose exec kafka kafka-console-consumer --bootstrap-server localhost:9092 --topic portfolio.updated

# Produce test event
docker-compose exec kafka kafka-console-producer --bootstrap-server localhost:9092 --topic user.registered
```

### Security & Dependencies
```bash
# Security scan across all services
find . -name "requirements.txt" -exec bandit -r {} \;

# Check service health endpoints
curl http://localhost:8001/health  # user-service
curl http://localhost:8002/health  # portfolio-service
```

## File Structure Conventions
```
/user-service/
  ├── app/
  │   ├── routers/     # FastAPI endpoints for user operations
  │   ├── models/      # Pydantic models for User, Role, Session
  │   ├── services/    # UserService, AuthService
  │   └── events/      # Kafka event publishers/consumers
  ├── tests/
  ├── Dockerfile
  └── requirements.txt

/portfolio-service/
  ├── app/
  │   ├── routers/     # Portfolio and asset endpoints
  │   ├── business/    # Investment scoring, risk algorithms
  │   ├── events/      # Portfolio event handlers
  │   └── cache/       # Redis portfolio caching
  └── ...

/shared/
  ├── events/          # Common event schemas
  ├── auth/            # JWT validation utilities
  └── database/        # Database connection patterns
```

## Key Dependencies & Integration Points
- Database: Ensure ACID compliance for financial transactions
- External APIs: Implement circuit breakers and retry logic
- Authentication: Multi-factor authentication for sensitive operations
- Logging: Structured logging for audit and compliance

## Compliance Considerations
- Maintain data retention policies according to financial regulations
- Implement proper data anonymization for non-production environments
- Ensure all user actions on financial data are auditable
- Follow PCI DSS guidelines for any payment processing

## Code Quality Standards
- All financial calculations must have corresponding unit tests
- Use Pydantic for type safety on financial data structures
- Implement input validation using Pydantic models with validators
- Follow principle of least privilege for database access

---
*Note: This file should be updated as the project evolves. Focus on patterns that emerge from actual implementation rather than theoretical best practices.*
# Service B - RPA Automation Orchestrator

A comprehensive RPA automation orchestrator service that receives API requests, triggers Selenium-based automation to extract data from websites, processes the extracted information, and securely stores it in a PostgreSQL database.

## Features

- **RESTful API** with secure API key authentication
- **Selenium-based RPA automation** with headless browser support
- **Priority-based job queuing** using Celery and Redis
- **PostgreSQL database** with JSON support for flexible data storage
- **Data processing pipeline** with validation and transformation
- **Webhook callbacks** for Service A notifications
- **Comprehensive monitoring** and analytics
- **Error handling** with retry mechanisms
- **Audit logging** for compliance

## Architecture

```
Service A → API Endpoint → Job Queue (Celery) → RPA Engine (Selenium) → Data Processor → PostgreSQL → Webhook Callback
```

## Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Redis 6+
- Chrome/Chromium browser
- ChromeDriver (automatically managed by webdriver-manager)

## Installation

1. **Clone the repository**
   ```bash
   cd /home/user/Desktop/RPAauto
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up PostgreSQL database**
   ```bash
   createdb rpa_automation_db
   # Or use your preferred database management tool
   ```

6. **Set up Redis**
   ```bash
   # Install and start Redis
   # On Ubuntu/Debian:
   sudo apt-get install redis-server
   sudo systemctl start redis
   ```

## Configuration

Edit `.env` file with your settings:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/rpa_automation_db
API_KEY=your-secure-api-key-here
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-for-encryption
ENCRYPTION_KEY=your-32-byte-encryption-key-here
```

## Running the Service

### 1. Start Redis (if not running)
```bash
redis-server
```

### 2. Start Celery Worker
```bash
celery -A app.celery_app worker --loglevel=info --concurrency=4
```

### 3. Start FastAPI Server
```bash
python -m app.main
# Or
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Trigger RPA Extraction
```http
POST /api/trigger-rpa-extraction
Headers:
  X-API-Key: your-api-key
  Content-Type: application/json
```

**Request Body:**
```json
{
  "automation_request": {
    "request_id": "req-12345-unique-identifier",
    "source_service": "Service_A",
    "priority": "high",
    "requested_at": "2024-01-15T14:30:00Z"
  },
  "automation_parameters": {
    "target_website": "https://target-data-source.com",
    "extraction_type": "user_profiles",
    "credentials": {
      "username": "encrypted_username",
      "password": "encrypted_password"
    },
    "data_points_to_extract": [
      "user_information",
      "account_details"
    ],
    "pagination_handling": "auto",
    "max_records": 1000,
    "timeout_minutes": 30
  },
  "callback_configuration": {
    "completion_webhook": "https://service-a.com/api/rpa-completion",
    "error_webhook": "https://service-a.com/api/rpa-error",
    "status_update_webhook": "https://service-a.com/api/rpa-status"
  }
}
```

**Response (202 Accepted):**
```json
{
  "status": "automation_queued",
  "message": "RPA extraction job has been queued successfully",
  "job_information": {
    "rpa_job_id": "rpa-job-12345",
    "queue_position": 2,
    "estimated_start_time": "2024-01-15T14:32:00Z",
    "status_endpoint": "/api/job-status/rpa-job-12345"
  }
}
```

### Get Job Status
```http
GET /api/job-status/{rpa_job_id}
Headers:
  X-API-Key: your-api-key
```

### Get Extracted Data
```http
GET /api/extracted-data/{session_id}
Headers:
  X-API-Key: your-api-key
```

### Monitoring Endpoints
- `GET /api/monitoring/performance?days=7` - Performance metrics
- `GET /api/monitoring/job-status-distribution` - Job status distribution
- `GET /api/monitoring/errors?limit=10` - Error summary
- `GET /api/monitoring/extraction-analytics?extraction_type=user_profiles` - Extraction analytics

### Health Check
```http
GET /health
```

## Database Schema

The service uses the following main tables:

- **rpa_jobs** - Master table tracking all automation requests
- **extraction_sessions** - Session details and metadata
- **user_profiles_data** - Extracted user information
- **transaction_data** - Financial and activity transactions
- **extraction_audit_logs** - Comprehensive audit trail
- **error_logs** - Detailed error tracking

## RPA Automation

The RPA engine supports:

- **Automated login** with credential management
- **Data extraction** from various website structures
- **Pagination handling** for multi-page data
- **Error recovery** with retry mechanisms
- **Screenshot capture** for evidence
- **Session management** with proper cleanup

### Customization

To customize extraction for specific websites, modify selectors in `app/rpa_engine.py`:

- `_extract_user_profiles()` - User profile extraction
- `_extract_transactions()` - Transaction extraction
- `_extract_products()` - Product catalog extraction

## Security

- **API Key Authentication** - All endpoints require valid API key
- **Credential Encryption** - Usernames and passwords are encrypted at rest
- **Secure Storage** - Sensitive data encrypted in database
- **Audit Logging** - All actions logged for compliance

## Monitoring

The service provides comprehensive monitoring:

- Performance metrics (success rate, duration, records processed)
- Job status distribution
- Error tracking and resolution
- Extraction analytics

## Error Handling

- Automatic retry for failed operations
- Error logging with context
- Webhook notifications for failures
- Graceful degradation

## Development

### Running Tests
```bash
# Add tests as needed
pytest
```

### Code Structure
```
app/
├── __init__.py
├── main.py              # FastAPI application
├── config.py            # Configuration management
├── database.py          # Database connection
├── models.py            # SQLAlchemy models
├── schemas.py           # Pydantic schemas
├── security.py          # Authentication & encryption
├── rpa_engine.py        # Selenium RPA engine
├── data_processor.py    # Data processing pipeline
├── webhook_client.py    # Webhook notifications
├── tasks.py             # Celery tasks
├── celery_app.py        # Celery configuration
├── monitoring.py        # Monitoring service
├── utils.py             # Utility functions
└── api/
    ├── routes.py        # Main API routes
    └── monitoring_routes.py  # Monitoring routes
```

## Docker Deployment

See `docker-compose.yml` for containerized deployment.

## License

MIT License

## Support

For issues and questions, please refer to the project documentation or contact the development team.


# cURL Request Examples

## Quick Start

### 1. National Insurance Policy Extraction

```bash
curl -X POST http://localhost:8000/api/trigger-rpa-extraction \
  -H "X-API-Key: your-secure-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "automation_request": {
      "request_id": "req-national-001",
      "source_service": "Service_A",
      "priority": "high",
      "requested_at": "2024-01-15T14:30:00Z"
    },
    "automation_parameters": {
      "extraction_type": "policy_data",
      "credentials": {
        "sales_channel_code": "encrypted_91047900000002",
        "password": "encrypted_National@9107"
      },
      "policy_parameters": {
        "policy_number": "610700312510004508",
        "insurer_name": "National",
        "policy_type": "auto_insurance",
        "extraction_scope": "full_policy_details"
      },
      "data_points_to_extract": [
        "policy_number",
        "policy_status",
        "policy_holder_name",
        "premium_amount",
        "policy_dates"
      ],
      "timeout_minutes": 30
    }
  }'
```

### 2. United Insurance Policy Extraction

```bash
curl -X POST http://localhost:8000/api/trigger-rpa-extraction \
  -H "X-API-Key: your-secure-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "automation_request": {
      "request_id": "req-united-001",
      "source_service": "Service_A",
      "priority": "high",
      "requested_at": "2024-01-15T14:30:00Z"
    },
    "automation_parameters": {
      "extraction_type": "policy_data",
      "credentials": {
        "username": "encrypted_United_GIRLTD02",
        "password": "encrypted_Girnar@4321567"
      },
      "policy_parameters": {
        "policy_number": "0503073125P112978747",
        "insurer_name": "United",
        "policy_type": "auto_insurance",
        "extraction_scope": "full_policy_details"
      },
      "timeout_minutes": 30
    }
  }'
```

### 3. Using JSON File

```bash
curl -X POST http://localhost:8000/api/trigger-rpa-extraction \
  -H "X-API-Key: your-secure-api-key-here" \
  -H "Content-Type: application/json" \
  -d @example_national_request.json
```

### 4. Health Check (No Authentication Required)

```bash
curl -X GET http://localhost:8000/health
```

## Expected Response

### Immediate Response (HTTP 202 Accepted)

```json
{
  "status": "automation_queued",
  "message": "RPA extraction job has been queued successfully",
  "job_information": {
    "rpa_job_id": "rpa-job-abc123xyz",
    "queue_position": 0,
    "estimated_start_time": "2024-01-15T14:32:00Z",
    "status_endpoint": "/api/job-status/rpa-job-abc123xyz"
  }
}
```

### Final Response (Printed to Console/Logs)

The final extraction response will be printed to the console when the Celery task completes:

```
================================================================================
FINAL EXTRACTION RESPONSE
================================================================================
{
  "status": "completed",
  "rpa_job_id": "rpa-job-abc123xyz",
  "session_id": "session-xyz789",
  "extraction_summary": {
    "extraction_start_time": "2024-01-15T14:35:00Z",
    "extraction_end_time": "2024-01-15T14:50:00Z",
    "extraction_duration_seconds": 900,
    "records_extracted": 1,
    "pages_crawled": 1,
    "errors_encountered": 0,
    "success_rate": 1.0
  },
  "data_quality_metrics": {
    "completeness_score": 0.95,
    "accuracy_score": 0.92,
    "consistency_score": 0.88
  },
  "extracted_data": {
    "policies": [
      {
        "policy_number": "610700312510004508",
        "insurer_name": "National Insurance",
        "status": "on_hold",
        "policy_holder_name": "...",
        "premium_amount": 5000.0,
        "policy_date": "2024-01-10"
      }
    ]
  },
  "automation_metrics": {
    "pages_crawled": 1,
    "extraction_duration_seconds": 900,
    "success_rate": 1.0,
    "errors_encountered": 0
  },
  "evidence_files": ["./evidence/session-xyz789/screenshot.png"]
}
================================================================================
```

## Notes

1. **API Key**: Replace `your-secure-api-key-here` with your actual API key from `.env` file
2. **Credentials**: The credentials should be encrypted when sent from Service A. For testing, you can use plain text (the system will handle encryption/decryption)
3. **Policy Numbers**: Use actual policy numbers from your test data:
   - National: `610700312510004508` (on hold), `610700312510003974` (rejected)
   - United: `0503073125P112978747` (on hold), `0808013125P111307504` (rejected)
4. **Server URL**: Update `http://localhost:8000` if your server is running on a different host/port

## Testing with Different Environments

### Local Development
```bash
API_URL="http://localhost:8000"
```

### Production
```bash
API_URL="https://your-production-domain.com"
```

### Docker
```bash
API_URL="http://localhost:8000"  # If port is mapped to 8000
```

## Error Response Example

If an error occurs, you'll see:

```
================================================================================
EXTRACTION ERROR RESPONSE
================================================================================
{
  "status": "failed",
  "rpa_job_id": "rpa-job-abc123xyz",
  "session_id": "session-xyz789",
  "error": "Login failed",
  "error_type": "Exception"
}
================================================================================
```


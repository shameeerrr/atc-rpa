# Insurance Portal Integration Guide

## Overview

Service B now supports automated login and data extraction for National Insurance and United Insurance portals.

## Supported Insurers

### 1. National Insurance
- **Login URL**: `https://nicportal.nic.co.in/nicportal/signin/login/broker`
- **Sales Channel Code**: `91047900000002`
- **Password**: `National@9107`

### 2. United Insurance
- **Login URL**: `https://www.uiic.co.in/web/`
- **Username**: `United_GIRLTD02`
- **Password**: `Girnar@4321567`

## Request Format

### National Insurance Example

```json
{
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
  },
  "callback_configuration": {
    "completion_webhook": "https://service-a.com/api/rpa-completion",
    "error_webhook": "https://service-a.com/api/rpa-error"
  }
}
```

### United Insurance Example

```json
{
  "automation_request": {
    "request_id": "req-united-001",
    "source_service": "Service_A",
    "priority": "high"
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
}
```

## Key Features

### 1. Insurer-Specific Login
- **National Insurance**: Uses Sales Channel Code instead of username
- **United Insurance**: Uses standard username/password
- Automatic detection based on `insurer_name` in `policy_parameters`

### 2. Policy Data Extraction
- Supports searching by policy number
- Extracts policy status (on hold, rejected, active, etc.)
- Full policy details extraction
- Handles multiple policies in lists/tables

### 3. Sample Policy Numbers

**National Insurance:**
- On hold: `36676531`, Policy: `610700312510004508`
- Rejected: `35784829`, Policy: `610700312510003974`

**United Insurance:**
- On hold: `36676531`, Policy: `0503073125P112978747`
- Rejected: `35780422`, Policy: `0808013125P111307504`
- Other broker: `30213402`

## Credential Handling

Credentials should be **encrypted** when sent from Service A. The system will:
1. Receive encrypted credentials
2. Decrypt them during login
3. Use them for authentication

### For National Insurance:
- Use `sales_channel_code` field in credentials
- Falls back to `username` if `sales_channel_code` not provided

### For United Insurance:
- Use standard `username` and `password` fields

## Extraction Scope Options

- `full_policy_details`: Extract all available policy information
- `policy_status`: Extract only policy status
- `policy_summary`: Extract summary information

## Policy Status Detection

The system automatically detects policy statuses such as:
- **On Hold**: Policies pending review
- **Rejected**: Policies that have been rejected
- **Active**: Active policies
- **Unknown**: Status could not be determined

## Customization

To customize extraction for specific portal structures, modify:

1. **Login Methods**: `app/rpa_engine.py`
   - `login_national_insurance()`
   - `login_united_insurance()`

2. **Data Extraction**: `app/rpa_engine.py`
   - `_extract_national_policy_data()`
   - `_extract_united_policy_data()`

3. **Selectors**: Update CSS/XPath selectors based on actual portal HTML structure

## Testing

1. **Test National Insurance Login**:
   ```bash
   curl -X POST http://localhost:8000/api/trigger-rpa-extraction \
     -H "X-API-Key: your-api-key" \
     -H "Content-Type: application/json" \
     -d @example_national_request.json
   ```

2. **Check Job Status**:
   ```bash
   curl -X GET http://localhost:8000/api/job-status/{rpa_job_id} \
     -H "X-API-Key: your-api-key"
   ```

3. **Retrieve Extracted Data**:
   ```bash
   curl -X GET http://localhost:8000/api/extracted-data/{session_id} \
     -H "X-API-Key: your-api-key"
   ```

## Notes

- The system uses flexible selectors to find login fields and policy data
- If specific selectors don't work, the system tries multiple fallback options
- Screenshots are captured for evidence and debugging
- All extraction sessions are logged for audit purposes

## Troubleshooting

### Login Fails
- Verify credentials are correctly encrypted
- Check if portal structure has changed (update selectors)
- Review logs in `./logs/` directory
- Check screenshots in `./evidence/{session_id}/`

### Policy Not Found
- Verify policy number format matches portal requirements
- Check if policy exists in the portal
- Review extraction logs for specific errors

### Extraction Issues
- Portal HTML structure may have changed
- Update selectors in extraction methods
- Check browser console for JavaScript errors (run in non-headless mode for debugging)


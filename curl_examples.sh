#!/bin/bash
# Sample curl requests for Service B - RPA Automation Orchestrator

# Configuration
API_URL="http://localhost:8000"
API_KEY="your-secure-api-key-here"  # Update with your actual API key

echo "=========================================="
echo "Sample curl requests for RPA Automation"
echo "=========================================="
echo ""

# Example 1: National Insurance Policy Extraction
echo "Example 1: National Insurance Policy Extraction"
echo "-----------------------------------------------"
curl -X POST "${API_URL}/api/trigger-rpa-extraction" \
  -H "X-API-Key: ${API_KEY}" \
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

echo ""
echo ""
echo "=========================================="
echo ""

# Example 2: United Insurance Policy Extraction
echo "Example 2: United Insurance Policy Extraction"
echo "-----------------------------------------------"
curl -X POST "${API_URL}/api/trigger-rpa-extraction" \
  -H "X-API-Key: ${API_KEY}" \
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

echo ""
echo ""
echo "=========================================="
echo ""

# Example 3: Generic User Profile Extraction
echo "Example 3: Generic User Profile Extraction"
echo "-----------------------------------------------"
curl -X POST "${API_URL}/api/trigger-rpa-extraction" \
  -H "X-API-Key: ${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "automation_request": {
      "request_id": "req-user-profiles-001",
      "source_service": "Service_A",
      "priority": "normal",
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
        "account_details",
        "transaction_history"
      ],
      "pagination_handling": "auto",
      "max_records": 1000,
      "timeout_minutes": 30
    }
  }'

echo ""
echo ""
echo "=========================================="
echo ""

# Example 4: Health Check
echo "Example 4: Health Check (No API Key Required)"
echo "-----------------------------------------------"
curl -X GET "${API_URL}/health"

echo ""
echo ""


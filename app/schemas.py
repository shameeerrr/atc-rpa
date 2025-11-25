"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class Priority(str, Enum):
    """Job priority levels"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class ExtractionType(str, Enum):
    """Types of data extraction"""
    USER_PROFILES = "user_profiles"
    PRODUCT_CATALOG = "product_catalog"
    FINANCIAL_DATA = "financial_data"
    POLICY_DATA = "policy_data"


class InsurerName(str, Enum):
    """Supported insurance companies"""
    NATIONAL = "National"
    UNITED = "United"


class PolicyType(str, Enum):
    """Policy types"""
    AUTO_INSURANCE = "auto_insurance"
    HEALTH_INSURANCE = "health_insurance"
    LIFE_INSURANCE = "life_insurance"
    GENERAL_INSURANCE = "general_insurance"


class ExtractionScope(str, Enum):
    """Extraction scope"""
    FULL_POLICY_DETAILS = "full_policy_details"
    POLICY_STATUS = "policy_status"
    POLICY_SUMMARY = "policy_summary"


# Request Schemas
class Credentials(BaseModel):
    """Encrypted credentials"""
    username: Optional[str] = Field(None, description="Encrypted username or sales channel code")
    password: str = Field(..., description="Encrypted password")
    sales_channel_code: Optional[str] = Field(None, description="Sales channel code for National Insurance")


class AutomationRequest(BaseModel):
    """Automation request metadata"""
    request_id: str = Field(..., description="Unique request identifier")
    source_service: str = Field(..., description="Source service name")
    priority: Priority = Field(default=Priority.NORMAL, description="Job priority")
    requested_at: datetime = Field(default_factory=datetime.utcnow, description="Request timestamp")


class PolicyParameters(BaseModel):
    """Policy-specific parameters"""
    policy_number: Optional[str] = Field(None, description="Policy number to extract")
    insurer_name: InsurerName = Field(..., description="Insurance company name")
    policy_type: Optional[PolicyType] = Field(None, description="Type of insurance policy")
    extraction_scope: ExtractionScope = Field(default=ExtractionScope.FULL_POLICY_DETAILS, description="Scope of extraction")


class AutomationParameters(BaseModel):
    """RPA automation parameters"""
    target_website: Optional[HttpUrl] = Field(None, description="Target website URL (optional if using policy_parameters)")
    extraction_type: ExtractionType = Field(..., description="Type of extraction")
    credentials: Optional[Credentials] = Field(None, description="Login credentials")
    policy_parameters: Optional[PolicyParameters] = Field(None, description="Policy-specific parameters for insurance extraction")
    data_points_to_extract: List[str] = Field(default_factory=list, description="Data points to extract")
    pagination_handling: str = Field(default="auto", description="Pagination handling mode")
    max_records: int = Field(default=1000, ge=1, le=10000, description="Maximum records to extract")
    timeout_minutes: int = Field(default=30, ge=1, le=120, description="Timeout in minutes")


class CallbackConfiguration(BaseModel):
    """Webhook callback configuration"""
    completion_webhook: Optional[HttpUrl] = Field(None, description="Completion webhook URL")
    error_webhook: Optional[HttpUrl] = Field(None, description="Error webhook URL")
    status_update_webhook: Optional[HttpUrl] = Field(None, description="Status update webhook URL")


class TriggerRPARequest(BaseModel):
    """Complete RPA trigger request"""
    automation_request: AutomationRequest
    automation_parameters: AutomationParameters
    callback_configuration: Optional[CallbackConfiguration] = None


# Response Schemas
class JobInformation(BaseModel):
    """Job tracking information"""
    rpa_job_id: str
    queue_position: int
    estimated_start_time: Optional[datetime]
    status_endpoint: str


class TriggerRPAResponse(BaseModel):
    """Immediate response to RPA trigger request"""
    status: str = "automation_queued"
    message: str = "RPA extraction job has been queued successfully"
    job_information: JobInformation


class ExtractionSummary(BaseModel):
    """Extraction completion summary"""
    total_records_extracted: int
    data_categories: List[str]
    storage_status: str
    database_reference: str


class AccessInformation(BaseModel):
    """Data access information"""
    data_retrieval_endpoint: str
    export_options: List[str]


class CompletionResponse(BaseModel):
    """Webhook completion response"""
    status: str = "automation_completed"
    rpa_job_id: str
    completion_time: datetime
    extraction_summary: ExtractionSummary
    access_information: AccessInformation


class StatusResponse(BaseModel):
    """Job status response"""
    rpa_job_id: str
    status: str
    progress_percentage: Optional[float]
    current_step: Optional[str]
    records_processed: Optional[int]
    estimated_completion: Optional[datetime]
    error_message: Optional[str]


# Data Extraction Schemas
class PersonalInfo(BaseModel):
    """Personal information structure"""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    registration_date: Optional[str] = None


class AccountDetails(BaseModel):
    """Account details structure"""
    account_number: Optional[str] = None
    account_type: Optional[str] = None
    status: Optional[str] = None
    last_login: Optional[datetime] = None


class UserProfile(BaseModel):
    """User profile data structure"""
    user_id: str
    personal_info: Optional[Dict[str, Any]] = None
    account_details: Optional[Dict[str, Any]] = None


class Transaction(BaseModel):
    """Transaction data structure"""
    transaction_id: str
    user_id: str
    transaction_date: str
    amount: Optional[float] = None
    currency: Optional[str] = None
    type: Optional[str] = None
    description: Optional[str] = None


class DataQualityMetrics(BaseModel):
    """Data quality metrics"""
    completeness_score: Optional[float] = None
    accuracy_score: Optional[float] = None
    consistency_score: Optional[float] = None


class AutomationMetrics(BaseModel):
    """Automation performance metrics"""
    pages_crawled: int
    extraction_duration_seconds: int
    success_rate: float
    errors_encountered: int


class ExtractionMetadata(BaseModel):
    """Extraction metadata"""
    data_quality_metrics: Optional[DataQualityMetrics] = None
    automation_metrics: Optional[AutomationMetrics] = None
    evidence_files: Optional[List[str]] = None


class ExtractedData(BaseModel):
    """Complete extracted data structure"""
    user_profiles: Optional[List[Dict[str, Any]]] = None
    transactions: Optional[List[Dict[str, Any]]] = None
    additional_data: Optional[Dict[str, Any]] = None


class ExtractionSessionData(BaseModel):
    """Complete extraction session data"""
    extraction_session: Dict[str, Any]
    extracted_data: ExtractedData
    extraction_metadata: ExtractionMetadata


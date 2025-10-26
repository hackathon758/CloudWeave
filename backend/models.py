from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
import uuid
from enum import Enum


# ==================== ENUMS ====================

class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    SECURITY_ANALYST = "security_analyst"
    COMPLIANCE_MANAGER = "compliance_manager"
    DEVOPS = "devops"
    READ_ONLY = "read_only"


class CloudProvider(str, Enum):
    AWS = "aws"
    AZURE = "azure"
    GCP = "gcp"
    ORACLE = "oracle"


class FindingSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class FindingStatus(str, Enum):
    NEW = "new"
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"
    REOPENED = "reopened"


class FindingCategory(str, Enum):
    NETWORK_SECURITY = "network_security"
    IAM = "iam"
    DATA_PROTECTION = "data_protection"
    LOGGING_MONITORING = "logging_monitoring"
    COMPLIANCE = "compliance"


class ComplianceFramework(str, Enum):
    NIST_800_53 = "nist_800_53"
    CIS_AWS = "cis_aws"
    ISO_27001 = "iso_27001"
    PCI_DSS = "pci_dss"
    HIPAA = "hipaa"
    SOC_2 = "soc_2"


class AccountStatus(str, Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    PENDING = "pending"


# ==================== USER MODELS ====================

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    full_name: str
    password_hash: str
    role: UserRole = UserRole.READ_ONLY
    is_active: bool = True
    mfa_enabled: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_login: Optional[datetime] = None


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: UserRole = UserRole.READ_ONLY


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    mfa_enabled: bool
    created_at: datetime
    last_login: Optional[datetime] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ==================== CLOUD ACCOUNT MODELS ====================

class CloudAccount(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    name: str
    provider: CloudProvider
    account_id: str  # AWS Account ID, Azure Subscription ID, etc.
    credentials_encrypted: str  # Encrypted credentials
    regions: List[str] = []
    status: AccountStatus = AccountStatus.PENDING
    last_scan: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = {}


class CloudAccountCreate(BaseModel):
    name: str
    provider: CloudProvider
    account_id: str
    access_key: Optional[str] = None
    secret_key: Optional[str] = None
    role_arn: Optional[str] = None
    regions: List[str] = []


class CloudAccountResponse(BaseModel):
    id: str
    name: str
    provider: CloudProvider
    account_id: str
    regions: List[str]
    status: AccountStatus
    last_scan: Optional[datetime]
    created_at: datetime


# ==================== ASSET MODELS ====================

class Asset(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account_id: str
    provider: CloudProvider
    resource_id: str  # Cloud provider's resource ID
    resource_type: str  # EC2, S3, RDS, etc.
    resource_name: str
    region: str
    tags: Dict[str, str] = {}
    criticality: str = "medium"  # low, medium, high, critical
    is_public: bool = False
    is_shadow_it: bool = False
    configuration: Dict[str, Any] = {}
    discovered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_seen: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = {}


class AssetResponse(BaseModel):
    id: str
    account_id: str
    provider: CloudProvider
    resource_id: str
    resource_type: str
    resource_name: str
    region: str
    tags: Dict[str, str]
    criticality: str
    is_public: bool
    is_shadow_it: bool
    discovered_at: datetime
    last_seen: datetime


# ==================== SECURITY FINDING MODELS ====================

class SecurityFinding(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account_id: str
    asset_id: Optional[str] = None
    provider: CloudProvider
    title: str
    description: str
    severity: FindingSeverity
    category: FindingCategory
    status: FindingStatus = FindingStatus.NEW
    risk_score: int = 0  # 0-100
    affected_resource: Dict[str, Any] = {}
    remediation_steps: List[str] = []
    compliance_impact: List[str] = []
    assigned_to: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = {}


class FindingCreate(BaseModel):
    account_id: str
    asset_id: Optional[str] = None
    provider: CloudProvider
    title: str
    description: str
    severity: FindingSeverity
    category: FindingCategory
    risk_score: int = 0
    affected_resource: Dict[str, Any] = {}
    remediation_steps: List[str] = []
    compliance_impact: List[str] = []


class FindingResponse(BaseModel):
    id: str
    account_id: str
    asset_id: Optional[str]
    provider: CloudProvider
    title: str
    description: str
    severity: FindingSeverity
    category: FindingCategory
    status: FindingStatus
    risk_score: int
    affected_resource: Dict[str, Any]
    remediation_steps: List[str]
    compliance_impact: List[str]
    assigned_to: Optional[str]
    created_at: datetime
    updated_at: datetime


class FindingUpdate(BaseModel):
    status: Optional[FindingStatus] = None
    assigned_to: Optional[str] = None


# ==================== COMPLIANCE MODELS ====================

class ComplianceControl(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    framework: ComplianceFramework
    control_id: str
    control_name: str
    description: str
    category: str
    requirements: List[str] = []
    mapped_findings: List[str] = []  # Finding IDs
    status: str = "not_implemented"  # not_implemented, partial, implemented
    evidence_artifacts: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ComplianceScore(BaseModel):
    framework: ComplianceFramework
    overall_score: float  # 0-100
    controls_passed: int
    controls_failed: int
    controls_total: int
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ==================== REMEDIATION MODELS ====================

class RemediationTemplate(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    template_type: str  # terraform, cloudformation, arm, etc.
    template_content: str
    description: str
    preview: str
    is_auto_approved: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RemediationExecution(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    template_id: str
    executed_by: str
    status: str = "pending"  # pending, in_progress, success, failed, rolled_back
    execution_log: str = ""
    rollback_state: Optional[Dict[str, Any]] = None
    executed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None


# ==================== DASHBOARD MODELS ====================

class DashboardStats(BaseModel):
    total_assets: int = 0
    total_findings: int = 0
    critical_findings: int = 0
    high_findings: int = 0
    medium_findings: int = 0
    low_findings: int = 0
    overall_risk_score: float = 0.0
    compliance_score: float = 0.0
    findings_by_category: Dict[str, int] = {}
    assets_by_type: Dict[str, int] = {}
    recent_findings: List[FindingResponse] = []


class RiskTrend(BaseModel):
    date: datetime
    risk_score: float
    critical_count: int
    high_count: int

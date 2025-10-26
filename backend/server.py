from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timezone

# Import our models and utilities
from models import (
    User, UserCreate, UserLogin, UserResponse, Token,
    CloudAccount, CloudAccountCreate, CloudAccountResponse,
    Asset, AssetResponse,
    SecurityFinding, FindingCreate, FindingResponse, FindingUpdate,
    ComplianceScore, DashboardStats, RiskTrend,
    UserRole, FindingStatus, FindingSeverity, FindingCategory,
    CloudProvider, ComplianceFramework
)
from auth_utils import hash_password, verify_password, create_access_token, decode_access_token
from demo_data import (
    generate_demo_cloud_account, generate_demo_assets, generate_demo_findings,
    generate_demo_compliance_scores, generate_risk_trends
)


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="CloudWeave API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ==================== AUTHENTICATION DEPENDENCY ====================

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Dependency to get current authenticated user"""
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    email = payload.get("sub")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_doc = await db.users.find_one({"email": email}, {"_id": 0})
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Convert timestamp strings back to datetime
    if isinstance(user_doc.get('created_at'), str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    if isinstance(user_doc.get('updated_at'), str):
        user_doc['updated_at'] = datetime.fromisoformat(user_doc['updated_at'])
    if user_doc.get('last_login') and isinstance(user_doc.get('last_login'), str):
        user_doc['last_login'] = datetime.fromisoformat(user_doc['last_login'])
    
    return User(**user_doc)


# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Register a new user"""
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=hash_password(user_data.password),
        role=user_data.role
    )
    
    user_dict = user.model_dump()
    user_dict['created_at'] = user_dict['created_at'].isoformat()
    user_dict['updated_at'] = user_dict['updated_at'].isoformat()
    if user_dict.get('last_login'):
        user_dict['last_login'] = user_dict['last_login'].isoformat()
    
    await db.users.insert_one(user_dict)
    
    return UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        mfa_enabled=user.mfa_enabled,
        created_at=user.created_at,
        last_login=user.last_login
    )


@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    """Login and get access token"""
    user_doc = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    
    if not user_doc or not verify_password(credentials.password, user_doc["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    await db.users.update_one(
        {"email": credentials.email},
        {"$set": {"last_login": datetime.now(timezone.utc).isoformat()}}
    )
    
    # Create access token
    access_token = create_access_token(data={"sub": credentials.email})
    
    # Convert timestamps
    if isinstance(user_doc.get('created_at'), str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    if isinstance(user_doc.get('updated_at'), str):
        user_doc['updated_at'] = datetime.fromisoformat(user_doc['updated_at'])
    if user_doc.get('last_login') and isinstance(user_doc.get('last_login'), str):
        user_doc['last_login'] = datetime.fromisoformat(user_doc['last_login'])
    
    user = User(**user_doc)
    user_response = UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        mfa_enabled=user.mfa_enabled,
        created_at=user.created_at,
        last_login=datetime.now(timezone.utc)
    )
    
    return Token(access_token=access_token, user=user_response)


@api_router.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        is_active=current_user.is_active,
        mfa_enabled=current_user.mfa_enabled,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )


# ==================== CLOUD ACCOUNT ROUTES ====================

@api_router.post("/cloud-accounts", response_model=CloudAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_cloud_account(
    account_data: CloudAccountCreate,
    current_user: User = Depends(get_current_user)
):
    """Connect a new cloud account"""
    # For MVP, we'll create a demo account
    # In production, this would validate credentials and store encrypted
    account = CloudAccount(
        user_id=current_user.id,
        name=account_data.name,
        provider=account_data.provider,
        account_id=account_data.account_id,
        credentials_encrypted="encrypted_credentials_here",
        regions=account_data.regions,
        status="connected"
    )
    
    account_dict = account.model_dump()
    account_dict['created_at'] = account_dict['created_at'].isoformat()
    account_dict['updated_at'] = account_dict['updated_at'].isoformat()
    if account_dict.get('last_scan'):
        account_dict['last_scan'] = account_dict['last_scan'].isoformat()
    
    await db.cloud_accounts.insert_one(account_dict)
    
    return CloudAccountResponse(
        id=account.id,
        name=account.name,
        provider=account.provider,
        account_id=account.account_id,
        regions=account.regions,
        status=account.status,
        last_scan=account.last_scan,
        created_at=account.created_at
    )


@api_router.get("/cloud-accounts", response_model=List[CloudAccountResponse])
async def list_cloud_accounts(current_user: User = Depends(get_current_user)):
    """List all cloud accounts for current user"""
    accounts = await db.cloud_accounts.find({"user_id": current_user.id}, {"_id": 0}).to_list(100)
    
    for account in accounts:
        if isinstance(account.get('created_at'), str):
            account['created_at'] = datetime.fromisoformat(account['created_at'])
        if isinstance(account.get('updated_at'), str):
            account['updated_at'] = datetime.fromisoformat(account['updated_at'])
        if account.get('last_scan') and isinstance(account.get('last_scan'), str):
            account['last_scan'] = datetime.fromisoformat(account['last_scan'])
    
    return [CloudAccountResponse(**acc) for acc in accounts]


@api_router.post("/cloud-accounts/demo", response_model=CloudAccountResponse)
async def create_demo_account(current_user: User = Depends(get_current_user)):
    """Create a demo AWS account with sample data"""
    # Create demo account
    demo_account = generate_demo_cloud_account(current_user.id)
    await db.cloud_accounts.insert_one(demo_account)
    
    # Generate demo assets
    demo_assets = generate_demo_assets(demo_account["id"], count=50)
    if demo_assets:
        await db.assets.insert_many(demo_assets)
    
    # Generate demo findings
    demo_findings = generate_demo_findings(demo_account["id"], demo_assets, count=100)
    if demo_findings:
        await db.findings.insert_many(demo_findings)
    
    # Convert timestamps
    if isinstance(demo_account.get('created_at'), str):
        demo_account['created_at'] = datetime.fromisoformat(demo_account['created_at'])
    if isinstance(demo_account.get('last_scan'), str):
        demo_account['last_scan'] = datetime.fromisoformat(demo_account['last_scan'])
    
    return CloudAccountResponse(
        id=demo_account["id"],
        name=demo_account["name"],
        provider=CloudProvider(demo_account["provider"]),
        account_id=demo_account["account_id"],
        regions=demo_account["regions"],
        status=demo_account["status"],
        last_scan=demo_account.get("last_scan"),
        created_at=demo_account["created_at"]
    )


# ==================== ASSET ROUTES ====================

@api_router.get("/assets", response_model=List[AssetResponse])
async def list_assets(
    account_id: Optional[str] = None,
    resource_type: Optional[str] = None,
    is_public: Optional[bool] = None,
    is_shadow_it: Optional[bool] = None,
    current_user: User = Depends(get_current_user)
):
    """List all assets with optional filters"""
    query = {}
    
    if account_id:
        # Verify user owns this account
        account = await db.cloud_accounts.find_one({"id": account_id, "user_id": current_user.id})
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        query["account_id"] = account_id
    
    if resource_type:
        query["resource_type"] = resource_type
    if is_public is not None:
        query["is_public"] = is_public
    if is_shadow_it is not None:
        query["is_shadow_it"] = is_shadow_it
    
    assets = await db.assets.find(query, {"_id": 0}).to_list(1000)
    
    for asset in assets:
        if isinstance(asset.get('discovered_at'), str):
            asset['discovered_at'] = datetime.fromisoformat(asset['discovered_at'])
        if isinstance(asset.get('last_seen'), str):
            asset['last_seen'] = datetime.fromisoformat(asset['last_seen'])
    
    return [AssetResponse(**asset) for asset in assets]


@api_router.get("/assets/{asset_id}", response_model=AssetResponse)
async def get_asset(asset_id: str, current_user: User = Depends(get_current_user)):
    """Get a specific asset"""
    asset = await db.assets.find_one({"id": asset_id}, {"_id": 0})
    
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    if isinstance(asset.get('discovered_at'), str):
        asset['discovered_at'] = datetime.fromisoformat(asset['discovered_at'])
    if isinstance(asset.get('last_seen'), str):
        asset['last_seen'] = datetime.fromisoformat(asset['last_seen'])
    
    return AssetResponse(**asset)


# ==================== FINDINGS ROUTES ====================

@api_router.get("/findings", response_model=List[FindingResponse])
async def list_findings(
    account_id: Optional[str] = None,
    severity: Optional[FindingSeverity] = None,
    status: Optional[FindingStatus] = None,
    category: Optional[FindingCategory] = None,
    current_user: User = Depends(get_current_user)
):
    """List all security findings with optional filters"""
    query = {}
    
    if account_id:
        query["account_id"] = account_id
    if severity:
        query["severity"] = severity.value
    if status:
        query["status"] = status.value
    if category:
        query["category"] = category.value
    
    findings = await db.findings.find(query, {"_id": 0}).sort("risk_score", -1).to_list(1000)
    
    for finding in findings:
        if isinstance(finding.get('created_at'), str):
            finding['created_at'] = datetime.fromisoformat(finding['created_at'])
        if isinstance(finding.get('updated_at'), str):
            finding['updated_at'] = datetime.fromisoformat(finding['updated_at'])
        if finding.get('resolved_at') and isinstance(finding.get('resolved_at'), str):
            finding['resolved_at'] = datetime.fromisoformat(finding['resolved_at'])
    
    return [FindingResponse(**finding) for finding in findings]


@api_router.get("/findings/{finding_id}", response_model=FindingResponse)
async def get_finding(finding_id: str, current_user: User = Depends(get_current_user)):
    """Get a specific finding"""
    finding = await db.findings.find_one({"id": finding_id}, {"_id": 0})
    
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    
    if isinstance(finding.get('created_at'), str):
        finding['created_at'] = datetime.fromisoformat(finding['created_at'])
    if isinstance(finding.get('updated_at'), str):
        finding['updated_at'] = datetime.fromisoformat(finding['updated_at'])
    if finding.get('resolved_at') and isinstance(finding.get('resolved_at'), str):
        finding['resolved_at'] = datetime.fromisoformat(finding['resolved_at'])
    
    return FindingResponse(**finding)


@api_router.patch("/findings/{finding_id}", response_model=FindingResponse)
async def update_finding(
    finding_id: str,
    update_data: FindingUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update a finding (status, assignment)"""
    finding = await db.findings.find_one({"id": finding_id}, {"_id": 0})
    
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    
    update_dict = {}
    if update_data.status:
        update_dict["status"] = update_data.status.value
        if update_data.status == FindingStatus.RESOLVED:
            update_dict["resolved_at"] = datetime.now(timezone.utc).isoformat()
    if update_data.assigned_to:
        update_dict["assigned_to"] = update_data.assigned_to
    
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    await db.findings.update_one({"id": finding_id}, {"$set": update_dict})
    
    # Get updated finding
    updated_finding = await db.findings.find_one({"id": finding_id}, {"_id": 0})
    
    if isinstance(updated_finding.get('created_at'), str):
        updated_finding['created_at'] = datetime.fromisoformat(updated_finding['created_at'])
    if isinstance(updated_finding.get('updated_at'), str):
        updated_finding['updated_at'] = datetime.fromisoformat(updated_finding['updated_at'])
    if updated_finding.get('resolved_at') and isinstance(updated_finding.get('resolved_at'), str):
        updated_finding['resolved_at'] = datetime.fromisoformat(updated_finding['resolved_at'])
    
    return FindingResponse(**updated_finding)


# ==================== COMPLIANCE ROUTES ====================

@api_router.get("/compliance/scores", response_model=List[ComplianceScore])
async def get_compliance_scores(current_user: User = Depends(get_current_user)):
    """Get compliance scores for all frameworks"""
    # For demo, generate scores
    demo_scores = generate_demo_compliance_scores()
    
    for score in demo_scores:
        if isinstance(score.get('last_updated'), str):
            score['last_updated'] = datetime.fromisoformat(score['last_updated'])
    
    return [ComplianceScore(**score) for score in demo_scores]


# ==================== DASHBOARD ROUTES ====================

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    account_id: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Get dashboard statistics"""
    query = {}
    if account_id:
        query["account_id"] = account_id
    
    # Count assets
    total_assets = await db.assets.count_documents(query)
    
    # Count findings by severity
    total_findings = await db.findings.count_documents(query)
    critical_findings = await db.findings.count_documents({**query, "severity": "critical"})
    high_findings = await db.findings.count_documents({**query, "severity": "high"})
    medium_findings = await db.findings.count_documents({**query, "severity": "medium"})
    low_findings = await db.findings.count_documents({**query, "severity": "low"})
    
    # Calculate overall risk score (weighted average)
    findings = await db.findings.find(query, {"_id": 0, "risk_score": 1}).to_list(10000)
    if findings:
        overall_risk_score = sum(f["risk_score"] for f in findings) / len(findings)
    else:
        overall_risk_score = 0.0
    
    # Findings by category
    findings_by_category = {}
    for category in FindingCategory:
        count = await db.findings.count_documents({**query, "category": category.value})
        if count > 0:
            findings_by_category[category.value] = count
    
    # Assets by type
    assets = await db.assets.find(query, {"_id": 0, "resource_type": 1}).to_list(10000)
    assets_by_type = {}
    for asset in assets:
        resource_type = asset["resource_type"]
        assets_by_type[resource_type] = assets_by_type.get(resource_type, 0) + 1
    
    # Recent findings (top 10)
    recent_findings_data = await db.findings.find(query, {"_id": 0}).sort("created_at", -1).limit(10).to_list(10)
    
    for finding in recent_findings_data:
        if isinstance(finding.get('created_at'), str):
            finding['created_at'] = datetime.fromisoformat(finding['created_at'])
        if isinstance(finding.get('updated_at'), str):
            finding['updated_at'] = datetime.fromisoformat(finding['updated_at'])
        if finding.get('resolved_at') and isinstance(finding.get('resolved_at'), str):
            finding['resolved_at'] = datetime.fromisoformat(finding['resolved_at'])
    
    recent_findings = [FindingResponse(**f) for f in recent_findings_data]
    
    # Get compliance score (average of all frameworks)
    compliance_scores = generate_demo_compliance_scores()
    compliance_score = sum(s["overall_score"] for s in compliance_scores) / len(compliance_scores) if compliance_scores else 0.0
    
    return DashboardStats(
        total_assets=total_assets,
        total_findings=total_findings,
        critical_findings=critical_findings,
        high_findings=high_findings,
        medium_findings=medium_findings,
        low_findings=low_findings,
        overall_risk_score=round(overall_risk_score, 2),
        compliance_score=round(compliance_score, 2),
        findings_by_category=findings_by_category,
        assets_by_type=assets_by_type,
        recent_findings=recent_findings
    )


@api_router.get("/dashboard/risk-trends", response_model=List[RiskTrend])
async def get_risk_trends(days: int = 30, current_user: User = Depends(get_current_user)):
    """Get risk trend data"""
    trends = generate_risk_trends(days)
    
    for trend in trends:
        if isinstance(trend.get('date'), str):
            trend['date'] = datetime.fromisoformat(trend['date'])
    
    return [RiskTrend(**trend) for trend in trends]


# ==================== ROOT ROUTE ====================

@api_router.get("/")
async def root():
    return {
        "message": "CloudWeave API v1.0",
        "status": "operational",
        "documentation": "/docs"
    }


@api_router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}


# Include the router in the main app
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

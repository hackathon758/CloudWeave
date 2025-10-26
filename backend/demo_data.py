"""
Demo data generator for CloudWeave platform
This provides realistic demo data for users to explore features without connecting AWS
"""

from datetime import datetime, timezone, timedelta
import random
from models import (
    CloudProvider, FindingSeverity, FindingStatus, FindingCategory,
    ComplianceFramework, AccountStatus
)

# Sample data for generating realistic demo content
AWS_REGIONS = ["us-east-1", "us-west-2", "eu-west-1", "ap-southeast-1"]

RESOURCE_TYPES = [
    "EC2 Instance", "S3 Bucket", "RDS Database", "Lambda Function",
    "VPC", "Security Group", "IAM Role", "IAM User", "CloudTrail",
    "ECS Cluster", "Load Balancer", "CloudWatch Log Group"
]

FINDING_TITLES = {
    "critical": [
        "S3 Bucket Publicly Accessible with Sensitive Data",
        "RDS Database Publicly Accessible",
        "Security Group Allows Unrestricted SSH Access (0.0.0.0/0)",
        "IAM User with Administrative Access and No MFA",
        "Encryption Not Enabled for EBS Volumes",
    ],
    "high": [
        "Security Group Allows Unrestricted RDP Access",
        "S3 Bucket Versioning Not Enabled",
        "CloudTrail Logging Not Enabled",
        "IAM Password Policy Does Not Meet Requirements",
        "KMS Key Rotation Not Enabled",
        "Root Account Access Keys Present",
    ],
    "medium": [
        "Security Group Rule Allows Broad Access",
        "VPC Flow Logs Not Enabled",
        "S3 Bucket Logging Not Enabled",
        "IAM Role with Overly Permissive Policies",
        "EC2 Instance Without Monitoring Enabled",
        "Unused Security Group Detected",
    ],
    "low": [
        "EC2 Instance Using Outdated AMI",
        "S3 Bucket Tags Missing",
        "Unused Elastic IP Detected",
        "IAM Access Key Not Rotated in 90+ Days",
        "CloudWatch Alarm Not Configured",
    ]
}

COMPLIANCE_FRAMEWORKS_DATA = {
    "nist_800_53": {
        "name": "NIST 800-53",
        "controls": ["AC-1", "AC-2", "AC-3", "AC-17", "AU-1", "AU-2", "CM-7", "IA-2", "SC-7", "SI-4"]
    },
    "cis_aws": {
        "name": "CIS AWS Foundations Benchmark",
        "controls": ["1.1", "1.2", "2.1", "2.2", "2.3", "3.1", "4.1", "4.2"]
    },
    "iso_27001": {
        "name": "ISO 27001",
        "controls": ["A.9.2.1", "A.9.4.1", "A.12.4.1", "A.14.2.5", "A.18.1.3"]
    },
    "pci_dss": {
        "name": "PCI-DSS v4.0",
        "controls": ["1.2.1", "2.2.1", "8.2.1", "10.2.1"]
    },
    "hipaa": {
        "name": "HIPAA",
        "controls": ["164.308(a)(1)", "164.308(a)(3)", "164.312(a)(1)", "164.312(e)(1)"]
    },
    "soc_2": {
        "name": "SOC 2",
        "controls": ["CC6.1", "CC6.6", "CC7.2", "CC8.1"]
    }
}


def generate_demo_cloud_account(user_id: str):
    """Generate a demo AWS cloud account"""
    return {
        "id": f"demo-account-{random.randint(1000, 9999)}",
        "user_id": user_id,
        "name": "Demo AWS Account",
        "provider": CloudProvider.AWS.value,
        "account_id": f"{random.randint(100000000000, 999999999999)}",
        "credentials_encrypted": "demo-encrypted-credentials",
        "regions": random.sample(AWS_REGIONS, k=random.randint(2, 4)),
        "status": AccountStatus.CONNECTED.value,
        "last_scan": datetime.now(timezone.utc).isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "metadata": {"is_demo": True}
    }


def generate_demo_assets(account_id: str, count: int = 50):
    """Generate demo assets for an AWS account"""
    assets = []
    
    for i in range(count):
        resource_type = random.choice(RESOURCE_TYPES)
        region = random.choice(AWS_REGIONS)
        is_public = random.random() < 0.15  # 15% chance of being public
        is_shadow_it = random.random() < 0.05  # 5% chance of shadow IT
        criticality_weights = [0.1, 0.3, 0.5, 0.1]  # critical, high, medium, low
        criticality = random.choices(["critical", "high", "medium", "low"], weights=criticality_weights)[0]
        
        asset = {
            "id": f"asset-{random.randint(10000, 99999)}",
            "account_id": account_id,
            "provider": CloudProvider.AWS.value,
            "resource_id": f"{'i' if resource_type == 'EC2 Instance' else 'res'}-{random.randint(100000000, 999999999)}",
            "resource_type": resource_type,
            "resource_name": f"{resource_type.lower().replace(' ', '-')}-{random.randint(1, 100)}",
            "region": region,
            "tags": {
                "Environment": random.choice(["Production", "Staging", "Development"]),
                "Owner": random.choice(["Engineering", "DevOps", "Security", "Data"]),
                "CostCenter": f"CC-{random.randint(1000, 9999)}"
            },
            "criticality": criticality,
            "is_public": is_public,
            "is_shadow_it": is_shadow_it,
            "configuration": {},
            "discovered_at": (datetime.now(timezone.utc) - timedelta(days=random.randint(1, 90))).isoformat(),
            "last_seen": datetime.now(timezone.utc).isoformat(),
            "metadata": {"is_demo": True}
        }
        assets.append(asset)
    
    return assets


def generate_demo_findings(account_id: str, assets: list, count: int = 100):
    """Generate demo security findings"""
    findings = []
    
    severity_distribution = {
        FindingSeverity.CRITICAL: 0.15,
        FindingSeverity.HIGH: 0.25,
        FindingSeverity.MEDIUM: 0.35,
        FindingSeverity.LOW: 0.25
    }
    
    categories = list(FindingCategory)
    statuses = [FindingStatus.NEW, FindingStatus.OPEN, FindingStatus.IN_PROGRESS, FindingStatus.RESOLVED]
    status_weights = [0.3, 0.4, 0.2, 0.1]
    
    for i in range(count):
        severity = random.choices(
            list(severity_distribution.keys()),
            weights=list(severity_distribution.values())
        )[0]
        
        category = random.choice(categories)
        status = random.choices(statuses, weights=status_weights)[0]
        
        # Select appropriate title based on severity
        titles = FINDING_TITLES[severity.value]
        title = random.choice(titles)
        
        # Risk score calculation
        severity_scores = {
            FindingSeverity.CRITICAL: random.randint(80, 100),
            FindingSeverity.HIGH: random.randint(60, 79),
            FindingSeverity.MEDIUM: random.randint(40, 59),
            FindingSeverity.LOW: random.randint(20, 39)
        }
        risk_score = severity_scores[severity]
        
        # Select a random asset
        asset = random.choice(assets) if assets else None
        
        finding = {
            "id": f"finding-{random.randint(10000, 99999)}",
            "account_id": account_id,
            "asset_id": asset["id"] if asset else None,
            "provider": CloudProvider.AWS.value,
            "title": title,
            "description": f"Security misconfiguration detected: {title}. This violates security best practices and may expose your infrastructure to potential threats.",
            "severity": severity.value,
            "category": category.value,
            "status": status.value,
            "risk_score": risk_score,
            "affected_resource": {
                "type": asset["resource_type"] if asset else "Unknown",
                "id": asset["resource_id"] if asset else "N/A",
                "name": asset["resource_name"] if asset else "N/A"
            },
            "remediation_steps": [
                "Review the security configuration",
                "Apply the recommended security policy",
                "Verify the changes in your cloud console",
                "Run a rescan to confirm remediation"
            ],
            "compliance_impact": random.sample([f.value for f in ComplianceFramework], k=random.randint(1, 3)),
            "assigned_to": None,
            "created_at": (datetime.now(timezone.utc) - timedelta(days=random.randint(0, 30))).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "resolved_at": None if status != FindingStatus.RESOLVED else datetime.now(timezone.utc).isoformat(),
            "metadata": {"is_demo": True}
        }
        findings.append(finding)
    
    return findings


def generate_demo_compliance_scores():
    """Generate demo compliance scores for all frameworks"""
    scores = []
    
    for framework_key, framework_data in COMPLIANCE_FRAMEWORKS_DATA.items():
        total_controls = len(framework_data["controls"])
        passed = random.randint(int(total_controls * 0.5), int(total_controls * 0.9))
        failed = total_controls - passed
        overall_score = (passed / total_controls) * 100
        
        score = {
            "framework": framework_key,
            "overall_score": round(overall_score, 2),
            "controls_passed": passed,
            "controls_failed": failed,
            "controls_total": total_controls,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        scores.append(score)
    
    return scores


def generate_risk_trends(days: int = 30):
    """Generate risk trend data for the past N days"""
    trends = []
    base_risk = 65
    
    for i in range(days, 0, -1):
        date = datetime.now(timezone.utc) - timedelta(days=i)
        
        # Simulate improving security posture over time
        risk_score = base_risk - (days - i) * 0.5 + random.uniform(-5, 5)
        risk_score = max(30, min(90, risk_score))  # Keep between 30-90
        
        critical_count = int(risk_score / 10) + random.randint(-2, 2)
        high_count = int(risk_score / 5) + random.randint(-5, 5)
        
        trends.append({
            "date": date.isoformat(),
            "risk_score": round(risk_score, 2),
            "critical_count": max(0, critical_count),
            "high_count": max(0, high_count)
        })
    
    return trends

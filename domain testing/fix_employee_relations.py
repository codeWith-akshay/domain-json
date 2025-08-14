#!/usr/bin/env python3
"""
Script to fix all Employee relation ambiguities in the Prisma schema file.
"""

import re

# Read the file
with open('Public-Revenue-Treasury-Management.prisma', 'r') as f:
    content = f.read()

# Dictionary of Employee relation mappings
# Format: "field_name": "relation_name"
employee_relations = {
    # CostCenter
    'manager': 'CostCenterManager',
    
    # BankAccount
    'owner': 'BankAccountOwner',
    
    # CashPosition
    'cashPositionOwner': 'CashPositionOwner',
    
    # CashFlowForecast
    'forecastOwner': 'CashFlowForecastOwner',
    
    # DebtInstrument
    'debtOwner': 'DebtInstrumentOwner',
    
    # DebtSchedule
    'debtScheduleOwner': 'DebtScheduleOwner',
    
    # InterestPayment
    'interestPaymentOwner': 'InterestPaymentOwner',
    
    # DebtHolder
    'debtHolderOwner': 'DebtHolderOwner',
    
    # Grant
    'grantOwner': 'GrantOwner',
    
    # GrantDisbursement
    'disbursementOwner': 'GrantDisbursementOwner',
    
    # GrantRecipient
    'recipientOwner': 'GrantRecipientOwner',
    
    # InvestmentTransaction
    'transactionOwner': 'InvestmentTransactionOwner',
    
    # AssetClass
    'assetClassOwner': 'AssetClassOwner',
    
    # InvestigationCase
    'investigator': 'InvestigationCaseInvestigator',
    'caseOwner': 'InvestigationCaseOwner',
    
    # AuditReport
    'generatedBy': 'AuditReportGenerator',
    'reportOwner': 'AuditReportOwner',
    
    # DebtReport
    'reportOwner': 'DebtReportOwner',
    
    # DebtSummary
    'summaryOwner': 'DebtSummaryOwner',
    
    # DebtCompliance
    'complianceOwner': 'DebtComplianceOwner',
    
    # LegalCase
    'assignedTo': 'LegalCaseAssignee',
    'caseOwner': 'LegalCaseOwner',
    
    # ComplianceIssue
    'assignedTo': 'ComplianceIssueAssignee',
    'issueOwner': 'ComplianceIssueOwner',
    
    # RegulatoryRequirement
    'regulationOwner': 'RegulatoryRequirementOwner',
    
    # ComplianceAction
    'assignedTo': 'ComplianceActionAssignee',
    'actionOwner': 'ComplianceActionOwner',
    
    # UserSession
    'user': 'UserSessionUser',
    'sessionOwner': 'UserSessionOwner',
    
    # AccessLog
    'user': 'AccessLogUser',
    'accessOwner': 'AccessLogOwner',
    
    # SecurityPolicy
    'policyOwner': 'SecurityPolicyOwner',
    
    # PasswordReset
    'user': 'PasswordResetUser',
    'resetOwner': 'PasswordResetOwner',
}

# Replace Employee relations without proper relation names
for field_name, relation_name in employee_relations.items():
    # Pattern to match Employee relations without proper @relation names
    pattern = f'{field_name}\\s+Employee\\?\\s+@relation\\(fields:'
    replacement = f'{field_name} Employee? @relation("{relation_name}", fields:'
    
    # Only replace if it doesn't already have a relation name
    old_pattern = f'{field_name}\\s+Employee\\?\\s+@relation\\(fields:'
    if re.search(old_pattern, content):
        content = re.sub(old_pattern, replacement, content)

# Write the fixed content back
with open('Public-Revenue-Treasury-Management.prisma', 'w') as f:
    f.write(content)

print("Fixed Employee relation ambiguities!")

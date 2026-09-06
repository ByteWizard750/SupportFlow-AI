#!/usr/bin/env python3
"""
This script replaces the local development database with a controlled
demo dataset. It is intended for local demonstration/testing only.

SAFETY GUARANTEES:
1. It must be manually executed; it NEVER runs automatically on app startup.
2. It creates a timestamped backup of the existing supportflow.db before modifying anything.
3. It makes ZERO external Gemini or embedding API calls (100% deterministic seed data).
4. It does NOT modify or alter any database schema or application code.
5. It computes relative timestamps from datetime.now(timezone.utc) so SLA states
   (On Track, At Risk, Breached, Met) are generated naturally and dynamically.
"""

import os
import sys
import shutil
import sqlite3
import json
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any

# Ensure project root is in python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from database.database import init_db, DEFAULT_DB_PATH
from services.sla_service import calculate_sla_status, SLA_TARGET_HOURS


def format_ts(dt: datetime) -> str:
    """Formats a UTC datetime object to standard SQLite timestamp string."""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def seed_demo_dataset(db_path: str = DEFAULT_DB_PATH) -> None:
    """
    Safely backs up existing supportflow.db and populates a rich, realistic
    enterprise support dataset covering all SLA statuses, departments, and priorities.
    """
    print("=" * 70)
    print("SupportFlow AI — Controlled Demo Data Seeding Utility")
    print("=" * 70)
    print("WARNING: This script replaces the local development database with a")
    print("controlled demo dataset. It is intended for local demonstration/testing only.")
    print("-" * 70)

    # 1. Verification and Timestamped Backup
    if os.path.exists(db_path):
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"supportflow.db.backup_{timestamp_str}"
        backup_path = os.path.join(os.path.dirname(db_path), backup_filename)

        if os.path.exists(backup_path):
            raise FileExistsError(f"Backup file already exists: {backup_path}")

        shutil.copy2(db_path, backup_path)
        print(f"✓ Created verified safety backup at:\n  --> {backup_path}")
        os.remove(db_path)
        print("✓ Reset previous development database.")
    else:
        print("• No existing supportflow.db found; initializing new database.")

    # 2. Initialize fresh production schema
    init_db(db_path)
    print("✓ Initialized standard SQLite schema tables.")

    # 3. Reference Anchor Time (UTC)
    now = datetime.now(timezone.utc)

    # 4. Controlled Demo Dataset (15 Realistic Enterprise Tickets)
    # Designed to naturally produce:
    # - 6 On Track tickets (< 75% SLA target elapsed)
    # - 3 At Risk tickets (75% - 95% SLA target elapsed)
    # - 2 Breached tickets (> 100% SLA target elapsed, unresolved)
    # - 4 Met tickets (resolved with resolution duration <= SLA target)
    demo_tickets: List[Dict[str, Any]] = [
        # ==================== GROUP 1: ON TRACK (6 Tickets) ====================
        {
            # Ticket 1: Critical — 4h target, elapsed 0.8h (20% used) -> ON TRACK
            "customer_name": "Elena Rostova (Apex Global)",
            "subject": "Production database webhook sync failing after v2.4 upgrade",
            "description": "Our webhook receiver is receiving 500 errors from the sync service following this morning's v2.4 platform rollout. Full stack traces and request IDs have been captured.",
            "status": "In Progress",
            "created_offset_hours": 0.8,
            "analysis": {
                "category": "Technical Issue",
                "department": "Technical Support",
                "priority": "Critical",
                "sentiment": "Frustrated",
                "reasoning": "Production data synchronization pipeline interrupted immediately following software deployment. High operational impact."
            },
            "rag": {
                "suggested_response": "Hello Elena,\n\nWe have initiated an expedited technical escalation regarding your v2.4 webhook sync errors. Our engineering on-call has isolated a schema mismatch on the receiver payload. Please review our Technical Support and System FAQ on 500 errors while we deploy hotfix v2.4.1.",
                "retrieved_sources": [
                    "Technical Support and System FAQ (Troubleshooting 500 Internal Server Errors and Outages)",
                    "Technical Support and System FAQ (API Limits and Rate Throttling)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 2: High — 12h target, elapsed 2.5h (20.8% used) -> ON TRACK
            "customer_name": "Marcus Vance (CloudScale Logistics)",
            "subject": "Discrepancy in monthly compute usage on August invoice",
            "description": "Our August invoice #INV-8821 lists 14,200 compute-hours, but our internal monitoring dashboard records only 11,800. Could you please reconcile the invoice line items?",
            "status": "AI Analyzed",
            "created_offset_hours": 2.5,
            "analysis": {
                "category": "Billing and Payments",
                "department": "Billing Support",
                "priority": "High",
                "sentiment": "Neutral",
                "reasoning": "Invoice line item dispute on high-tier monthly statement. Requires ledger audit between billing records and telemetry data."
            },
            "rag": {
                "suggested_response": "Dear Marcus,\n\nThank you for reaching out. Under our Billing and Payment Policy (Invoices and Receipts), itemized receipts with tax and line-item details are generated for every transaction. We have pulled your August billing ledger to reconcile the 2,400 compute-hour variance.",
                "retrieved_sources": [
                    "Billing and Payment Policy (Invoices and Receipts)",
                    "Billing and Payment Policy (Billing Cycles)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 3: Medium — 24h target, elapsed 3.0h (12.5% used) -> ON TRACK
            "customer_name": "Sarah Jenkins (Nordic Retail)",
            "subject": "Single Sign-On (SSO) SAML certificate renewal question",
            "description": "Our Okta IdP signing certificate expires in 14 days. We need technical guidance on rotating the X.509 certificate without disconnecting active employee sessions.",
            "status": "AI Analyzed",
            "created_offset_hours": 3.0,
            "analysis": {
                "category": "Account and Login",
                "department": "Account Support",
                "priority": "Medium",
                "sentiment": "Neutral",
                "reasoning": "Standard enterprise authentication maintenance with 14-day lead time. Zero active service interruption."
            },
            "rag": {
                "suggested_response": "Hi Sarah,\n\nRotating your SAML signing certificate can be executed smoothly. In your Admin Console under Security > SSO > SAML 2.0, you can upload the secondary X.509 certificate in advance before making it primary per our Account Access and Security FAQ.",
                "retrieved_sources": [
                    "Account Access and Security FAQ (User Roles and Access Permissions)",
                    "Account Access and Security FAQ (Two-Factor Authentication (2FA))"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 4: Medium — 24h target, elapsed 6.0h (25.0% used) -> ON TRACK
            "customer_name": "Liam O'Connor (Horizon Creative)",
            "subject": "Bulk CSV export timeout when filtering by custom date ranges",
            "description": "When attempting to export more than 5,000 transaction records as CSV, the browser spinner spins indefinitely before returning a 504 Gateway Timeout.",
            "status": "In Progress",
            "created_offset_hours": 6.0,
            "analysis": {
                "category": "Technical Issue",
                "department": "Technical Support",
                "priority": "Medium",
                "sentiment": "Frustrated",
                "reasoning": "Heavy query causing worker timeout during large report generation. Non-critical backend query optimization required."
            },
            "rag": {
                "suggested_response": "Hello Liam,\n\nThank you for reporting this issue. Under our Technical Support and System FAQ, CSV uploads and exports must adhere to file and buffer size limits. For record sets exceeding 5,000 entries, our asynchronous background export ensures timeout-free delivery.",
                "retrieved_sources": [
                    "Technical Support and System FAQ (Supported File Formats and Upload Limits)",
                    "Technical Support and System FAQ (API Limits and Rate Throttling)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 5: Low — 48h target, elapsed 8.0h (16.7% used) -> ON TRACK
            "customer_name": "Amina Al-Mansoor (FinTech Solutions)",
            "subject": "Inquiry regarding annual Enterprise contract seat expansion",
            "description": "Our engineering department is onboarding 25 new developers next month. What are our options for adding seats to our existing annual Tier-3 contract with prorated billing?",
            "status": "AI Analyzed",
            "created_offset_hours": 8.0,
            "analysis": {
                "category": "Subscription",
                "department": "Subscription Support",
                "priority": "Low",
                "sentiment": "Positive",
                "reasoning": "Commercial expansion inquiry from an existing enterprise client. Informational request with long-range timeline."
            },
            "rag": {
                "suggested_response": "Hello Amina,\n\nWe are delighted to support your team's expansion! Under Section 2 of our Subscription Plans and Upgrade Policy (Upgrading Your Subscription), account upgrades take effect immediately with prorated billing for the remainder of your billing cycle.",
                "retrieved_sources": [
                    "Subscription Plans and Upgrade Policy (Subscription Tiers and Features)",
                    "Subscription Plans and Upgrade Policy (Upgrading Your Subscription)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 6: Unassigned (New) — 24h default target, elapsed 0.5h (2.1% used) -> ON TRACK
            "customer_name": "David Kim (Nexus Analytics)",
            "subject": "Question about webhook payload schema for user role updates",
            "description": "Hi team, we are planning to ingest role modification events into our SIEM. Does the current webhook payload emit both previous and updated role attributes?",
            "status": "New",
            "created_offset_hours": 0.5,
            "analysis": None,
            "rag": None,
            "resolution": None
        },

        # ==================== GROUP 2: AT RISK (3 Tickets) ====================
        {
            # Ticket 7: Critical — 4h target, elapsed 3.3h (82.5% used, 0.7h left) -> AT RISK
            "customer_name": "Carlos Mendez (Veritas Health)",
            "subject": "Emergency: Clinician portal SSO authentication intermittent failures",
            "description": "Our medical staff cannot reliably log into the patient records view. They are seeing intermittent 504 gateway timeout errors on the OAuth callback URL during shift change.",
            "status": "In Progress",
            "created_offset_hours": 3.3,
            "analysis": {
                "category": "Technical Issue",
                "department": "Technical Support",
                "priority": "Critical",
                "sentiment": "Frustrated",
                "reasoning": "High-urgency medical workflow affected. SLA consumption at 82.5%. Immediate senior engineer intervention required to avert breach."
            },
            "rag": {
                "suggested_response": "Carlos,\n\nOur site reliability team has been paged with highest priority regarding the clinician OAuth timeouts. We have routed traffic through our secondary cluster while inspecting error logs per our Technical Support and System FAQ.",
                "retrieved_sources": [
                    "Technical Support and System FAQ (Troubleshooting 500 Internal Server Errors and Outages)",
                    "Account Access and Security FAQ (Account Lockout Policy)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 8: High — 12h target, elapsed 10.2h (85.0% used, 1.8h left) -> AT RISK
            "customer_name": "Rachel Green (Beacon Marketing)",
            "subject": "Payment gateway charged corporate card twice for quarterly renewal",
            "description": "Our corporate credit card was billed $897 twice on our quarterly Pro renewal invoice #INV-9821. Please issue an immediate refund for the duplicate transaction.",
            "status": "In Progress",
            "created_offset_hours": 10.2,
            "analysis": {
                "category": "Billing and Payments",
                "department": "Billing Support",
                "priority": "High",
                "sentiment": "Frustrated",
                "reasoning": "Double-billing error with high customer agitation. SLA window closing within 1.8 hours. Prioritize credit card refund processing."
            },
            "rag": {
                "suggested_response": "Dear Rachel,\n\nWe sincerely apologize for the duplicate charge on invoice #INV-9821. Under Section 4 of our Refund and Cancellation Policy (Duplicate and Erroneous Charges), duplicate transactions are verified and refunded immediately.",
                "retrieved_sources": [
                    "Refund and Cancellation Policy (Duplicate and Erroneous Charges)",
                    "Billing and Payment Policy (Updating Payment Details)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 9: Medium — 24h target, elapsed 20.5h (85.4% used, 3.5h left) -> AT RISK
            "customer_name": "Zackary Taylor (Swift Logistics)",
            "subject": "Audit log download link returns 403 Forbidden error",
            "description": "As workspace administrator, I requested raw security audit logs for our annual compliance review. The generated download link gives an access denied 403 error.",
            "status": "AI Analyzed",
            "created_offset_hours": 20.5,
            "analysis": {
                "category": "Account and Login",
                "department": "Account Support",
                "priority": "Medium",
                "sentiment": "Neutral",
                "reasoning": "Permission signature on S3 presigned URL expired or misconfigured. Approaching 85% of SLA window."
            },
            "rag": {
                "suggested_response": "Hi Zackary,\n\nUnder our Account Access and Security FAQ, administrator sessions and security exports expire to protect sensitive data. We have regenerated a fresh download link and confirmed your Admin permission tier.",
                "retrieved_sources": [
                    "Account Access and Security FAQ (User Roles and Access Permissions)",
                    "Account Access and Security FAQ (Session Expiration and Inactivity Timeouts)"
                ]
            },
            "resolution": None
        },

        # ==================== GROUP 3: BREACHED (2 Tickets) ====================
        {
            # Ticket 10: High — 12h target, elapsed 16.0h (133% used, overdue 4.0h) -> BREACHED
            "customer_name": "Fiona Gallagher (Starlight Media)",
            "subject": "Urgent: Video transcoding batch pipeline stalled",
            "description": "All scheduled video encoding jobs have been stuck in 'Processing' status for over 14 hours. High-priority client delivery deadlines are now compromised.",
            "status": "In Progress",
            "created_offset_hours": 16.0,
            "analysis": {
                "category": "Technical Issue",
                "department": "Technical Support",
                "priority": "High",
                "sentiment": "Frustrated",
                "reasoning": "Transcoding queue worker node deadlocked. SLA target of 12 hours breached by 4 hours. Requires priority supervisor notification."
            },
            "rag": {
                "suggested_response": "Dear Fiona,\n\nWe apologize for the delay with your encoding pipeline. Our engineering team has cleared the hung queue workers and verified supported media formats per our Technical Support and System FAQ.",
                "retrieved_sources": [
                    "Technical Support and System FAQ (Troubleshooting 500 Internal Server Errors and Outages)",
                    "Technical Support and System FAQ (Supported File Formats and Upload Limits)"
                ]
            },
            "resolution": None
        },
        {
            # Ticket 11: Medium — 24h target, elapsed 32.0h (133% used, overdue 8.0h) -> BREACHED
            "customer_name": "Nathan Drake (Uncharted Tech)",
            "subject": "VAT tax exemption certificate not applied to annual invoice",
            "description": "We submitted our EU VAT exemption certificate three weeks ago, but our recent annual invoice INV-2026-4412 still includes 20% VAT. Please credit the VAT difference.",
            "status": "AI Analyzed",
            "created_offset_hours": 32.0,
            "analysis": {
                "category": "Billing and Payments",
                "department": "Billing Support",
                "priority": "Medium",
                "sentiment": "Neutral",
                "reasoning": "Tax exemption document review delay. Ticket has exceeded 24-hour resolution SLA by 8 hours. Requires immediate billing specialist credit memo."
            },
            "rag": {
                "suggested_response": "Hello Nathan,\n\nThank you for following up. Under our Billing and Payment Policy (Invoices and Receipts), itemized tax adjustments can be credited directly to your account. We have reviewed your invoice INV-2026-4412 and applied the tax credit.",
                "retrieved_sources": [
                    "Billing and Payment Policy (Invoices and Receipts)",
                    "Billing and Payment Policy (Billing Cycles)"
                ]
            },
            "resolution": None
        },

        # ==================== GROUP 4: MET (4 Resolved Tickets) ====================
        {
            # Ticket 12: High — 12h target, created 28h ago, resolved 22h ago (took 6.0h <= 12.0h) -> MET
            "customer_name": "Kavita Sen (Quantum Labs)",
            "subject": "API rate limit threshold clarification for real-time telemetry",
            "description": "We are deploying our IoT sensor fleet and need to verify the burst rate limit per minute on the ingestion endpoints to avoid 429 throttling.",
            "status": "Resolved",
            "created_offset_hours": 28.0,
            "resolved_offset_hours": 22.0,  # Took 6.0 hours (<= 12.0h target)
            "analysis": {
                "category": "Technical Issue",
                "department": "Technical Support",
                "priority": "High",
                "sentiment": "Neutral",
                "reasoning": "Architecture query regarding API burst limits. High priority resolved efficiently within 6 hours."
            },
            "rag": {
                "suggested_response": "Hi Kavita,\n\nUnder our Technical Support and System FAQ (API Limits and Rate Throttling), our Enterprise Plan supports 100,000 API requests per rolling 60-minute window with automated 429 throttling headers.",
                "retrieved_sources": [
                    "Technical Support and System FAQ (API Limits and Rate Throttling)",
                    "Technical Support and System FAQ (Supported File Formats and Upload Limits)"
                ]
            },
            "resolution": {
                "agent_response": "Hi Kavita,\n\nUnder our Technical Support and System FAQ (API Limits and Rate Throttling), our Enterprise Plan supports 100,000 API requests per rolling 60-minute window. We have also whitelisted your telemetry staging cluster IPs. Please reach out if you need additional burst quota.",
                "status": "Resolved"
            }
        },
        {
            # Ticket 13: Medium — 24h target, created 36h ago, resolved 26h ago (took 10.0h <= 24.0h) -> MET
            "customer_name": "Oliver Twist (Boutique Software)",
            "subject": "Refund request following accidental plan downgrade",
            "description": "I accidentally clicked downgrade to the Starter plan instead of switching billing cycles. I submitted this cancellation within 2 hours per your 14-day money-back guarantee.",
            "status": "Resolved",
            "created_offset_hours": 36.0,
            "resolved_offset_hours": 26.0,  # Took 10.0 hours (<= 24.0h target)
            "analysis": {
                "category": "Refund",
                "department": "Billing Support",
                "priority": "Medium",
                "sentiment": "Neutral",
                "reasoning": "Customer eligible for full reversal under 14-day money-back refund policy. Resolved within 10 hours."
            },
            "rag": {
                "suggested_response": "Hello Oliver,\n\nUnder Section 1 of our Refund and Cancellation Policy (14-Day Money-Back Guarantee), new subscription purchases are 100% refundable within 14 calendar days. We have restored your Pro subscription features and processed the refund.",
                "retrieved_sources": [
                    "Refund and Cancellation Policy (14-Day Money-Back Guarantee)",
                    "Subscription Plans and Upgrade Policy (Downgrading Your Subscription)"
                ]
            },
            "resolution": {
                "agent_response": "Hello Oliver,\n\nUnder Section 1 of our Refund and Cancellation Policy (14-Day Money-Back Guarantee), we have restored your previous Pro plan status with zero disruption and refunded the transaction to your original payment method.",
                "status": "Resolved"
            }
        },
        {
            # Ticket 14: Low — 48h target, created 60h ago, resolved 42h ago (took 18.0h <= 48.0h) -> MET
            "customer_name": "Chloe Zhao (Horizon Architecture)",
            "subject": "How to transfer primary account ownership to new CFO",
            "description": "Our current organization owner is transitioning roles. We need to transfer administrative billing and organization ownership to our incoming CFO.",
            "status": "Resolved",
            "created_offset_hours": 60.0,
            "resolved_offset_hours": 42.0,  # Took 18.0 hours (<= 48.0h target)
            "analysis": {
                "category": "Account and Login",
                "department": "Account Support",
                "priority": "Low",
                "sentiment": "Positive",
                "reasoning": "Routine administrative ownership transfer. Completed in 18 hours well within 48h Low SLA."
            },
            "rag": {
                "suggested_response": "Hi Chloe,\n\nUnder Section 5 of our Account Access and Security FAQ (User Roles and Access Permissions), organization Owners can assign roles and transfer primary administrative authority under Account Settings > Team Members.",
                "retrieved_sources": [
                    "Account Access and Security FAQ (User Roles and Access Permissions)",
                    "Account Access and Security FAQ (Two-Factor Authentication (2FA))"
                ]
            },
            "resolution": {
                "agent_response": "Hi Chloe,\n\nWe have verified authorization from both email addresses and completed the organization owner transfer to your incoming CFO per our User Roles and Access Permissions policy. Receipts have been delivered to both accounts.",
                "status": "Resolved"
            }
        },
        {
            # Ticket 15: Critical — 4h target, created 10h ago, resolved 7.5h ago (took 2.5h <= 4.0h) -> MET
            "customer_name": "Devon Walsh (Vanguard Systems)",
            "subject": "Critical service outage: EU-Central cluster DNS resolution failure",
            "description": "Our customer-facing portal reported total connectivity failure due to recurring DNS timeouts on the EU-Central ingress gateway endpoints.",
            "status": "Resolved",
            "created_offset_hours": 10.0,
            "resolved_offset_hours": 7.5,  # Took 2.5 hours (<= 4.0h target)
            "analysis": {
                "category": "Technical Issue",
                "department": "Technical Support",
                "priority": "Critical",
                "sentiment": "Frustrated",
                "reasoning": "Critical outage resolved within 2.5 hours via upstream BGP reroute. SLA Met."
            },
            "rag": {
                "suggested_response": "Devon,\n\nOur network engineering team identified an upstream BGP routing failure affecting the EU-Central gateway. In accordance with our Technical Support and System FAQ, traffic has been diverted to our failover ingress route.",
                "retrieved_sources": [
                    "Technical Support and System FAQ (Troubleshooting 500 Internal Server Errors and Outages)",
                    "Technical Support and System FAQ (API Limits and Rate Throttling)"
                ]
            },
            "resolution": {
                "agent_response": "Devon,\n\nOur network engineering team rerouted upstream transit links and resolved the DNS timeouts within 2.5 hours. All EU-Central ingress nodes are fully operational and verified by our monitoring suite.",
                "status": "Resolved"
            }
        },
    ]

    # 5. Insert records into SQLite
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    analysis_count = 0
    rag_count = 0
    resolution_count = 0

    for item in demo_tickets:
        created_dt = now - timedelta(hours=item["created_offset_hours"])
        created_str = format_ts(created_dt)

        cursor.execute(
            """
            INSERT INTO tickets (customer_name, subject, description, status, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                item["customer_name"],
                item["subject"],
                item["description"],
                item["status"],
                created_str,
            )
        )
        ticket_id = cursor.lastrowid

        # Insert analysis if present
        if item["analysis"]:
            a = item["analysis"]
            cursor.execute(
                """
                INSERT INTO ticket_analyses (ticket_id, category, priority, sentiment, department, reasoning, analyzed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    a["category"],
                    a["priority"],
                    a["sentiment"],
                    a["department"],
                    a["reasoning"],
                    created_str,
                )
            )
            analysis_count += 1

        # Insert RAG response if present
        if item["rag"]:
            r = item["rag"]
            cursor.execute(
                """
                INSERT INTO ticket_rag_responses (ticket_id, suggested_response, retrieved_sources, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    r["suggested_response"],
                    json.dumps(r["retrieved_sources"]),
                    created_str,
                )
            )
            rag_count += 1

        # Insert resolution if present
        if item["resolution"] and item.get("resolved_offset_hours") is not None:
            res = item["resolution"]
            resolved_dt = now - timedelta(hours=item["resolved_offset_hours"])
            resolved_str = format_ts(resolved_dt)

            cursor.execute(
                """
                INSERT INTO ticket_resolutions (ticket_id, agent_response, status, resolved_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    res["agent_response"],
                    res["status"],
                    resolved_str,
                    resolved_str,
                )
            )
            resolution_count += 1

    conn.commit()
    conn.close()

    # 6. Independent SLA Recalculation & Distribution Audit
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    rows = c.execute(
        """
        SELECT t.id, t.customer_name, t.status, t.created_at,
               a.priority, r.resolved_at
        FROM tickets t
        LEFT JOIN ticket_analyses a ON t.id = a.ticket_id
        LEFT JOIN ticket_resolutions r ON t.id = r.ticket_id
        ORDER BY t.id ASC
        """
    ).fetchall()

    status_dist: Dict[str, int] = {}
    priority_dist: Dict[str, int] = {}
    sla_dist: Dict[str, int] = {}

    for r in rows:
        st = r["status"]
        pr = r["priority"] or "Unassigned"
        sla = calculate_sla_status(r["created_at"], r["priority"], r["status"], r["resolved_at"])
        sla_st = sla["sla_status"]

        status_dist[st] = status_dist.get(st, 0) + 1
        priority_dist[pr] = priority_dist.get(pr, 0) + 1
        sla_dist[sla_st] = sla_dist.get(sla_st, 0) + 1

    conn.close()

    # 7. Print Comprehensive Verification Report
    print("-" * 70)
    print("DEMO SEEDING COMPLETED SUCCESSFULLY")
    print("-" * 70)
    print(f"Total tickets created:           {len(demo_tickets)}")
    print(f"Total analyses created:          {analysis_count}")
    print(f"Total RAG responses created:     {rag_count}")
    print(f"Total resolution records created:{resolution_count}")
    print("\nTicket Status Distribution:")
    for k, v in sorted(status_dist.items()):
        print(f"  - {k:15s}: {v}")
    print("\nPriority Distribution:")
    for k, v in sorted(priority_dist.items()):
        print(f"  - {k:15s}: {v}")
    print("\nSLA Verification Distribution:")
    for k, v in sorted(sla_dist.items()):
        print(f"  - {k:15s}: {v}")
    print("-" * 70)
    print(f"SLA Compliance Rate (Active + Met): {round((len(demo_tickets) - sla_dist.get('Breached', 0)) / len(demo_tickets) * 100, 1)}%")
    print("=" * 70)


if __name__ == "__main__":
    seed_demo_dataset()

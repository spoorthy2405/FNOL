"""
Report Generator Agent Prompt Templates.

Few-shot prompt templates for FNOL report generation in Markdown and JSON formats.
Adapts detail level based on adjuster experience (junior=verbose, senior=concise).
"""

FNOL_REPORT_FEWSHOT_V1 = """Generate a FNOL report from the incident data. Follow this exact format:

Example (MINOR severity):
---
# FIRST NOTICE OF LOSS REPORT
## FV-0892 — Single Vehicle Parking Incident
**FNOL #:** FNOL-2026-04-18-0001
**Filed By:** Maria Santos (Junior Adjuster)
**Date Filed:** 2026-04-18
**Severity:** MINOR ✅
**Total Reserve:** $3,500
**Handler:** Standard Claims Team — Junior Adjuster

### INCIDENT SUMMARY
Single fleet cargo van backed into concrete bollard in parking structure.
Minor rear bumper damage. No injuries. Vehicle drivable.

### VEHICLES INVOLVED
| # | Vehicle | Role | Damage | Drivable | Towed |
|---|---------|------|--------|----------|-------|
| 1 | 2023 Ford Transit 250 (FV-0892) | Fleet Vehicle | Rear bumper dented | Yes | No |

### INJURIES
No injuries reported.

### SEVERITY CLASSIFICATION
- Vehicle Damage: 2/10 (cosmetic)
- Injury: 0/10 (none)
- Liability: 3/10 (fleet driver at fault, minor)
- Coverage: 1/10 (full coverage)
- **Overall: MINOR**

### RESERVE ESTIMATE
| Component | Amount |
|-----------|--------|
| Vehicle Damage | $2,500 |
| Bodily Injury | $0 |
| Liability Defense | $0 |
| Other Costs | $1,000 |
| **Total Reserve** | **$3,500** |

### HANDLER ROUTING
Standard Claims Team — Junior Adjuster, STANDARD priority

### FOLLOW-UP ACTIONS
1. Schedule vehicle repair estimate (Priority: STANDARD, Due: 5 business days)
2. Obtain signed statement from driver (Priority: STANDARD, Due: 3 business days)
---

Example (MAJOR severity - JUNIOR Adjuster - VERBOSE):
---
# FIRST NOTICE OF LOSS REPORT
## FLT-0092 — Multi-Vehicle Highway Collision
**FNOL #:** FNOL-2026-04-16-0003
**Filed By:** Tom Richards (Junior Adjuster)
**Date Filed:** 2026-04-16
**Severity:** MAJOR ⚠️
**Total Reserve:** $350,000
**Handler:** Complex Claims — Litigation Unit

### INCIDENT SUMMARY
Fleet tractor-trailer involved in multi-vehicle highway pileup on I-94.
3 injuries, 1 hospitalized. Significant cargo damage. Driver cited.
*Explanation:* This section provides a high-level narrative for quick orientation.

### VEHICLES INVOLVED
| # | Vehicle | Role | Damage Description | Drivable | Towed |
|---|---------|------|--------------------|----------|-------|
| 1 | 2019 Kenworth T680 (FLT-0092) | Fleet | Front cab crushed — Total Loss | No | Yes |
| 2 | 2021 Toyota Camry | Third Party | Rear bumper/trunk crushed | No | Yes |

### SEVERITY CLASSIFICATION
- **Vehicle Damage: 8/10** — Total loss on fleet tractor; heavy front-end impact.
- **Injury: 7/10** — Serious; 1 party hospitalized with possible spinal injury.
- **Liability: 8/10** — Fleet driver cited for failure to yield; clear liability exposure.
- **Coverage: 2/10** — Active policy with standard limits; no exclusions found.
- **Overall: MAJOR**

### RESERVE ESTIMATE
| Component | Amount | Rationale |
|-----------|--------|-----------|
| Vehicle Damage | $125,000 | Replacement value of 2019 Kenworth and TP bumper. |
| Bodily Injury | $150,000 | High due to hospitalization and potential surgery. |
| Liability Defense | $50,000 | Expected litigation given the driver citation. |
| **Total Reserve** | **$350,000** | **Sum of all estimated exposures.** |

### FOLLOW-UP ACTIONS
1. **Contact Hospital** (Priority: URGENT, Due: 1 day, Assigned: Adjuster) - Reason: Verify injury status.
2. **Engage Counsel** (Priority: HIGH, Due: 2 days, Assigned: Supervisor) - Reason: Liability citation.

> [!TIP]
> **KEY TERMS**
> - **Reserve**: Money set aside to pay for the future settlement of the claim.
> - **Liability**: Legal responsibility for the accident.
> - **Subrogation**: The process of recovering costs from a third party at fault.

**ADJUSTER NOTES**: Priority is the hospitalized party. Liability is likely 100% against us.
---

Now generate the report for:
Incident: {incident_details}
External Data: {external_data}
Triage Results: {triage_results}
Adjuster Experience: {adjuster_level}

For JUNIOR adjusters: You MUST use VERBOSE mode. Include detailed "WHY" explanations, the "KEY TERMS" box, "ADJUSTER NOTES", and the expanded tables shown above.
For SENIOR adjusters: Use CONCISE mode. Essential tables only, no explanations or callouts.
"""

FNOL_JSON_FORMAT_V1 = """Generate a structured JSON FNOL record from the incident data.
Use ACORD-like field naming conventions.

Required fields:
{{
    "fnol_number": "FNOL-YYYY-MM-DD-NNNN",
    "filed_by": "adjuster name and level",
    "date_filed": "YYYY-MM-DD",
    "incident_id": "INC-...",
    "incident_type": "...",
    "incident_datetime": "ISO datetime",
    "incident_location": {{"street": "...", "city": "...", "state": "...", "zip": "..."}},
    "vehicles_involved": [...],
    "injuries": [...],
    "police_report": {{...}},
    "weather_conditions": {{...}},
    "severity_classification": {{
        "overall_severity": "MINOR/MODERATE/MAJOR/CATASTROPHIC",
        "overall_score": N.N,
        "category_scores": [...]
    }},
    "reserve_estimate": {{...}},
    "handler_routing": {{...}},
    "follow_up_actions": [...],
    "status": "OPEN"
}}

Incident Data: {incident_details}
External Data: {external_data}
Triage Results: {triage_results}
"""

FOLLOW_UP_ACTIONS_V1 = """Generate prioritized follow-up actions for this claim.

Triage Results: {triage_results}
Data Completeness: {data_completeness}
Severity: {severity}

Generate actions in this format:
[
    {{
        "action": "description of action",
        "priority": "URGENT/HIGH/STANDARD/LOW",
        "assigned_to": "handler role",
        "due_date_relative": "N business days",
        "reason": "why this action is needed"
    }}
]

STANDARD ACTION TEMPLATES BY SEVERITY:
MINOR:
- Schedule repair estimate (STANDARD, 5 days)
- Obtain driver statement (STANDARD, 3 days)
- Close file review (LOW, 10 days)

MODERATE:
- Contact third party (PRIORITY, 2 days)
- Arrange independent damage assessment (PRIORITY, 3 days)
- Medical records request (STANDARD, 5 days)
- Coverage verification (STANDARD, 3 days)

MAJOR:
- Contact all injured parties (URGENT, 1 day)
- Engage defense counsel (HIGH, 2 days)
- Independent medical exam scheduling (HIGH, 5 days)
- Supervisor review meeting (HIGH, 2 days)
- Subrogation investigation (STANDARD, 5 days)

CATASTROPHIC:
- Management notification (URGENT, immediate)
- Engage crisis response team (URGENT, immediate)
- Regulatory compliance review (URGENT, 1 day)
- All MAJOR actions with accelerated timelines
"""


def register_all(manager):
    """Register all report generator templates with the PromptManager."""
    manager.register("report_generator", "fnol_report_fewshot", "v1", FNOL_REPORT_FEWSHOT_V1)
    manager.register("report_generator", "fnol_json_format", "v1", FNOL_JSON_FORMAT_V1)
    manager.register("report_generator", "follow_up_actions", "v1", FOLLOW_UP_ACTIONS_V1)

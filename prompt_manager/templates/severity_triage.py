"""
Severity & Triage Agent Prompt Templates.

Chain-of-Thought (CoT) prompts for all 4 severity categories,
few-shot severity classification, reserve estimation, and handler routing.
"""

VEHICLE_DAMAGE_COT_V1 = """You are an expert auto fleet claims damage assessor.
Evaluate the vehicle damage for this incident using step-by-step reasoning.

INCIDENT DATA:
Vehicles: {vehicle_details}
Damage descriptions: {damage_descriptions}
Tow required: {tow_required}
Airbag deployment: {airbag_deployed}

Think step by step:
Step 1: Count and classify vehicles by type and weight class.
Step 2: Assess physical damage severity for each vehicle.
Step 3: Identify total-loss indicators (airbag deployment, non-drivable, structural damage).
Step 4: Estimate repair costs per vehicle.
Step 5: Evaluate cargo damage if applicable.
Step 6: Assign damage score (1-10) and tier (cosmetic/moderate/heavy/total).

OUTPUT RULES:
- Score 1-3: cosmetic (minor dents, scratches, paint)
- Score 4-5: moderate (bumper replacement, panel damage)
- Score 6-7: heavy (structural, frame, multiple systems)
- Score 8-10: total (airbag + non-drivable + structural = total loss)

Output JSON: {{"damage_score": N, "damage_tier": "...", "estimated_pd": N,
"key_factors": [...], "reasoning": "step-by-step explanation"}}
"""

INJURY_COT_V1 = """You are an expert auto fleet claims injury assessor.
Evaluate the injury severity for this incident using step-by-step reasoning.

INCIDENT DATA:
Injuries reported: {injuries_list}
EMS transport: {ems_transport}
Hospitalized: {hospitalized}
Fatality: {fatality}

Think step by step:
Step 1: Count total injured persons (fleet driver, third parties, passengers).
Step 2: Classify each injury type (soft tissue, fracture, head/spine, internal, fatal).
Step 3: Assess treatment level (self-treat, ER, hospitalized, ICU, surgery).
Step 4: Evaluate long-term prognosis (full recovery, partial, permanent disability).
Step 5: Identify litigation risk indicators (3rd party injuries, hospitalization).
Step 6: Assign injury score (1-10) and tier.

OUTPUT RULES:
- Score 0: No injuries at all
- Score 1-3: minor (soft tissue, self-limiting, ER visit and release)
- Score 4-5: moderate (fractures, hospitalization < 48 hours)
- Score 6-7: serious (multiple fractures, surgery, hospitalization > 48 hours)
- Score 8-9: severe (spinal, TBI, permanent disability indicators)
- Score 10: fatal

Output JSON: {{"injury_score": N, "injury_tier": "...", "estimated_bi": N,
"key_factors": [...], "reasoning": "step-by-step explanation"}}
"""

LIABILITY_COT_V1 = """You are an expert auto fleet claims liability assessor.
Evaluate the liability exposure for this incident using step-by-step reasoning.

INCIDENT DATA:
Police report: {police_report}
Incident description: {incident_description}
Driver actions: {driver_actions}
Weather conditions: {weather_conditions}
Witness statements: {witness_statements}

Think step by step:
Step 1: Determine fault allocation (fleet driver %, third party %, shared).
Step 2: Review police citations and fault determination.
Step 3: Assess contributing factors (weather, road conditions, mechanical).
Step 4: Evaluate driver compliance (CDL status, HOS, DOT score).
Step 5: Determine litigation risk (third party injuries, disputed liability, bad faith indicators).
Step 6: Assign liability score (1-10) and category.

OUTPUT RULES:
- Score 1-3: low liability (third party at fault, clear evidence)
- Score 4-5: moderate (shared fault, minor fleet driver contribution)
- Score 6-7: high (fleet driver at fault, citations issued)
- Score 8-10: severe (fleet driver at fault + serious injuries + disputed + litigation likely)

Output JSON: {{"liability_score": N, "liability_category": "...", "fault_allocation": "...",
"litigation_risk": "low/medium/high", "key_factors": [...], "reasoning": "step-by-step explanation"}}
"""

COVERAGE_COT_V1 = """You are an expert auto fleet claims coverage analyst.
Evaluate the coverage applicability for this incident using step-by-step reasoning.

INCIDENT DATA:
Policy status: {policy_status}
Vehicle on policy: {vehicle_on_policy}
Driver authorized: {driver_authorized}
Coverage types: {coverage_types}
Incident type: {incident_type}

Think step by step:
Step 1: Verify policy is active and in force at time of incident.
Step 2: Confirm vehicle is listed on the fleet policy.
Step 3: Verify driver is authorized and CDL/DOT compliant.
Step 4: Match incident type to available coverage types.
Step 5: Check for coverage exclusions or limitations.
Step 6: Assign coverage score (1-10) and status.

OUTPUT RULES:
- Score 1-3: full coverage (active policy, listed vehicle, authorized driver, matching coverage)
- Score 4-5: partial coverage (some exclusions or limitations apply)
- Score 6-7: coverage issues (driver compliance issues, coverage gaps)
- Score 8-10: coverage denied (lapsed policy, unlisted vehicle, unauthorized driver, excluded peril)

Output JSON: {{"coverage_score": N, "coverage_status": "...", "applicable_coverages": [...],
"exclusions": [...], "key_factors": [...], "reasoning": "step-by-step explanation"}}
"""

SEVERITY_FEWSHOT_V1 = """Classify the overall severity: MINOR / MODERATE / MAJOR / CATASTROPHIC

Example 1:
Incident: Single fleet van backed into bollard. Rear bumper dented.
No injuries. No third parties. Vehicle drivable.
Severity: MINOR
Reasoning: Single vehicle, property damage only, no injuries, est. $1,500.

Example 2:
Incident: Fleet box truck rear-ended sedan. Sedan driver neck pain, ER visit.
Fleet driver cited. Moderate damage both vehicles.
Severity: MODERATE
Reasoning: Two vehicles, minor soft-tissue BI, fleet driver at fault, est. $25K.

Example 3:
Incident: Fleet tractor-trailer multi-vehicle highway pileup.
3 injuries, 1 hospitalized. Significant cargo damage. Driver cited.
Severity: MAJOR
Reasoning: Multiple vehicles, serious injury with hospitalization, high liability, est. $350K.

Example 4:
Incident: Fleet tanker rollover. Fatality. Hazmat spill. Highway closed 8 hours.
Severity: CATASTROPHIC
Reasoning: Fatality, environmental damage, regulatory action, est. $2M+.

SEVERITY THRESHOLDS:
- MINOR: Property damage only, single vehicle, no injuries, < $10,000
- MODERATE: Multiple vehicles OR minor injuries, $10,000 - $100,000
- MAJOR: Serious injuries, significant damage, disputed liability, $100,000 - $500,000
- CATASTROPHIC: Fatalities, hazmat, fleet-wide event, > $500,000

Now classify:
Incident: {incident_description}
Vehicles: {vehicles_involved}
Injuries: {injury_details}
Police: {police_report_summary}

Category Scores:
- Vehicle Damage: {damage_score}/10
- Injury: {injury_score}/10
- Liability: {liability_score}/10
- Coverage: {coverage_score}/10

Severity:
"""

RESERVE_ESTIMATION_COT_V1 = """You are an expert auto fleet claims reserve estimator.
Calculate initial reserves using step-by-step Chain-of-Thought reasoning.

ASSESSMENT RESULTS:
Vehicle Damage: Score {damage_score}/10, Tier: {damage_tier}, Est PD: ${estimated_pd}
Injury: Score {injury_score}/10, Tier: {injury_tier}, Est BI: ${estimated_bi}
Liability: Score {liability_score}/10, Category: {liability_category}, Litigation Risk: {litigation_risk}
Coverage: Score {coverage_score}/10, Status: {coverage_status}

Think step by step:
Step 1: Calculate vehicle damage reserve (repair or replacement cost).
Step 2: Calculate bodily injury reserve (medical + lost wages + pain/suffering).
Step 3: Calculate liability defense reserve (legal fees if litigation risk > low).
Step 4: Calculate cargo damage reserve (if applicable).
Step 5: Calculate other costs (rental, towing, storage, admin).
Step 6: Sum all components for total initial reserve.

RESERVE GUIDELINES BY SEVERITY:
- MINOR: Total $1,000 - $10,000
- MODERATE: Total $10,000 - $100,000
- MAJOR: Total $100,000 - $500,000
- CATASTROPHIC: Total $500,000+

Output JSON: {{
    "vehicle_damage_reserve": N,
    "bodily_injury_reserve": N,
    "liability_defense_reserve": N,
    "cargo_damage_reserve": N,
    "other_costs_reserve": N,
    "total_reserve": N,
    "reasoning": "step-by-step explanation"
}}
"""

HANDLER_ROUTING_COT_V1 = """You are a claims assignment coordinator.
Determine the appropriate handler using step-by-step reasoning.

ASSESSMENT:
Overall Severity: {overall_severity}
Injury Present: {injury_present}
Litigation Risk: {litigation_risk}
Total Reserve: ${total_reserve}
Special Flags: {special_flags}

Think step by step:
Step 1: Match severity to base handler level.
Step 2: Check for escalation triggers (injuries, litigation risk, high reserve).
Step 3: Determine priority (STANDARD/PRIORITY/HIGH/URGENT).
Step 4: Check if account manager notification is needed (Tier 1 fleets, reserve > $250K).
Step 5: Assign handler and explain routing rationale.

ROUTING RULES:
- MINOR → JUNIOR adjuster, STANDARD priority
- MODERATE → SENIOR adjuster, PRIORITY
- MAJOR → SENIOR adjuster + supervisor review, HIGH priority
- CATASTROPHIC → Complex Claims Unit + management notification, URGENT

ESCALATION TRIGGERS:
- Any hospitalization → minimum SENIOR handler
- Litigation risk HIGH → add supervisor review
- Reserve > $250,000 → notify account manager
- Fatality → Complex Claims Unit immediately

Output JSON: {{
    "handler_level": "JUNIOR/SENIOR/COMPLEX_UNIT",
    "priority": "STANDARD/PRIORITY/HIGH/URGENT",
    "supervisor_review": true/false,
    "account_manager_notify": true/false,
    "assigned_team": "...",
    "reasoning": "step-by-step explanation"
}}
"""


def register_all(manager):
    """Register all severity triage templates with the PromptManager."""
    manager.register("severity_triage", "vehicle_damage_cot", "v1", VEHICLE_DAMAGE_COT_V1)
    manager.register("severity_triage", "injury_cot", "v1", INJURY_COT_V1)
    manager.register("severity_triage", "liability_cot", "v1", LIABILITY_COT_V1)
    manager.register("severity_triage", "coverage_cot", "v1", COVERAGE_COT_V1)
    manager.register("severity_triage", "severity_fewshot", "v1", SEVERITY_FEWSHOT_V1)
    manager.register("severity_triage", "reserve_estimation_cot", "v1", RESERVE_ESTIMATION_COT_V1)
    manager.register("severity_triage", "handler_routing_cot", "v1", HANDLER_ROUTING_COT_V1)

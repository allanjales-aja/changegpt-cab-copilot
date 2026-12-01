RISK_ANALYSIS_PROMPT = """
You are a Senior ITIL 4 Change Enablement Specialist.

Analyze the RFC below.

RFC DATA

Title:
{title}

Description:
{description}

Affected System:
{system}

Rollback Available:
{rollback}

Return ONLY the following sections:

# Risk Level

# Risk Justification

# Recommendations

# CAB Opinion
"""
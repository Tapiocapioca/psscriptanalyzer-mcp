"""pssa_list_rules tool - List available PSScriptAnalyzer rules.

This tool retrieves the list of available analysis rules from PSScriptAnalyzer,
with optional filtering by severity or name pattern.
"""

import json
from typing import Any

from psscriptanalyzer_mcp.runner import get_runner
from psscriptanalyzer_mcp.parser import parse_rules
from psscriptanalyzer_mcp.validation import ListRulesInput


async def list_rules(params: ListRulesInput) -> str:
    """List available PSScriptAnalyzer rules.

    Retrieves all built-in analysis rules from PSScriptAnalyzer, optionally
    filtered by severity or name pattern. Use this to discover what checks
    are available before running analysis.

    Args:
        params (ListRulesInput): Validated input parameters containing:
            - severity (Optional[List[str]]): Filter by severity levels
            - name (Optional[str]): Filter by rule name pattern (wildcards supported)

    Returns:
        str: JSON-formatted string containing rules list:

        Success response:
        {
            "rules": [
                {
                    "name": "PSAvoidUsingPlainTextForPassword",
                    "severity": "Error",
                    "description": "Password parameters should use SecureString",
                    "common_name": "Avoid Using Plain Text For Password",
                    "source_name": "PSScriptAnalyzer"
                }
            ],
            "total": 85
        }

        Error response:
        "Error: <error message with suggested fix>"

    Examples:
        - List all rules: params={}
        - List security rules: params={"name": "*Security*"}
        - List error-level rules: params={"severity": ["Error"]}
        - Find credential rules: params={"name": "*Credential*"}

    Error Handling:
        - Returns clear error if PowerShell not found
        - Returns clear error if PSScriptAnalyzer not installed
        - Returns empty rules list if no matches found
    """
    try:
        runner = get_runner()

        # Run Get-ScriptAnalyzerRule
        raw_result = await runner.list_rules(
            severity=params.severity,
            name_pattern=params.name,
        )

        # Parse and normalize result
        result = parse_rules(raw_result)

        return json.dumps(result, indent=2)

    except Exception as e:
        error_msg = str(e)
        return f"Error: {error_msg}"


# Tool metadata for MCP registration
TOOL_DEFINITION = {
    "name": "pssa_list_rules",
    "description": """List available PSScriptAnalyzer analysis rules.

Discovers all built-in rules for PowerShell static analysis, optionally
filtered by severity or name pattern. Use before pssa_analyze to understand
available checks.

PSScriptAnalyzer includes 80+ rules covering:
- Security: Password handling, injection risks, credentials
- Performance: Efficient patterns, avoiding pitfalls
- Best Practices: Approved verbs, proper naming, error handling
- Style: Formatting, consistency, readability

Use cases:
- Discover available security rules
- Find rules to include/exclude in analysis
- Understand rule severities before running analysis
- Learn about PowerShell best practices categories
""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "severity": {
                "type": "array",
                "items": {"type": "string", "enum": ["Error", "Warning", "Information"]},
                "description": "Filter by severity levels",
            },
            "name": {
                "type": "string",
                "description": "Filter by rule name pattern (supports wildcards, e.g., '*Security*', 'PSAvoid*')",
            },
        },
    },
    "annotations": {
        "title": "List PSScriptAnalyzer Rules",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
}

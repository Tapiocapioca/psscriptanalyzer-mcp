"""pssa_get_rule_info tool - Get detailed rule documentation.

This tool retrieves detailed information about a specific PSScriptAnalyzer rule,
including description, rationale, and examples.
"""

import json
from typing import Any

from psscriptanalyzer_mcp.runner import get_runner
from psscriptanalyzer_mcp.parser import parse_rule
from psscriptanalyzer_mcp.validation import GetRuleInfoInput


async def get_rule_info(params: GetRuleInfoInput) -> str:
    """Get detailed information about a PSScriptAnalyzer rule.

    Retrieves comprehensive documentation for a specific analysis rule,
    including its purpose, severity, rationale, and code examples.

    Args:
        params (GetRuleInfoInput): Validated input parameters containing:
            - rule_name (str): Name of the rule to get information about

    Returns:
        str: JSON-formatted string containing rule details:

        Success response:
        {
            "name": "PSAvoidUsingPlainTextForPassword",
            "severity": "Error",
            "description": "Password parameters should use SecureString or PSCredential",
            "common_name": "Avoid Using Plain Text For Password",
            "source_name": "PSScriptAnalyzer",
            "rationale": "Plain text passwords can be exposed in logs and memory",
            "examples": {
                "bad": "param([string]$Password)",
                "good": "param([SecureString]$Password)"
            },
            "auto_fix": false
        }

        Error response:
        "Error: Rule 'InvalidRule' not found"

    Examples:
        - Get security rule info: params={"rule_name": "PSAvoidUsingPlainTextForPassword"}
        - Get alias rule info: params={"rule_name": "PSAvoidUsingCmdletAliases"}
        - Get help rule info: params={"rule_name": "PSProvideCommentHelp"}

    Error Handling:
        - Returns clear error if rule name is invalid
        - Returns clear error if PowerShell or PSScriptAnalyzer not available
    """
    try:
        runner = get_runner()

        # Query the specific rule
        raw_result = await runner.list_rules(name_pattern=params.rule_name)

        # Check if rule was found
        if not raw_result:
            return f"Error: Rule '{params.rule_name}' not found. Use pssa_list_rules to discover available rules."

        # Parse result
        if isinstance(raw_result, dict):
            rule_data = parse_rule(raw_result)
        elif isinstance(raw_result, list) and len(raw_result) > 0:
            # Take first match if multiple
            rule_data = parse_rule(raw_result[0])
        else:
            return f"Error: Rule '{params.rule_name}' not found."

        # Add additional context for known rules
        result = _enrich_rule_info(rule_data, params.rule_name)

        return json.dumps(result, indent=2)

    except Exception as e:
        error_msg = str(e)
        return f"Error: {error_msg}"


def _enrich_rule_info(rule_data: dict[str, Any], rule_name: str) -> dict[str, Any]:
    """Enrich rule info with additional context for well-known rules.

    Args:
        rule_data: Parsed rule data.
        rule_name: Original rule name.

    Returns:
        Enriched rule dict with rationale and examples.
    """
    # Known rule enrichments
    enrichments = {
        "PSAvoidUsingPlainTextForPassword": {
            "rationale": "Plain text passwords can be exposed in logs, command history, and memory dumps. Use SecureString or PSCredential for secure credential handling.",
            "examples": {
                "bad": "param([string]$Password)\n$Password | Do-Something",
                "good": "param([SecureString]$Password)\n$Password | Do-Something",
            },
            "auto_fix": False,
        },
        "PSAvoidUsingUserNameAndPassword": {
            "rationale": "Passing username and password separately is insecure. Use PSCredential which encapsulates both securely.",
            "examples": {
                "bad": "param([string]$User, [string]$Password)",
                "good": "param([PSCredential]$Credential)",
            },
            "auto_fix": False,
        },
        "PSAvoidUsingCmdletAliases": {
            "rationale": "Aliases reduce code readability and portability. Use full cmdlet names for clarity.",
            "examples": {
                "bad": "dir | ? { $_.Name -like '*.ps1' }",
                "good": "Get-ChildItem | Where-Object { $_.Name -like '*.ps1' }",
            },
            "auto_fix": True,
        },
        "PSAvoidUsingWriteHost": {
            "rationale": "Write-Host only outputs to console and cannot be captured or redirected. Use Write-Output or Write-Information instead.",
            "examples": {
                "bad": "Write-Host 'Processing complete'",
                "good": "Write-Output 'Processing complete'",
            },
            "auto_fix": False,
        },
        "PSUseShouldProcessForStateChangingFunctions": {
            "rationale": "Functions that change state should support -WhatIf and -Confirm for safety.",
            "examples": {
                "bad": "function Remove-Item { param($Path) ... }",
                "good": "function Remove-Item {\n    [CmdletBinding(SupportsShouldProcess)]\n    param($Path)\n    if ($PSCmdlet.ShouldProcess($Path)) { ... }\n}",
            },
            "auto_fix": False,
        },
        "PSProvideCommentHelp": {
            "rationale": "Comment-based help enables users to discover and understand your function via Get-Help.",
            "examples": {
                "bad": "function Get-Data { param($Id) ... }",
                "good": "<#\n.SYNOPSIS\n    Gets data by ID\n.DESCRIPTION\n    Retrieves data from the store\n.PARAMETER Id\n    The unique identifier\n#>\nfunction Get-Data { param($Id) ... }",
            },
            "auto_fix": False,
        },
        "PSUseApprovedVerbs": {
            "rationale": "Using approved verbs ensures consistency with PowerShell conventions and improves discoverability.",
            "examples": {
                "bad": "function Extract-Data { ... }",
                "good": "function Export-Data { ... }  # Use approved verb",
            },
            "auto_fix": True,
        },
        "PSAvoidUsingInvokeExpression": {
            "rationale": "Invoke-Expression can execute arbitrary code and is a security risk. Use safer alternatives.",
            "examples": {
                "bad": "$code = 'Get-Process'\nInvoke-Expression $code",
                "good": "# Use script blocks or call operators safely\n& { Get-Process }",
            },
            "auto_fix": False,
        },
        "PSAvoidUsingConvertToSecureStringWithPlainText": {
            "rationale": "Converting plain text to SecureString defeats the purpose of SecureString. Use proper secure input methods.",
            "examples": {
                "bad": "'password' | ConvertTo-SecureString -AsPlainText -Force",
                "good": "Read-Host -AsSecureString 'Enter password'",
            },
            "auto_fix": False,
        },
    }

    # Apply enrichment if available
    if rule_name in enrichments:
        rule_data.update(enrichments[rule_name])
    else:
        # Default values for unknown rules
        rule_data["rationale"] = rule_data.get("description", "No detailed rationale available.")
        rule_data["examples"] = None
        rule_data["auto_fix"] = False

    return rule_data


# Tool metadata for MCP registration
TOOL_DEFINITION = {
    "name": "pssa_get_rule_info",
    "description": """Get detailed documentation for a specific PSScriptAnalyzer rule.

Provides comprehensive information including severity, rationale, and code examples.
Use to understand why a rule exists and how to fix violations.

Returns:
- Rule name and severity
- Description of what it checks
- Rationale explaining why it matters
- Code examples (bad vs good)
- Whether it can be auto-fixed

Use cases:
- Understand violations found by pssa_analyze
- Learn PowerShell best practices
- Decide whether to exclude a rule
- Determine if a fix can be applied automatically
""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "rule_name": {
                "type": "string",
                "description": "Name of the rule (e.g., 'PSAvoidUsingPlainTextForPassword', 'PSAvoidUsingCmdletAliases')",
            },
        },
        "required": ["rule_name"],
    },
    "annotations": {
        "title": "Get PSScriptAnalyzer Rule Information",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
}

"""pssa_analyze tool - Analyze PowerShell scripts.

This tool runs PSScriptAnalyzer on files, directories, or inline code
and returns normalized violation reports.
"""

import json
from typing import Any

from psscriptanalyzer_mcp.runner import get_runner
from psscriptanalyzer_mcp.parser import parse_analyze_result
from psscriptanalyzer_mcp.validation import AnalyzeInput


async def analyze(params: AnalyzeInput) -> str:
    """Analyze PowerShell script(s) for issues using PSScriptAnalyzer.

    This tool runs static analysis on PowerShell code to detect potential
    issues including security vulnerabilities, performance problems, and
    style violations. It supports analyzing files, directories, or inline code.

    Args:
        params (AnalyzeInput): Validated input parameters containing:
            - path (Optional[str]): File or directory path to analyze
            - code (Optional[str]): Inline PowerShell code to analyze
            - recurse (bool): Recursively analyze directories (default: false)
            - severity (Optional[List[str]]): Severity levels to include
            - include_rules (Optional[List[str]]): Rules to include
            - exclude_rules (Optional[List[str]]): Rules to exclude

    Returns:
        str: JSON-formatted string containing analysis results:

        Success response:
        {
            "violations": [
                {
                    "rule_name": "PSAvoidUsingWriteHost",
                    "severity": "Warning",
                    "line": 42,
                    "column": 5,
                    "message": "Write-Host should be avoided",
                    "script_name": "script.ps1",
                    "suggestion": "Use Write-Output instead"
                }
            ],
            "summary": {
                "total": 5,
                "errors": 1,
                "warnings": 3,
                "information": 1
            }
        }

        Error response:
        "Error: <error message with suggested fix>"

    Examples:
        - Analyze file: params={"path": "C:/Scripts/script.ps1"}
        - Analyze with severity filter: params={"path": "./module/", "severity": ["Error"]}
        - Analyze inline code: params={"code": "function Get-Data { dir }"}
        - Analyze directory recursively: params={"path": "./scripts/", "recurse": true}

    Error Handling:
        - Returns clear error if PowerShell not found
        - Returns clear error if PSScriptAnalyzer not installed
        - Returns empty violations list if no issues found
    """
    try:
        runner = get_runner()

        # Determine analysis target
        path = params.path
        script_definition = params.code

        # Default severity if not specified
        severity = params.severity if params.severity else ["Error", "Warning"]

        # Run analysis
        raw_result = await runner.analyze(
            path=path,
            script_definition=script_definition,
            severity=severity,
            include_rules=params.include_rules,
            exclude_rules=params.exclude_rules,
            recurse=params.recurse,
        )

        # Parse and normalize result
        result = parse_analyze_result(raw_result)

        return json.dumps(result, indent=2)

    except Exception as e:
        error_msg = str(e)
        return f"Error: {error_msg}"


# Tool metadata for MCP registration
TOOL_DEFINITION = {
    "name": "pssa_analyze",
    "description": """Analyze PowerShell script(s) for issues using PSScriptAnalyzer.

Runs static analysis to detect security vulnerabilities, performance problems,
and style violations. Can analyze files, directories, or inline code.

Default behavior: Returns only Error and Warning severity issues.
Use severity=['Error', 'Warning', 'Information'] for complete analysis.

Use cases:
- Pre-commit code review: Analyze before committing changes
- CI/CD integration: Block on high-severity issues
- Learning: Understand PowerShell best practices
- Refactoring: Identify code improvements
""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "File or directory path to analyze (e.g., 'C:/Scripts/script.ps1', './module/')",
            },
            "code": {
                "type": "string",
                "description": "Inline PowerShell code to analyze (alternative to path)",
            },
            "recurse": {
                "type": "boolean",
                "description": "Recursively analyze files in directory (only with path)",
                "default": False,
            },
            "severity": {
                "type": "array",
                "items": {"type": "string", "enum": ["Error", "Warning", "Information"]},
                "description": "Filter by severity levels. Default: ['Error', 'Warning']",
            },
            "include_rules": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Include only specific rules (supports wildcards, e.g., ['PSAvoid*'])",
            },
            "exclude_rules": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Exclude specific rules (supports wildcards)",
            },
        },
        "oneOf": [{"required": ["path"]}, {"required": ["code"]}],
    },
    "annotations": {
        "title": "Analyze PowerShell Scripts",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
}

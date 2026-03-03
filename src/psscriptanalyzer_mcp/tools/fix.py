"""pssa_analyze_and_fix tool - Analyze and auto-fix PowerShell scripts.

This tool runs PSScriptAnalyzer with auto-fix capability, applying
automatic corrections for supported rules.
"""

import json
import shutil
from pathlib import Path
from typing import Any

from psscriptanalyzer_mcp.runner import get_runner
from psscriptanalyzer_mcp.parser import parse_fix_result
from psscriptanalyzer_mcp.validation import AnalyzeAndFixInput


async def analyze_and_fix(params: AnalyzeAndFixInput) -> str:
    """Analyze and automatically fix PowerShell script issues.

    Runs PSScriptAnalyzer with the -Fix flag to apply automatic corrections
    for supported rules. By default, operates in dry-run mode (preview only)
    and creates backups before modifying files.

    Safety features:
    - dry_run=true by default: Preview changes without applying
    - backup=true by default: Create .bak file before modification
    - Only modifies .ps1, .psm1, .psd1 files

    Args:
        params (AnalyzeAndFixInput): Validated input parameters containing:
            - path (str): File path to analyze and fix
            - dry_run (bool): Preview only without applying (default: true)
            - backup (bool): Create backup before modifying (default: true)
            - rules (Optional[List[str]]): Specific rules to apply fixes for

    Returns:
        str: JSON-formatted string containing fix results:

        Success response (dry_run=true):
        {
            "fixed": [
                {
                    "rule": "PSAvoidUsingCmdletAliases",
                    "line": 10,
                    "message": "'dir' is an alias",
                    "suggestion": "Get-ChildItem"
                }
            ],
            "remaining": [
                {
                    "rule": "PSAvoidUsingWriteHost",
                    "line": 42,
                    "message": "Cannot auto-fix"
                }
            ],
            "backup_path": null,
            "applied": false,
            "dry_run": true
        }

        Success response (dry_run=false, backup=true):
        {
            "fixed": [...],
            "remaining": [...],
            "backup_path": "script.ps1.bak",
            "applied": true,
            "dry_run": false
        }

        Error response:
        "Error: <error message with suggested fix>"

    Examples:
        - Preview fixes: params={"path": "script.ps1"}
        - Apply fixes with backup: params={"path": "script.ps1", "dry_run": false}
        - Fix specific rules: params={"path": "script.ps1", "rules": ["PSAvoidUsingCmdletAliases"]}

    Error Handling:
        - Returns clear error if file doesn't exist
        - Returns clear error if file is not a PowerShell script
        - Returns clear error if PowerShell or PSScriptAnalyzer not available
    """
    try:
        runner = get_runner()

        # Validate file exists
        file_path = Path(params.path)
        if not file_path.exists():
            return f"Error: File not found: {params.path}"

        if not file_path.is_file():
            return f"Error: Path is not a file: {params.path}"

        # Check if dry_run mode
        if params.dry_run:
            # In dry_run mode, just analyze without fixing
            raw_result = await runner.analyze(
                path=params.path,
                include_rules=params.rules,
            )
            result = parse_fix_result(raw_result)
            result["dry_run"] = True
            result["applied"] = False
            result["backup_path"] = None

            return json.dumps(result, indent=2)

        # Create backup if requested
        backup_path = None
        if params.backup:
            backup_path = str(file_path) + ".bak"
            shutil.copy2(file_path, backup_path)

        # Run fix
        raw_result = await runner.analyze_and_fix(
            path=params.path,
            include_rules=params.rules,
        )

        result = parse_fix_result(raw_result, backup_path)
        result["dry_run"] = False

        return json.dumps(result, indent=2)

    except Exception as e:
        error_msg = str(e)
        return f"Error: {error_msg}"


# Tool metadata for MCP registration
TOOL_DEFINITION = {
    "name": "pssa_analyze_and_fix",
    "description": """Analyze and automatically fix PowerShell script issues.

Applies automatic corrections for supported PSScriptAnalyzer rules.
Operates in safe mode by default (dry_run=true, backup=true).

Auto-fixable rules include:
- PSAvoidUsingCmdletAliases: Replace aliases with full cmdlet names
- PSUseCorrectCasing: Fix cmdlet casing
- PSUseApprovedVerbs: Correct verb naming
- PSAvoidUsingPositionalParameters: Convert to named parameters

Safety features:
- dry_run=true by default: Preview changes first
- backup=true by default: Create .bak file before modification
- Returns clear summary of fixed vs remaining issues

Use cases:
- Quick code cleanup: Fix common style issues automatically
- Pre-commit preparation: Clean up code before committing
- Bulk refactoring: Apply consistent formatting
- Learning: See how issues should be fixed
""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "path": {
                "type": "string",
                "description": "File path to analyze and fix (must be .ps1, .psm1, or .psd1)",
            },
            "dry_run": {
                "type": "boolean",
                "description": "Preview changes without applying (default: true)",
                "default": True,
            },
            "backup": {
                "type": "boolean",
                "description": "Create .bak backup before modifying (default: true)",
                "default": True,
            },
            "rules": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Specific rules to apply fixes for (supports wildcards)",
            },
        },
        "required": ["path"],
    },
    "annotations": {
        "title": "Analyze and Fix PowerShell Scripts",
        "readOnlyHint": False,
        "destructiveHint": True,
        "idempotentHint": False,
        "openWorldHint": False,
    },
}

"""PSScriptAnalyzer MCP Server.

FastMCP server wrapping PSScriptAnalyzer for PowerShell static analysis.
Enables AI agents to analyze, lint, and auto-fix PowerShell code.

Usage:
    # Run directly
    python -m psscriptanalyzer_mcp.server

    # Or with uvx
    uvx psscriptanalyzer-mcp

    # Or with FastMCP CLI
    fastmcp run psscriptanalyzer_mcp.server:mcp
"""

from fastmcp import FastMCP

from psscriptanalyzer_mcp.validation import (
    AnalyzeInput,
    ListRulesInput,
    AnalyzeAndFixInput,
    GetRuleInfoInput,
)
from psscriptanalyzer_mcp.tools.analyze import analyze, TOOL_DEFINITION as ANALYZE_DEF
from psscriptanalyzer_mcp.tools.list_rules import list_rules, TOOL_DEFINITION as LIST_RULES_DEF
from psscriptanalyzer_mcp.tools.fix import analyze_and_fix, TOOL_DEFINITION as FIX_DEF
from psscriptanalyzer_mcp.tools.rule_info import get_rule_info, TOOL_DEFINITION as RULE_INFO_DEF


# Initialize FastMCP server
mcp = FastMCP("psscriptanalyzer_mcp")


# Register tools
@mcp.tool(
    name=ANALYZE_DEF["name"],
    annotations=ANALYZE_DEF["annotations"],
)
async def pssa_analyze(
    path: str | None = None,
    code: str | None = None,
    recurse: bool = False,
    severity: list[str] | None = None,
    include_rules: list[str] | None = None,
    exclude_rules: list[str] | None = None,
) -> str:
    """Analyze PowerShell script(s) for issues using PSScriptAnalyzer.

    Runs static analysis to detect security vulnerabilities, performance problems,
    and style violations. Can analyze files, directories, or inline code.

    Args:
        path: File or directory path to analyze
        code: Inline PowerShell code to analyze (alternative to path)
        recurse: Recursively analyze directories (default: False)
        severity: Filter by severity levels ['Error', 'Warning', 'Information']
        include_rules: Include specific rules (supports wildcards)
        exclude_rules: Exclude specific rules (supports wildcards)

    Returns:
        JSON with violations list and summary counts
    """
    params = AnalyzeInput(
        path=path,
        code=code,
        recurse=recurse,
        severity=severity,
        include_rules=include_rules,
        exclude_rules=exclude_rules,
    )
    return await analyze(params)


@mcp.tool(
    name=LIST_RULES_DEF["name"],
    annotations=LIST_RULES_DEF["annotations"],
)
async def pssa_list_rules(
    severity: list[str] | None = None,
    name: str | None = None,
) -> str:
    """List available PSScriptAnalyzer analysis rules.

    Discovers all built-in rules for PowerShell static analysis, optionally
    filtered by severity or name pattern.

    Args:
        severity: Filter by severity levels ['Error', 'Warning', 'Information']
        name: Filter by rule name pattern (supports wildcards)

    Returns:
        JSON with rules list and total count
    """
    params = ListRulesInput(severity=severity, name=name)
    return await list_rules(params)


@mcp.tool(
    name=FIX_DEF["name"],
    annotations=FIX_DEF["annotations"],
)
async def pssa_analyze_and_fix(
    path: str,
    dry_run: bool = True,
    backup: bool = True,
    rules: list[str] | None = None,
) -> str:
    """Analyze and automatically fix PowerShell script issues.

    Applies automatic corrections for supported PSScriptAnalyzer rules.
    Safe by default: dry_run=True (preview only), backup=True.

    Args:
        path: File path to analyze and fix
        dry_run: Preview changes without applying (default: True)
        backup: Create .bak backup before modifying (default: True)
        rules: Specific rules to apply fixes for (supports wildcards)

    Returns:
        JSON with fixed items, remaining issues, and backup path
    """
    params = AnalyzeAndFixInput(
        path=path,
        dry_run=dry_run,
        backup=backup,
        rules=rules,
    )
    return await analyze_and_fix(params)


@mcp.tool(
    name=RULE_INFO_DEF["name"],
    annotations=RULE_INFO_DEF["annotations"],
)
async def pssa_get_rule_info(
    rule_name: str,
) -> str:
    """Get detailed documentation for a specific PSScriptAnalyzer rule.

    Provides comprehensive information including severity, rationale,
    and code examples.

    Args:
        rule_name: Name of the rule (e.g., 'PSAvoidUsingPlainTextForPassword')

    Returns:
        JSON with rule details, rationale, and examples
    """
    params = GetRuleInfoInput(rule_name=rule_name)
    return await get_rule_info(params)


def main() -> None:
    """Entry point for running the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()

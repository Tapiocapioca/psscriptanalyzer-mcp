"""Parser for PSScriptAnalyzer output.

This module handles parsing and normalization of PSScriptAnalyzer JSON output,
converting PascalCase PowerShell fields to snake_case for Python consistency.
"""

import json
from typing import Any


def normalize_field_name(name: str) -> str:
    """Convert PascalCase to snake_case.

    Args:
        name: PascalCase field name.

    Returns:
        snake_case field name.
    """
    result = []
    for i, char in enumerate(name):
        if char.isupper() and i > 0:
            result.append("_")
        result.append(char.lower())
    return "".join(result)


def normalize_dict(data: dict[str, Any]) -> dict[str, Any]:
    """Recursively normalize all keys in a dictionary.

    Args:
        data: Dictionary with PascalCase keys.

    Returns:
        Dictionary with snake_case keys.
    """
    result = {}
    for key, value in data.items():
        new_key = normalize_field_name(key)
        if isinstance(value, dict):
            result[new_key] = normalize_dict(value)
        elif isinstance(value, list):
            result[new_key] = normalize_list(value)
        else:
            result[new_key] = value
    return result


def normalize_list(data: list[Any]) -> list[Any]:
    """Recursively normalize all items in a list.

    Args:
        data: List that may contain dicts with PascalCase keys.

    Returns:
        List with normalized dicts.
    """
    result = []
    for item in data:
        if isinstance(item, dict):
            result.append(normalize_dict(item))
        elif isinstance(item, list):
            result.append(normalize_list(item))
        else:
            result.append(item)
    return result


def parse_violation(violation: dict[str, Any]) -> dict[str, Any]:
    """Parse and normalize a single violation record.

    Args:
        violation: Raw violation from PSScriptAnalyzer.

    Returns:
        Normalized violation dict.
    """
    normalized = normalize_dict(violation)

    # Ensure consistent field names
    result = {
        "rule_name": normalized.get("rule_name", ""),
        "severity": normalized.get("severity", "Information"),
        "line": normalized.get("line", 0),
        "column": normalized.get("column", 0),
        "message": normalized.get("message", ""),
        "script_name": normalized.get("script_name", ""),
    }

    # Handle suggested corrections
    if "suggested_corrections" in normalized:
        corrections = normalized["suggested_corrections"]
        if corrections and isinstance(corrections, list) and len(corrections) > 0:
            first_correction = corrections[0] if isinstance(corrections[0], dict) else {}
            result["suggestion"] = first_correction.get("text", "")
        else:
            result["suggestion"] = ""
    else:
        result["suggestion"] = ""

    return result


def parse_violations(raw_output: Any) -> list[dict[str, Any]]:
    """Parse PSScriptAnalyzer violations from raw output.

    Args:
        raw_output: Raw output from Invoke-ScriptAnalyzer (dict, list, or empty).

    Returns:
        List of normalized violation dicts.
    """
    if not raw_output:
        return []

    # Handle single violation (returned as dict)
    if isinstance(raw_output, dict):
        # Check if it's a valid violation record
        if "RuleName" in raw_output or "rule_name" in raw_output:
            return [parse_violation(raw_output)]
        return []

    # Handle multiple violations (returned as list)
    if isinstance(raw_output, list):
        violations = []
        for item in raw_output:
            if isinstance(item, dict):
                violations.append(parse_violation(item))
        return violations

    return []


def build_summary(violations: list[dict[str, Any]]) -> dict[str, int]:
    """Build summary statistics from violations.

    Args:
        violations: List of normalized violations.

    Returns:
        Summary dict with counts by severity.
    """
    summary = {
        "total": len(violations),
        "errors": 0,
        "warnings": 0,
        "information": 0,
    }

    for v in violations:
        severity = v.get("severity", "Information").lower()
        if severity == "error":
            summary["errors"] += 1
        elif severity == "warning":
            summary["warnings"] += 1
        else:
            summary["information"] += 1

    return summary


def parse_analyze_result(raw_output: Any) -> dict[str, Any]:
    """Parse complete analysis result with violations and summary.

    Args:
        raw_output: Raw output from Invoke-ScriptAnalyzer.

    Returns:
        Complete analysis result with violations and summary.
    """
    violations = parse_violations(raw_output)
    summary = build_summary(violations)

    return {
        "violations": violations,
        "summary": summary,
    }


def parse_rule(rule: dict[str, Any]) -> dict[str, Any]:
    """Parse and normalize a single rule record.

    Args:
        rule: Raw rule from Get-ScriptAnalyzerRule.

    Returns:
        Normalized rule dict.
    """
    normalized = normalize_dict(rule)

    return {
        "name": normalized.get("rule_name", normalized.get("name", "")),
        "severity": normalized.get("severity", "Information"),
        "description": normalized.get("description", ""),
        "common_name": normalized.get("common_name", ""),
        "source_name": normalized.get("source_name", ""),
    }


def parse_rules(raw_output: Any) -> dict[str, Any]:
    """Parse rules from Get-ScriptAnalyzerRule output.

    Args:
        raw_output: Raw output from Get-ScriptAnalyzerRule.

    Returns:
        Dict with rules list and total count.
    """
    if not raw_output:
        return {"rules": [], "total": 0}

    # Handle single rule
    if isinstance(raw_output, dict):
        if "RuleName" in raw_output or "rule_name" in raw_output or "Name" in raw_output:
            return {"rules": [parse_rule(raw_output)], "total": 1}
        return {"rules": [], "total": 0}

    # Handle multiple rules
    if isinstance(raw_output, list):
        rules = []
        for item in raw_output:
            if isinstance(item, dict):
                rules.append(parse_rule(item))
        return {"rules": rules, "total": len(rules)}

    return {"rules": [], "total": 0}


def parse_fix_result(raw_output: Any, backup_path: str | None = None) -> dict[str, Any]:
    """Parse result from Invoke-ScriptAnalyzer -Fix.

    Args:
        raw_output: Raw output from fix operation.
        backup_path: Path to backup file if created.

    Returns:
        Dict with fixed and remaining issues.
    """
    violations = parse_violations(raw_output)

    # Separate fixed (have corrections) from remaining
    fixed = []
    remaining = []

    for v in violations:
        if v.get("suggestion"):
            fixed.append(
                {
                    "rule": v["rule_name"],
                    "line": v["line"],
                    "message": v["message"],
                    "suggestion": v["suggestion"],
                }
            )
        else:
            remaining.append(
                {
                    "rule": v["rule_name"],
                    "line": v["line"],
                    "message": v["message"],
                }
            )

    result = {
        "fixed": fixed,
        "remaining": remaining,
        "applied": len(fixed) > 0,
    }

    if backup_path:
        result["backup_path"] = backup_path

    return result

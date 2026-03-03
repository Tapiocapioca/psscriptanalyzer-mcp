"""Unit tests for parser module."""

import pytest
from psscriptanalyzer_mcp.parser import (
    normalize_field_name,
    normalize_dict,
    parse_violation,
    parse_violations,
    build_summary,
    parse_analyze_result,
    parse_rule,
    parse_rules,
)


class TestNormalizeFieldName:
    """Tests for field name normalization."""

    def test_simple_pascal_case(self):
        """Test simple PascalCase conversion."""
        assert normalize_field_name("RuleName") == "rule_name"
        assert normalize_field_name("Severity") == "severity"

    def test_multi_word_pascal_case(self):
        """Test multi-word PascalCase conversion."""
        assert normalize_field_name("SuggestedCorrections") == "suggested_corrections"
        assert normalize_field_name("ScriptName") == "script_name"

    def test_single_word(self):
        """Test single word (no change needed)."""
        assert normalize_field_name("Line") == "line"


class TestNormalizeDict:
    """Tests for dictionary normalization."""

    def test_simple_dict(self):
        """Test simple dict normalization."""
        data = {"RuleName": "Test", "Severity": "Warning"}
        result = normalize_dict(data)
        assert result == {"rule_name": "Test", "severity": "Warning"}

    def test_nested_dict(self):
        """Test nested dict normalization."""
        data = {"RuleName": "Test", "SuggestedCorrections": {"Text": "Fix"}}
        result = normalize_dict(data)
        assert result["suggested_corrections"]["text"] == "Fix"


class TestParseViolation:
    """Tests for violation parsing."""

    def test_complete_violation(self):
        """Test parsing complete violation."""
        data = {
            "RuleName": "PSAvoidUsingWriteHost",
            "Severity": "Warning",
            "Line": 42,
            "Column": 5,
            "Message": "Write-Host should be avoided",
            "ScriptName": "test.ps1",
            "SuggestedCorrections": [{"Text": "Write-Output"}],
        }
        result = parse_violation(data)

        assert result["rule_name"] == "PSAvoidUsingWriteHost"
        assert result["severity"] == "Warning"
        assert result["line"] == 42
        assert result["column"] == 5
        assert result["message"] == "Write-Host should be avoided"
        assert result["script_name"] == "test.ps1"
        assert result["suggestion"] == "Write-Output"

    def test_violation_without_suggestion(self):
        """Test parsing violation without suggested correction."""
        data = {
            "RuleName": "PSAvoidUsingWriteHost",
            "Severity": "Warning",
            "Line": 42,
            "Message": "Write-Host should be avoided",
        }
        result = parse_violation(data)
        assert result["suggestion"] == ""


class TestParseViolations:
    """Tests for parsing multiple violations."""

    def test_empty_input(self):
        """Test empty input."""
        assert parse_violations(None) == []
        assert parse_violations({}) == []

    def test_single_violation_dict(self):
        """Test single violation as dict."""
        data = {"RuleName": "Test", "Severity": "Error", "Line": 1}
        result = parse_violations(data)
        assert len(result) == 1
        assert result[0]["rule_name"] == "Test"

    def test_multiple_violations_list(self):
        """Test multiple violations as list."""
        data = [
            {"RuleName": "Test1", "Severity": "Error", "Line": 1},
            {"RuleName": "Test2", "Severity": "Warning", "Line": 2},
        ]
        result = parse_violations(data)
        assert len(result) == 2


class TestBuildSummary:
    """Tests for summary building."""

    def test_empty_violations(self):
        """Test empty violations list."""
        result = build_summary([])
        assert result == {"total": 0, "errors": 0, "warnings": 0, "information": 0}

    def test_mixed_severities(self):
        """Test mixed severity violations."""
        violations = [
            {"severity": "Error"},
            {"severity": "Warning"},
            {"severity": "Warning"},
            {"severity": "Information"},
        ]
        result = build_summary(violations)
        assert result["total"] == 4
        assert result["errors"] == 1
        assert result["warnings"] == 2
        assert result["information"] == 1


class TestParseAnalyzeResult:
    """Tests for complete analyze result parsing."""

    def test_complete_result(self):
        """Test parsing complete result."""
        data = [
            {"RuleName": "Test1", "Severity": "Error", "Line": 1},
            {"RuleName": "Test2", "Severity": "Warning", "Line": 2},
        ]
        result = parse_analyze_result(data)

        assert "violations" in result
        assert "summary" in result
        assert result["summary"]["total"] == 2
        assert result["summary"]["errors"] == 1
        assert result["summary"]["warnings"] == 1


class TestParseRule:
    """Tests for rule parsing."""

    def test_complete_rule(self):
        """Test parsing complete rule."""
        data = {
            "RuleName": "PSAvoidUsingWriteHost",
            "Severity": "Warning",
            "Description": "Avoid Write-Host",
            "CommonName": "Avoid Using Write Host",
            "SourceName": "PSScriptAnalyzer",
        }
        result = parse_rule(data)

        assert result["name"] == "PSAvoidUsingWriteHost"
        assert result["severity"] == "Warning"
        assert result["description"] == "Avoid Write-Host"


class TestParseRules:
    """Tests for parsing multiple rules."""

    def test_empty_input(self):
        """Test empty input."""
        result = parse_rules(None)
        assert result == {"rules": [], "total": 0}

    def test_multiple_rules(self):
        """Test multiple rules."""
        data = [
            {"RuleName": "Rule1", "Severity": "Error"},
            {"RuleName": "Rule2", "Severity": "Warning"},
        ]
        result = parse_rules(data)
        assert result["total"] == 2
        assert len(result["rules"]) == 2

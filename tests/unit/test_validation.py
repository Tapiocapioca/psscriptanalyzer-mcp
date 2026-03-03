"""Unit tests for validation module."""

import pytest
from pydantic import ValidationError

from psscriptanalyzer_mcp.validation import (
    AnalyzeInput,
    ListRulesInput,
    AnalyzeAndFixInput,
    GetRuleInfoInput,
)


class TestAnalyzeInput:
    """Tests for AnalyzeInput validation."""

    def test_valid_path_input(self):
        """Test valid path input."""
        params = AnalyzeInput(path="test.ps1")
        assert params.path == "test.ps1"
        assert params.code is None
        assert params.recurse is False

    def test_valid_code_input(self):
        """Test valid code input."""
        params = AnalyzeInput(code="Write-Host 'test'")
        assert params.code == "Write-Host 'test'"
        assert params.path is None

    def test_path_and_code_exclusive(self):
        """Test that path and code are mutually exclusive."""
        with pytest.raises(ValidationError) as exc_info:
            AnalyzeInput(path="test.ps1", code="Write-Host")
        assert "both" in str(exc_info.value).lower()

    def test_neither_path_nor_code(self):
        """Test that at least one of path or code is required."""
        with pytest.raises(ValidationError) as exc_info:
            AnalyzeInput()
        assert "either" in str(exc_info.value).lower()

    def test_severity_validation(self):
        """Test severity validation."""
        params = AnalyzeInput(path="test.ps1", severity=["Error", "Warning"])
        assert params.severity == ["Error", "Warning"]

    def test_invalid_severity(self):
        """Test invalid severity value."""
        with pytest.raises(ValidationError):
            AnalyzeInput(path="test.ps1", severity=["Invalid"])

    def test_severity_case_insensitive(self):
        """Test severity is case-insensitive."""
        params = AnalyzeInput(path="test.ps1", severity=["error", "WARNING"])
        assert params.severity == ["Error", "Warning"]

    def test_recurse_default(self):
        """Test recurse default value."""
        params = AnalyzeInput(path="test.ps1")
        assert params.recurse is False

    def test_path_traversal_rejected(self):
        """Test path traversal is rejected."""
        with pytest.raises(ValidationError):
            AnalyzeInput(path="../../../etc/passwd")


class TestListRulesInput:
    """Tests for ListRulesInput validation."""

    def test_empty_input(self):
        """Test empty input is valid."""
        params = ListRulesInput()
        assert params.severity is None
        assert params.name is None

    def test_valid_input(self):
        """Test valid input."""
        params = ListRulesInput(severity=["Error"], name="*Security*")
        assert params.severity == ["Error"]
        assert params.name == "*Security*"


class TestAnalyzeAndFixInput:
    """Tests for AnalyzeAndFixInput validation."""

    def test_valid_input(self):
        """Test valid input."""
        params = AnalyzeAndFixInput(path="test.ps1")
        assert params.path == "test.ps1"
        assert params.dry_run is True  # Default
        assert params.backup is True  # Default

    def test_invalid_extension(self):
        """Test invalid file extension."""
        with pytest.raises(ValidationError) as exc_info:
            AnalyzeAndFixInput(path="test.txt")
        assert "extension" in str(exc_info.value).lower()

    def test_valid_extensions(self):
        """Test all valid extensions."""
        for ext in [".ps1", ".psm1", ".psd1"]:
            params = AnalyzeAndFixInput(path=f"test{ext}")
            assert params.path == f"test{ext}"

    def test_dry_run_default(self):
        """Test dry_run defaults to True for safety."""
        params = AnalyzeAndFixInput(path="test.ps1")
        assert params.dry_run is True

    def test_backup_default(self):
        """Test backup defaults to True."""
        params = AnalyzeAndFixInput(path="test.ps1")
        assert params.backup is True


class TestGetRuleInfoInput:
    """Tests for GetRuleInfoInput validation."""

    def test_valid_input(self):
        """Test valid input."""
        params = GetRuleInfoInput(rule_name="PSAvoidUsingWriteHost")
        assert params.rule_name == "PSAvoidUsingWriteHost"

    def test_empty_rule_name(self):
        """Test empty rule name is rejected."""
        with pytest.raises(ValidationError):
            GetRuleInfoInput(rule_name="")

    def test_whitespace_stripped(self):
        """Test whitespace is stripped."""
        params = GetRuleInfoInput(rule_name="  TestRule  ")
        assert params.rule_name == "TestRule"

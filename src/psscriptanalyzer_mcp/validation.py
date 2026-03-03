"""Input validation for PSScriptAnalyzer MCP tools.

This module provides Pydantic models for validating tool inputs.
"""

from pathlib import Path
from typing import Optional, List
from enum import Enum

from pydantic import BaseModel, Field, field_validator, ConfigDict, model_validator


class Severity(str, Enum):
    """Severity levels for PSScriptAnalyzer."""

    ERROR = "Error"
    WARNING = "Warning"
    INFORMATION = "Information"


class AnalyzeInput(BaseModel):
    """Input validation for pssa_analyze tool."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra="forbid",
    )

    path: Optional[str] = Field(
        default=None,
        description="File or directory path to analyze (e.g., 'C:/Scripts/script.ps1', './module/')",
    )
    code: Optional[str] = Field(
        default=None,
        description="Inline PowerShell code to analyze (alternative to path)",
        min_length=1,
        max_length=100000,
    )
    recurse: bool = Field(
        default=False,
        description="Recursively analyze files in directory (only with path)",
    )
    severity: Optional[List[str]] = Field(
        default=None,
        description="Filter by severity levels: 'Error', 'Warning', 'Information'. Default: ['Error', 'Warning']",
    )
    include_rules: Optional[List[str]] = Field(
        default=None,
        description="Include only specific rules (supports wildcards, e.g., ['PSAvoid*', 'PSUse*'])",
        max_length=50,
    )
    exclude_rules: Optional[List[str]] = Field(
        default=None,
        description="Exclude specific rules (supports wildcards)",
        max_length=50,
    )

    @field_validator("severity", mode="before")
    @classmethod
    def validate_severity(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        """Validate and normalize severity values."""
        if v is None:
            return None

        valid = {"Error", "Warning", "Information"}
        normalized = []
        for s in v:
            # Case-insensitive matching
            s_normalized = s.capitalize()
            if s_normalized not in valid:
                raise ValueError(f"Invalid severity '{s}'. Must be one of: {', '.join(valid)}")
            normalized.append(s_normalized)
        return normalized

    @field_validator("path")
    @classmethod
    def validate_path(cls, v: Optional[str]) -> Optional[str]:
        """Validate path exists if provided."""
        if v is None:
            return None

        # Check for suspicious patterns
        if ".." in v or v.startswith("/etc") or v.startswith("/proc"):
            raise ValueError(f"Invalid path: {v}")

        return v

    @model_validator(mode="after")
    def validate_path_or_code(self) -> "AnalyzeInput":
        """Ensure either path or code is provided, but not both."""
        if self.path is None and self.code is None:
            raise ValueError("Either 'path' or 'code' must be provided")
        if self.path is not None and self.code is not None:
            raise ValueError("Provide either 'path' or 'code', not both")
        return self


class ListRulesInput(BaseModel):
    """Input validation for pssa_list_rules tool."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra="forbid",
    )

    severity: Optional[List[str]] = Field(
        default=None,
        description="Filter by severity levels: 'Error', 'Warning', 'Information'",
    )
    name: Optional[str] = Field(
        default=None,
        description="Filter by rule name pattern (supports wildcards, e.g., '*Security*', 'PSAvoid*')",
        min_length=1,
        max_length=100,
    )

    @field_validator("severity", mode="before")
    @classmethod
    def validate_severity(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        """Validate and normalize severity values."""
        if v is None:
            return None

        valid = {"Error", "Warning", "Information"}
        normalized = []
        for s in v:
            s_normalized = s.capitalize()
            if s_normalized not in valid:
                raise ValueError(f"Invalid severity '{s}'. Must be one of: {', '.join(valid)}")
            normalized.append(s_normalized)
        return normalized


class AnalyzeAndFixInput(BaseModel):
    """Input validation for pssa_analyze_and_fix tool."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra="forbid",
    )

    path: str = Field(
        ...,
        description="File path to analyze and fix (must be an existing .ps1 or .psm1 file)",
        min_length=1,
    )
    dry_run: bool = Field(
        default=True,
        description="Preview changes without applying them (default: true for safety)",
    )
    backup: bool = Field(
        default=True,
        description="Create .bak backup before modifying (default: true)",
    )
    rules: Optional[List[str]] = Field(
        default=None,
        description="Specific rules to apply fixes for (supports wildcards)",
        max_length=50,
    )

    @field_validator("path")
    @classmethod
    def validate_path(cls, v: str) -> str:
        """Validate path format."""
        if ".." in v:
            raise ValueError("Invalid path: contains '..'")

        # Check extension
        path = Path(v)
        if path.suffix.lower() not in {".ps1", ".psm1", ".psd1"}:
            raise ValueError(
                f"Invalid file extension '{path.suffix}'. Must be .ps1, .psm1, or .psd1"
            )

        return v


class GetRuleInfoInput(BaseModel):
    """Input validation for pssa_get_rule_info tool."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        extra="forbid",
    )

    rule_name: str = Field(
        ...,
        description="Name of the rule to get information about (e.g., 'PSAvoidUsingPlainTextForPassword')",
        min_length=1,
        max_length=200,
    )

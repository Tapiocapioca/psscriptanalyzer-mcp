"""Unit tests for runner module."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from psscriptanalyzer_mcp.runner import (
    PowerShellRunner,
    PowerShellNotFoundError,
)


class TestPowerShellRunner:
    """Tests for PowerShellRunner class."""

    def test_init(self):
        """Test runner initialization."""
        runner = PowerShellRunner()
        assert runner._pwsh_path is None
        assert runner._checked is False

    @patch("shutil.which")
    def test_find_powershell_pwsh(self, mock_which):
        """Test finding pwsh (PowerShell 7)."""
        mock_which.side_effect = lambda x: "/usr/bin/pwsh" if x == "pwsh" else None

        runner = PowerShellRunner()
        path = runner._find_powershell()

        assert path == "/usr/bin/pwsh"

    @patch("shutil.which")
    def test_find_powershell_powershell(self, mock_which):
        """Test falling back to powershell."""
        mock_which.side_effect = lambda x: "/usr/bin/powershell" if x == "powershell" else None

        runner = PowerShellRunner()
        path = runner._find_powershell()

        assert path == "/usr/bin/powershell"

    @patch("shutil.which")
    def test_find_powershell_not_found(self, mock_which):
        """Test PowerShell not found."""
        mock_which.return_value = None

        runner = PowerShellRunner()
        with pytest.raises(PowerShellNotFoundError):
            runner._find_powershell()

    def test_build_analyze_command_with_path(self):
        """Test building analyze command with path."""
        runner = PowerShellRunner()
        runner._pwsh_path = "pwsh"
        runner._checked = True

        cmd = runner._build_analyze_command(path="/test/script.ps1")

        assert "Invoke-ScriptAnalyzer" in cmd
        assert "-Path" in cmd
        assert "/test/script.ps1" in cmd
        assert "ConvertTo-Json" in cmd

    def test_build_analyze_command_with_code(self):
        """Test building analyze command with inline code."""
        runner = PowerShellRunner()
        runner._pwsh_path = "pwsh"
        runner._checked = True

        cmd = runner._build_analyze_command(script_definition="Write-Host 'test'")

        assert "Invoke-ScriptAnalyzer" in cmd
        assert "-ScriptDefinition" in cmd
        assert "ConvertTo-Json" in cmd

    def test_build_analyze_command_with_severity(self):
        """Test building analyze command with severity filter."""
        runner = PowerShellRunner()
        runner._pwsh_path = "pwsh"
        runner._checked = True

        cmd = runner._build_analyze_command(path="test.ps1", severity=["Error", "Warning"])

        assert "-Severity Error,Warning" in cmd

    def test_build_analyze_command_with_recurse(self):
        """Test building analyze command with recurse."""
        runner = PowerShellRunner()
        runner._pwsh_path = "pwsh"
        runner._checked = True

        cmd = runner._build_analyze_command(path="/test/", recurse=True)

        assert "-Recurse" in cmd

    def test_build_analyze_command_neither_path_nor_code(self):
        """Test error when neither path nor code provided."""
        runner = PowerShellRunner()

        with pytest.raises(ValueError):
            runner._build_analyze_command()

    def test_build_list_rules_command(self):
        """Test building list rules command."""
        runner = PowerShellRunner()

        cmd = runner._build_list_rules_command()

        assert "Get-ScriptAnalyzerRule" in cmd
        assert "ConvertTo-Json" in cmd

    def test_build_list_rules_command_with_filters(self):
        """Test building list rules command with filters."""
        runner = PowerShellRunner()

        cmd = runner._build_list_rules_command(severity=["Error"], name_pattern="*Security*")

        assert "-Severity Error" in cmd
        assert "*Security*" in cmd


class TestPowerShellRunnerAsync:
    """Async tests for PowerShellRunner."""

    @pytest.mark.asyncio
    @pytest.mark.skip(reason="Requires actual PowerShell - tested in integration")
    async def test_check_psscriptanalyzer_installed_true(self):
        """Test checking PSScriptAnalyzer installed."""
        pass

    @pytest.mark.asyncio
    async def test_check_psscriptanalyzer_installed_false(self):
        """Test checking PSScriptAnalyzer not installed."""
        runner = PowerShellRunner()
        runner._pwsh_path = "pwsh"
        runner._checked = True

        with patch.object(runner, "run_command", new_callable=AsyncMock) as mock_run:
            mock_run.return_value = {}
            result = await runner.check_psscriptanalyzer_installed()
            assert result is False

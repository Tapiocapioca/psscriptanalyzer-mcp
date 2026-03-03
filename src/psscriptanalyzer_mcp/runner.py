"""PowerShell execution runner for PSScriptAnalyzer.

This module handles the execution of PowerShell commands to run PSScriptAnalyzer
and capture its JSON output.
"""

import asyncio
import shutil
import json
from pathlib import Path
from typing import Any, Optional


class PowerShellNotFoundError(Exception):
    """Raised when PowerShell is not installed or not found in PATH."""

    pass


class PSScriptAnalyzerNotInstalledError(Exception):
    """Raised when PSScriptAnalyzer module is not installed."""

    pass


class PSScriptAnalyzerExecutionError(Exception):
    """Raised when PSScriptAnalyzer execution fails."""

    pass


class PowerShellRunner:
    """Executes PowerShell commands and returns structured results."""

    def __init__(self) -> None:
        """Initialize the runner and detect PowerShell executable."""
        self._pwsh_path: Optional[str] = None
        self._checked = False

    def _find_powershell(self) -> str:
        """Find PowerShell executable (pwsh or powershell).

        Returns:
            Path to PowerShell executable.

        Raises:
            PowerShellNotFoundError: If PowerShell is not found.
        """
        # Try pwsh (PowerShell 7+) first
        pwsh = shutil.which("pwsh")
        if pwsh:
            return pwsh

        # Fall back to powershell (Windows PowerShell 5.1)
        powershell = shutil.which("powershell")
        if powershell:
            return powershell

        raise PowerShellNotFoundError(
            "PowerShell not found. "
            "Install PowerShell 7+ from https://docs.microsoft.com/powershell/scripting/install "
            "or ensure Windows PowerShell 5.1 is available on Windows."
        )

    @property
    def powershell_path(self) -> str:
        """Get the path to PowerShell executable, detecting it if necessary."""
        if not self._checked:
            self._pwsh_path = self._find_powershell()
            self._checked = True
        if self._pwsh_path is None:
            raise PowerShellNotFoundError("PowerShell not found")
        return self._pwsh_path

    async def check_psscriptanalyzer_installed(self) -> bool:
        """Check if PSScriptAnalyzer module is installed.

        Returns:
            True if installed, False otherwise.
        """
        cmd = [
            self.powershell_path,
            "-NoProfile",
            "-Command",
            "Get-Module -ListAvailable -Name PSScriptAnalyzer | Select-Object -First 1 | ConvertTo-Json",
        ]

        try:
            result = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )
            stdout, _ = await result.communicate()

            if stdout.strip():
                return True
            return False
        except Exception:
            return False

    async def ensure_psscriptanalyzer(self) -> None:
        """Ensure PSScriptAnalyzer is installed.

        Raises:
            PSScriptAnalyzerNotInstalledError: If not installed.
        """
        if not await self.check_psscriptanalyzer_installed():
            raise PSScriptAnalyzerNotInstalledError(
                "PSScriptAnalyzer not installed. "
                "Run: Install-Module PSScriptAnalyzer -Scope CurrentUser\n"
                "See: https://github.com/PowerShell/PSScriptAnalyzer"
            )

    def _build_analyze_command(
        self,
        path: Optional[str] = None,
        script_definition: Optional[str] = None,
        severity: Optional[list[str]] = None,
        include_rules: Optional[list[str]] = None,
        exclude_rules: Optional[list[str]] = None,
        recurse: bool = False,
    ) -> str:
        """Build PowerShell command for Invoke-ScriptAnalyzer.

        Args:
            path: File or directory path to analyze.
            script_definition: Inline code to analyze.
            severity: Severity levels to include (Error, Warning, Information).
            include_rules: Rules to include (wildcards supported).
            exclude_rules: Rules to exclude.
            recurse: Whether to recurse directories.

        Returns:
            PowerShell command string.
        """
        parts = ["Invoke-ScriptAnalyzer", "-ErrorAction", "SilentlyContinue"]

        if script_definition:
            # Escape single quotes in script
            escaped = script_definition.replace("'", "''")
            parts.append(f"-ScriptDefinition '{escaped}'")
        elif path:
            parts.append(f"-Path '{path}'")
            if recurse:
                parts.append("-Recurse")
        else:
            raise ValueError("Either path or script_definition must be provided")

        if severity:
            parts.append(f"-Severity {','.join(severity)}")

        if include_rules:
            # Quote each rule name
            quoted = [f"'{r}'" for r in include_rules]
            parts.append(f"-IncludeRule {','.join(quoted)}")

        if exclude_rules:
            quoted = [f"'{r}'" for r in exclude_rules]
            parts.append(f"-ExcludeRule {','.join(quoted)}")

        parts.append("| ConvertTo-Json -Depth 5 -Compress")

        return " ".join(parts)

    def _build_list_rules_command(
        self,
        severity: Optional[list[str]] = None,
        name_pattern: Optional[str] = None,
    ) -> str:
        """Build PowerShell command for Get-ScriptAnalyzerRule.

        Args:
            severity: Severity levels to filter.
            name_pattern: Name pattern to filter (wildcards supported).

        Returns:
            PowerShell command string.
        """
        parts = ["Get-ScriptAnalyzerRule"]

        if severity:
            parts.append(f"-Severity {','.join(severity)}")

        if name_pattern:
            parts.append(f"-Name '{name_pattern}'")

        parts.append("| ConvertTo-Json -Depth 5 -Compress")

        return " ".join(parts)

    async def run_command(self, command: str) -> dict[str, Any]:
        """Execute a PowerShell command and return JSON result.

        Args:
            command: PowerShell command to execute.

        Returns:
            Parsed JSON result.

        Raises:
            PSScriptAnalyzerExecutionError: If execution fails.
        """
        full_cmd = [self.powershell_path, "-NoProfile", "-Command", command]

        try:
            process = await asyncio.create_subprocess_exec(
                *full_cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode != 0 and stderr:
                error_msg = stderr.decode("utf-8", errors="replace").strip()
                if error_msg:
                    raise PSScriptAnalyzerExecutionError(f"PSScriptAnalyzer failed: {error_msg}")

            output = stdout.decode("utf-8", errors="replace").strip()

            if not output:
                return {}

            result = json.loads(output)
            return result if isinstance(result, (dict, list)) else {}

        except json.JSONDecodeError as e:
            raise PSScriptAnalyzerExecutionError(f"Failed to parse PSScriptAnalyzer output: {e}")
        except FileNotFoundError:
            raise PowerShellNotFoundError(
                "PowerShell executable not found. "
                "Install PowerShell 7+ or ensure Windows PowerShell is available."
            )

    async def analyze(
        self,
        path: Optional[str] = None,
        script_definition: Optional[str] = None,
        severity: Optional[list[str]] = None,
        include_rules: Optional[list[str]] = None,
        exclude_rules: Optional[list[str]] = None,
        recurse: bool = False,
    ) -> dict[str, Any]:
        """Run PSScriptAnalyzer analysis.

        Args:
            path: File or directory path to analyze.
            script_definition: Inline code to analyze.
            severity: Severity levels to include.
            include_rules: Rules to include.
            exclude_rules: Rules to exclude.
            recurse: Whether to recurse directories.

        Returns:
            Analysis results as dict.
        """
        await self.ensure_psscriptanalyzer()

        command = self._build_analyze_command(
            path=path,
            script_definition=script_definition,
            severity=severity,
            include_rules=include_rules,
            exclude_rules=exclude_rules,
            recurse=recurse,
        )

        return await self.run_command(command)

    async def list_rules(
        self,
        severity: Optional[list[str]] = None,
        name_pattern: Optional[str] = None,
    ) -> dict[str, Any]:
        """List available PSScriptAnalyzer rules.

        Args:
            severity: Severity levels to filter.
            name_pattern: Name pattern to filter.

        Returns:
            List of rules as dict.
        """
        await self.ensure_psscriptanalyzer()

        command = self._build_list_rules_command(
            severity=severity,
            name_pattern=name_pattern,
        )

        return await self.run_command(command)

    async def analyze_and_fix(
        self,
        path: str,
        include_rules: Optional[list[str]] = None,
        exclude_rules: Optional[list[str]] = None,
    ) -> dict[str, Any]:
        """Run PSScriptAnalyzer with auto-fix.

        Args:
            path: File path to analyze and fix.
            include_rules: Rules to include for fixing.
            exclude_rules: Rules to exclude.

        Returns:
            Fix results as dict.
        """
        await self.ensure_psscriptanalyzer()

        # Validate path exists
        if not Path(path).exists():
            raise ValueError(f"Path does not exist: {path}")

        parts = [
            "Invoke-ScriptAnalyzer",
            f"-Path '{path}'",
            "-Fix",
            "-ErrorAction",
            "SilentlyContinue",
        ]

        if include_rules:
            quoted = [f"'{r}'" for r in include_rules]
            parts.append(f"-IncludeRule {','.join(quoted)}")

        if exclude_rules:
            quoted = [f"'{r}'" for r in exclude_rules]
            parts.append(f"-ExcludeRule {','.join(quoted)}")

        parts.append("| ConvertTo-Json -Depth 5 -Compress")

        command = " ".join(parts)
        return await self.run_command(command)


# Global runner instance
_runner: Optional[PowerShellRunner] = None


def get_runner() -> PowerShellRunner:
    """Get or create the global PowerShellRunner instance."""
    global _runner
    if _runner is None:
        _runner = PowerShellRunner()
    return _runner

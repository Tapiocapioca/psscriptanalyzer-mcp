# PSScriptAnalyzer MCP Server - Design Document

**Date:** 2026-03-03
**Status:** Approved
**Stack:** Python 3.10+ / FastMCP / PowerShell 5.1+ / PSScriptAnalyzer

---

## Executive Summary

MCP server wrapping PSScriptAnalyzer (Microsoft's PowerShell static analysis tool). Enables AI agents to analyze, lint, and auto-fix PowerShell code through the Model Context Protocol.

**Key Decisions:**
- Cross-platform (Windows + Linux/macOS via PowerShell 7)
- JSON output normalized (snake_case)
- Fail-fast with clear error messages
- PyPI + uvx-ready distribution

---

## 1. Architecture

### 1.1 High-Level Flow

```
MCP Client (AI Agent)
        │
        ▼ MCP Protocol (stdio/HTTP)
┌───────────────────┐
│  FastMCP Server   │
│  (Python)         │
└─────────┬─────────┘
          │ subprocess
┌─────────▼─────────┐
│  PowerShell       │
│  PSScriptAnalyzer │
└───────────────────┘
```

### 1.2 Design Principle

**Thin wrapper**: All analysis logic lives in PSScriptAnalyzer. This server only:
1. Validates input
2. Constructs PowerShell commands
3. Executes via subprocess
4. Parses JSON output
5. Returns structured MCP responses

---

## 2. Target Environment

### 2.1 Cross-Platform Support

| Platform | PowerShell | Notes |
|----------|------------|-------|
| Windows | 5.1 (native) or 7+ | Detect `powershell` or `pwsh` |
| Linux | 7+ | Requires `pwsh` |
| macOS | 7+ | Requires `pwsh` |

### 2.2 Error Handling

**Fail-fast with clear messages:**

When PowerShell or PSScriptAnalyzer not installed:
```
Error: PSScriptAnalyzer not installed.
Run: Install-Module PSScriptAnalyzer -Scope CurrentUser
See: https://github.com/PowerShell/PSScriptAnalyzer
```

When PowerShell not available:
```
Error: PowerShell not found.
Install PowerShell 7+: https://docs.microsoft.com/powershell/scripting/install
```

---

## 3. MCP Tools

### 3.1 `pssa_analyze`

Analyze file, directory, or inline code.

**Parameters:**
```json
{
  "path": "C:/script.ps1",           // File or directory path
  "code": "function Foo {}",         // Inline code (alternative to path)
  "recurse": true,                   // Directory recursion (default: false)
  "severity": ["Error", "Warning"],  // Filter by severity (default)
  "include_rules": ["PSAvoid*"],     // Include rules (optional)
  "exclude_rules": ["PSUseSingularNouns"]  // Exclude rules (optional)
}
```

**Output (normalized JSON):**
```json
{
  "violations": [
    {
      "rule_name": "PSAvoidUsingWriteHost",
      "severity": "Warning",
      "line": 42,
      "column": 5,
      "message": "Write-Host should be avoided",
      "suggestion": "Use Write-Output instead"
    }
  ],
  "summary": {
    "total": 3,
    "errors": 0,
    "warnings": 2,
    "information": 1
  }
}
```

### 3.2 `pssa_list_rules`

List available rules.

**Parameters:**
```json
{
  "severity": ["Error", "Warning"],
  "name": "*Security*"
}
```

**Output:**
```json
{
  "rules": [
    {
      "name": "PSAvoidUsingPlainTextForPassword",
      "severity": "Error",
      "category": "Security",
      "description": "Password parameters should use SecureString"
    }
  ],
  "total": 85
}
```

### 3.3 `pssa_analyze_and_fix`

Analyze and apply automatic fixes.

**Parameters:**
```json
{
  "path": "C:/script.ps1",
  "dry_run": true,      // Preview only (default: true)
  "backup": true,       // Create backup (default: true)
  "rules": ["PSAvoidUsingCmdletAliases"]
}
```

**Output:**
```json
{
  "fixed": [
    {
      "rule": "PSAvoidUsingCmdletAliases",
      "line": 10,
      "before": "dir",
      "after": "Get-ChildItem"
    }
  ],
  "remaining": [
    {
      "rule": "PSAvoidUsingWriteHost",
      "line": 42,
      "message": "Cannot auto-fix"
    }
  ],
  "backup_path": "script.ps1.bak",
  "applied": false
}
```

### 3.4 `pssa_get_rule_info`

Get detailed rule documentation.

**Parameters:**
```json
{
  "rule_name": "PSAvoidUsingPlainTextForPassword"
}
```

**Output:**
```json
{
  "name": "PSAvoidUsingPlainTextForPassword",
  "severity": "Error",
  "category": "Security",
  "description": "Checks if password parameters use SecureString",
  "rationale": "Plain text passwords can be exposed in logs",
  "examples": {
    "bad": "param([string]$Password)",
    "good": "param([SecureString]$Password)"
  },
  "auto_fix": false
}
```

---

## 4. Output Format

### 4.1 JSON Normalization

All output uses snake_case field names for consistency with Python conventions and MCP best practices.

| PowerShell (PascalCase) | MCP Output (snake_case) |
|-------------------------|-------------------------|
| `RuleName` | `rule_name` |
| `SuggestedCorrections` | `suggested_corrections` |
| `ScriptName` | `script_name` |

### 4.2 Performance Defaults

**Default severity filter:** `["Error", "Warning"]`

Rationale: `Information` level (e.g., `PSProvideCommentHelp`) generates noise. Users can opt-in with explicit parameter.

---

## 5. Project Structure

```
psscriptanalyzer-mcp/
├── src/
│   └── psscriptanalyzer_mcp/
│       ├── __init__.py
│       ├── server.py           # FastMCP entry point
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── analyze.py      # pssa_analyze
│       │   ├── list_rules.py   # pssa_list_rules
│       │   ├── fix.py          # pssa_analyze_and_fix
│       │   └── rule_info.py    # pssa_get_rule_info
│       ├── runner.py           # PowerShell execution
│       ├── parser.py           # Output parsing
│       └── validation.py       # Input validation
├── tests/
│   ├── unit/
│   │   ├── test_parser.py
│   │   ├── test_validation.py
│   │   └── test_runner.py
│   ├── integration/
│   │   ├── test_analyze.py
│   │   └── test_fix.py
│   └── fixtures/
│       └── sample_scripts/
├── docs/
│   └── plans/
├── pyproject.toml
├── README.md
└── LICENSE
```

---

## 6. Dependencies

```toml
[project]
name = "psscriptanalyzer-mcp"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "fastmcp>=2.0.0",
    "pydantic>=2.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
]

[project.scripts]
psscriptanalyzer-mcp = "psscriptanalyzer_mcp.server:main"
```

---

## 7. Testing Strategy

### 7.1 Unit Tests (Mock)

- `test_parser.py`: Test JSON parsing with mock PowerShell output
- `test_validation.py`: Test input validation logic
- `test_runner.py`: Test command building logic

### 7.2 Integration Tests (Real)

- `test_analyze.py`: Real PSScriptAnalyzer execution
- `test_fix.py`: Real fix workflow

### 7.3 Test Fixtures

```
tests/fixtures/sample_scripts/
├── clean.ps1              # No violations
├── warnings.ps1           # Warning-level violations
├── errors.ps1             # Error-level violations
├── fixable.ps1            # Auto-fixable violations
└── security.ps1           # Security violations
```

---

## 8. Distribution

### 8.1 Installation Methods

```bash
# uvx (recommended)
uvx psscriptanalyzer-mcp

# pip
pip install psscriptanalyzer-mcp

# GitHub directly
uvx --from git+https://github.com/user/psscriptanalyzer-mcp psscriptanalyzer-mcp
```

### 8.2 Claude Desktop Integration

```bash
fastmcp install psscriptanalyzer-mcp
```

---

## 9. Implementation Phases

### Phase 1: MVP (Week 1)

- [ ] Setup project structure
- [ ] Implement `runner.py` (PowerShell execution)
- [ ] Implement `parser.py` (JSON parsing)
- [ ] Implement `pssa_analyze` (single file)
- [ ] Implement `pssa_list_rules`
- [ ] Basic unit tests
- [ ] README documentation

### Phase 2: Advanced Features (Week 2)

- [ ] Directory recursion support
- [ ] Inline code support (`-ScriptDefinition`)
- [ ] Implement `pssa_analyze_and_fix`
- [ ] Implement `pssa_get_rule_info`
- [ ] Integration tests

### Phase 3: Quality & Release (Week 3)

- [ ] Test coverage >80%
- [ ] Error handling improvements
- [ ] Documentation complete
- [ ] PyPI publish
- [ ] MCP Inspector validation

---

## 10. Anti-Patterns

**NEVER:**
- Parse PowerShell text output — always use `ConvertTo-Json`
- Trust file paths without validation
- Skip error handling on subprocess failures
- Hardcode PowerShell path — detect `pwsh`/`powershell`
- Modify files without backup in fix mode
- Apply fixes without dry-run preview

---

## 11. External References

- [PSScriptAnalyzer GitHub](https://github.com/PowerShell/PSScriptAnalyzer)
- [FastMCP Documentation](https://gofastmcp.com)
- [MCP Specification](https://modelcontextprotocol.io/)
- [PowerShell 7 Installation](https://docs.microsoft.com/powershell/scripting/install)

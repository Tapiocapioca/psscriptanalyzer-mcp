# PSScriptAnalyzer MCP Server

**Status:** Greenfield (planning complete, implementation pending)
**Stack:** Python 3.10+ / FastMCP / PowerShell 5.1+ / PSScriptAnalyzer
**Reference:** `PSScriptAnalyzer-MCP-Analysis.md` contains full feasibility study

## Overview

MCP server wrapping PSScriptAnalyzer (Microsoft's PowerShell static analysis tool). Enables AI agents to analyze, lint, and auto-fix PowerShell code.

## Project Structure (Planned)

```
psscriptanalyzer-mcp/
├── src/
│   ├── server.py           # FastMCP entry point
│   ├── tools/
│   │   ├── analyze.py      # pssa_analyze
│   │   ├── list_rules.py   # pssa_list_rules
│   │   ├── fix.py          # pssa_analyze_and_fix
│   │   └── rule_info.py    # pssa_get_rule_info
│   ├── pssa/
│   │   ├── runner.py       # PowerShell subprocess execution
│   │   └── parser.py       # Output parsing
│   └── utils/
│       └── validation.py
├── tests/
│   └── fixtures/sample_scripts/
├── pyproject.toml
└── README.md
```

## MCP Tools

| Tool | Purpose | Auto-fix |
|------|---------|----------|
| `pssa_analyze` | Analyze file/dir/code | No |
| `pssa_list_rules` | List available rules | - |
| `pssa_analyze_and_fix` | Analyze + apply fixes | Yes |
| `pssa_get_rule_info` | Rule documentation | - |

## Key Commands

```bash
# Setup
pip install fastmcp pydantic

# Install PSScriptAnalyzer (PowerShell)
Install-Module PSScriptAnalyzer -Scope CurrentUser

# Run server
fastmcp run src/server.py

# Test
pytest tests/
```

## Architecture

```
MCP Client → FastMCP Server (Python) → subprocess → PowerShell + PSScriptAnalyzer
```

All analysis logic lives in PSScriptAnalyzer. This server is a thin wrapper that:
1. Validates input
2. Constructs PowerShell commands
3. Executes via subprocess
4. Parses JSON output
5. Returns structured MCP responses

## Development Notes

### From Analysis Document

- **Fase 1 MVP**: `pssa_analyze` (single file), `pssa_list_rules`, basic tests
- **Fase 2**: Directory recursion, `pssa_analyze_and_fix`, `pssa_get_rule_info`
- **Fase 3**: Test coverage >80%, error handling, documentation

### Critical Path

1. Implement `runner.py` first - core PowerShell execution
2. Add `parser.py` - handle PSScriptAnalyzer JSON output
3. Build tools incrementally

### Edge Cases to Handle

- PowerShell not installed → clear error message
- PSScriptAnalyzer not installed → installation instructions
- Encoding issues (UTF-8 BOM, special chars)
- PS 5.1 vs 7 differences
- Large files (>10k lines) - consider streaming

## Anti-Patterns (This Project)

- **NEVER** parse PowerShell text output - always use `ConvertTo-Json`
- **NEVER** trust file paths without validation
- **NEVER** skip error handling on subprocess failures
- **NEVER** hardcode PowerShell path - detect `pwsh`/`powershell`

## Dependencies

```toml
[project]
dependencies = [
    "fastmcp>=0.1.0",
    "pydantic>=2.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
]
```

## External Resources

- [PSScriptAnalyzer GitHub](https://github.com/PowerShell/PSScriptAnalyzer)
- [FastMCP Docs](https://github.com/jlowin/fastmcp)
- [MCP Specification](https://modelcontextprotocol.io/)

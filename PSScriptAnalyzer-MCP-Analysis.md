# PSScriptAnalyzer MCP Server - Analisi di Fattibilità

**Data:** 3 Marzo 2026  
**Autore:** Analisi AI  
**Repository di riferimento:** https://github.com/PowerShell/PSScriptAnalyzer

---

## Executive Summary

Questa analisi valuta la fattibilità di creare un **MCP (Model Context Protocol) Server** per PSScriptAnalyzer, il tool di analisi statica ufficiale per PowerShell sviluppato da Microsoft.

### Verdetto Finale

| Aspetto | Valutazione |
|---------|-------------|
| **Fattibilità tecnica** | ✅ ALTA |
| **Valore per gli utenti** | ✅ ALTO |
| **Complessità implementativa** | 🟢 BASSA |
| **Esistenza di alternative** | ❌ NESSUNA |

**Raccomandazione: PROCEDERE con lo sviluppo**

---

## 1. Panoramica di PSScriptAnalyzer

### 1.1 Cos'è PSScriptAnalyzer

PSScriptAnalyzer è un modulo PowerShell che fornisce analisi statica del codice per script e moduli PowerShell. È sviluppato e mantenuto dal team PowerShell di Microsoft.

**Caratteristiche principali:**
- Oltre **80 regole built-in** per best practices
- Analisi di sicurezza, performance e stile
- Supporto per regole personalizzate
- Capacità di auto-correzione per alcune violazioni
- Output strutturato (perfetto per integrazione AI)

### 1.2 Cmdlet Principali

#### `Invoke-ScriptAnalyzer`

Il cmdlet principale per l'analisi:

```powershell
# Analizzare un file
Invoke-ScriptAnalyzer -Path "C:\Scripts\script.ps1"

# Analizzare una directory ricorsivamente
Invoke-ScriptAnalyzer -Path "C:\Modules\MyModule" -Recurse

# Filtrare per severità
Invoke-ScriptAnalyzer -Path "script.ps1" -Severity Error, Warning

# Includere/escludere regole specifiche
Invoke-ScriptAnalyzer -Path "script.ps1" -IncludeRule "PSAvoid*"
Invoke-ScriptAnalyzer -Path "script.ps1" -ExcludeRule "PSUseSingularNouns"

# Analizzare codice in memoria (senza file)
Invoke-ScriptAnalyzer -ScriptDefinition 'function Get-Data { dir }'

# Auto-correzione
Invoke-ScriptAnalyzer -Path "script.ps1" -Fix
```

#### `Get-ScriptAnalyzerRule`

Elenca le regole disponibili:

```powershell
# Tutte le regole
Get-ScriptAnalyzerRule

# Filtrare per severità
Get-ScriptAnalyzerRule -Severity Error

# Filtrare per nome
Get-ScriptAnalyzerRule -Name "*Security*", "*Credential*"
```

### 1.3 Output Strutturato

Il cmdlet restituisce oggetti `DiagnosticRecord` con struttura ben definita:

```powershell
RuleName            : PSAvoidUsingWriteHost
Severity            : Warning
ScriptName          : script.ps1
Line                : 42
Column              : 5
Message             : Write-Host should be avoided...
SuggestedCorrections: {@{Text=Write-Output; File=script.ps1}}
```

Questo output è **ideale** per consumo da parte di AI agent tramite MCP.

---

## 2. Analisi di Mercato: Stato Attuale

### 2.1 Ricerca Effettuata

Abbiamo condotto una ricerca approfondita su:
- GitHub (repository pubblici)
- grep.app (codice sorgente)
- Web search (documentazione e annunci)

### 2.2 Risultati della Ricerca

**❌ NESSUN MCP Server esistente per PSScriptAnalyzer**

### 2.3 MCP Server Correlati (ma non equivalenti)

| MCP Server | Scopo | Piattaforma | Differenza |
|------------|-------|-------------|------------|
| `mcp-powershell-exec` | Esecuzione script PowerShell | Python | ❌ Esegue script, non analizza |
| `NDepend.MCP.Server` | Analisi codice .NET | C# | ❌ Solo C#, non PowerShell |
| `Roslyn MCP` | Analisi codice C# | C# | ❌ Solo C# |
| `PowerShell Universal MCP` | Automazione PowerShell | .NET | ❌ Non static analysis |

**Gap identificato:** Esiste un vuoto significativo nel mercato per un MCP server dedicato all'analisi statica del codice PowerShell.

---

## 3. Tool MCP Proposti

### 3.1 Tool Principali

#### `pssa_analyze`

Analizza file, directory o codice PowerShell.

**Parametri:**
```json
{
  "path": "C:\\Scripts\\script.ps1",  // oppure...
  "code": "function Get-Data { dir }", // stringa di codice
  "severity": ["Error", "Warning"],    // opzionale
  "includeRules": ["PSAvoid*"],        // opzionale
  "excludeRules": ["PSUseSingularNouns"], // opzionale
  "recurse": true,                      // opzionale, per directory
  "format": "json"                      // json o markdown
}
```

**Output:**
```json
{
  "violations": [
    {
      "ruleName": "PSAvoidUsingWriteHost",
      "severity": "Warning",
      "line": 42,
      "column": 5,
      "message": "Write-Host should be avoided...",
      "suggestion": "Use Write-Output instead"
    }
  ],
  "summary": {
    "total": 5,
    "errors": 1,
    "warnings": 3,
    "information": 1
  }
}
```

#### `pssa_list_rules`

Elenca le regole disponibili.

**Parametri:**
```json
{
  "severity": ["Error", "Warning"],
  "name": "*Security*",
  "includeDescriptions": true
}
```

**Output:**
```json
{
  "rules": [
    {
      "name": "PSAvoidUsingPlainTextForPassword",
      "severity": "Error",
      "description": "Password parameters should use SecureString or PSCredential",
      "category": "Security"
    }
  ],
  "total": 85
}
```

#### `pssa_analyze_and_fix`

Analizza e applica correzioni automatiche.

**Parametri:**
```json
{
  "path": "C:\\Scripts\\script.ps1",
  "rules": ["PSAvoidUsingCmdletAliases", "PSUseCorrectCasing"],
  "createBackup": true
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
  "backupPath": "C:\\Scripts\\script.ps1.bak"
}
```

#### `pssa_get_rule_info`

Dettagli su una regola specifica.

**Parametri:**
```json
{
  "ruleName": "PSAvoidUsingPlainTextForPassword"
}
```

**Output:**
```json
{
  "name": "PSAvoidUsingPlainTextForPassword",
  "severity": "Error",
  "category": "Security",
  "description": "Checks if password parameters use SecureString or PSCredential",
  "rationale": "Plain text passwords can be exposed in logs and memory",
  "examples": {
    "bad": "param([string]$Password)",
    "good": "param([SecureString]$Password)"
  },
  "autoFix": false
}
```

---

## 4. Architettura Proposta

### 4.1 Stack Tecnologico

**Opzione A: Python (FastMCP) - RACCOMANDATA**

```
┌─────────────────────┐
│   MCP Client (AI)   │
└─────────┬───────────┘
          │ MCP Protocol
┌─────────▼───────────┐
│  FastMCP Server     │
│  (Python)           │
└─────────┬───────────┘
          │ subprocess
┌─────────▼───────────┐
│  PowerShell 5.1/7   │
│  PSScriptAnalyzer   │
└─────────────────────┘
```

**Vantaggi:**
- FastMCP è semplice e ben documentato
- Python eccellente per MCP
- subprocess per invocare PowerShell
- Multipiattaforma (Windows, Linux, macOS)

**Opzione B: TypeScript (MCP SDK)**

```
┌─────────────────────┐
│   MCP Client (AI)   │
└─────────┬───────────┘
          │ MCP Protocol
┌─────────▼───────────┐
│  MCP SDK Server     │
│  (TypeScript)       │
└─────────┬───────────┘
          │ child_process
┌─────────▼───────────┐
│  PowerShell 5.1/7   │
│  PSScriptAnalyzer   │
└─────────────────────┘
```

### 4.2 Struttura del Progetto

```
psscriptanalyzer-mcp/
├── src/
│   ├── __init__.py
│   ├── server.py           # Entry point MCP server
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── analyze.py      # pssa_analyze tool
│   │   ├── list_rules.py   # pssa_list_rules tool
│   │   ├── fix.py          # pssa_analyze_and_fix tool
│   │   └── rule_info.py    # pssa_get_rule_info tool
│   ├── pssa/
│   │   ├── __init__.py
│   │   ├── runner.py       # Esecuzione PSScriptAnalyzer
│   │   └── parser.py       # Parsing output PowerShell
│   └── utils/
│       ├── __init__.py
│       └── validation.py   # Validazione input
├── tests/
│   ├── test_analyze.py
│   ├── test_rules.py
│   └── fixtures/
│       └── sample_scripts/
├── pyproject.toml
├── README.md
└── LICENSE
```

### 4.3 Flusso di Esecuzione

```
1. MCP Client invoca tool (es. pssa_analyze)
                    │
                    ▼
2. FastMCP server riceve parametri
                    │
                    ▼
3. Validazione input (path esiste, parametri validi)
                    │
                    ▼
4. Costruzione comando PowerShell
   Invoke-ScriptAnalyzer -Path "..." -Severity ...
                    │
                    ▼
5. Esecuzione via subprocess
   output = subprocess.run(["pwsh", "-Command", ...])
                    │
                    ▼
6. Parsing output PowerShell → JSON
                    │
                    ▼
7. Formattazione risposta MCP
                    │
                    ▼
8. Restituzione al client
```

---

## 5. Casi d'Uso per AI Agent

### 5.1 Code Review Automatico

```
User: "Controlla questo script PowerShell prima del commit"

AI: [invoca pssa_analyze]
    
    "Ho trovato 3 problemi:
     - Line 10: Errore di sicurezza - la password è in chiaro
     - Line 25: Warning - alias 'dir' invece di Get-ChildItem
     - Line 40: Info - manca commento di help
    
    Vuoi che corregga automaticamente i problemi risolvibili?"
```

### 5.2 Refactoring Assistito

```
User: "Migliora questo script seguendo le best practices"

AI: [invoca pssa_analyze_and_fix]
    
    "Ho applicato 5 correzioni:
     - Sostituito alias con nomi completi
     - Aggiunto parametri di tipo corretto
     - Formattato secondo convenzioni
    
    Rimanenti 2 problemi richiedono revisione manuale."
```

### 5.3 Apprendimento Interattivo

```
User: "Perché la regola PSAvoidUsingPlainTextForPassword è importante?"

AI: [invoca pssa_get_rule_info]
    
    "Questa regola di sicurezza rileva password passate come
     testo in chiaro. Il problema è che:
     1. Vengono registrate nella cronologia PowerShell
     2. Sono visibili nei log di debug
     3. Permangono in memoria come stringhe
     
    La soluzione corretta è usare SecureString o PSCredential:
    
    # ❌ Insicuro
    param([string]$Password)
    
    # ✅ Sicuro
    param([SecureString]$Password)"
```

### 5.4 Validazione CI/CD

```yaml
# .github/workflows/powershell-lint.yml
name: PowerShell Analysis
on: [push, pull_request]

jobs:
  analyze:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Analyze PowerShell scripts
        # MCP client invoca pssa_analyze
        # Blocca se errori di severity Error
```

---

## 6. Piano di Implementazione

### 6.1 Fasi di Sviluppo

#### Fase 1: MVP (1-2 settimane)

- [ ] Setup progetto Python con FastMCP
- [ ] Implementare `pssa_analyze` (file singolo)
- [ ] Implementare `pssa_list_rules`
- [ ] Test di base
- [ ] Documentazione README

#### Fase 2: Funzionalità Avanzate (1 settimana)

- [ ] Supporto analisi directory con `-Recurse`
- [ ] Implementare `pssa_analyze_and_fix`
- [ ] Implementare `pssa_get_rule_info`
- [ ] Supporto per `-ScriptDefinition` (codice in memoria)

#### Fase 3: Qualità e Distribuzione (1 settimana)

- [ ] Test coverage > 80%
- [ ] Gestione errori robusta
- [ ] Documentazione completa
- [ ] Pubblicazione su npm/PyPI
- [ ] Integrazione con MCP Inspector

### 6.2 Dipendenze

```toml
# pyproject.toml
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

### 6.3 Requisiti di Sistema

- **Python 3.10+**
- **PowerShell 5.1** (Windows) o **PowerShell 7+** (multipiattaforma)
- **PSScriptAnalyzer** (installato via `Install-Module PSScriptAnalyzer`)

---

## 7. Valutazione Rischi

### 7.1 Rischi Tecnici

| Rischio | Probabilità | Impatto | Mitigazione |
|---------|-------------|---------|-------------|
| PowerShell non disponibile | Bassa | Alto | Documentare requisiti, fallback a Docker |
| Performance su file grandi | Media | Medio | Implementare caching, analisi incrementale |
| Differenze PS 5.1 vs 7 | Media | Basso | Test su entrambe le versioni |
| Encoding caratteri speciali | Media | Medio | Gestione esplicita UTF-8 |

### 7.2 Rischi di Adozione

| Rischio | Probabilità | Impatto | Mitigazione |
|---------|-------------|---------|-------------|
| Bassa consapevolezza del tool | Media | Alto | Documentazione chiara, esempi pratici |
| Competizione da strumenti simili | Bassa | Medio | Mantenere feature unique (auto-fix, AI-friendly) |
| Breaking changes PSScriptAnalyzer | Bassa | Medio | Versioning esplicito, test automatici |

---

## 8. Metriche di Successo

### 8.1 KPI Tecnici

- **Tempo di risposta**: < 2 secondi per script < 1000 righe
- **Copertura regole**: 100% delle regole built-in supportate
- **Affidabilità**: < 1% tasso di errore su input validi

### 8.2 KPI di Adozione

- **GitHub Stars**: Target 50+ in 3 mesi
- **Download settimanali**: Target 100+ in 3 mesi
- **Issues/Richieste**: Risposta entro 48 ore

---

## 9. Conclusioni

### 9.1 Punti Chiave

1. ✅ **Non esiste** alcun MCP server per PSScriptAnalyzer
2. ✅ **PSScriptAnalyzer** è maturo, stabile e mantenuto da Microsoft
3. ✅ **API semplice** con output strutturato, ideale per AI
4. ✅ **Domanda reale** - PowerShell è ampiamente usato in enterprise
5. ✅ **Implementazione semplice** - wrapper sottile attorno al modulo esistente

### 9.2 Prossimi Passi

1. **Approvazione** del progetto
2. **Setup repository** GitHub
3. **Sviluppo MVP** (Fase 1)
4. **Testing** con MCP Inspector
5. **Release** v0.1.0

### 9.3 Risorse Utili

- [PSScriptAnalyzer GitHub](https://github.com/PowerShell/PSScriptAnalyzer)
- [Documentazione Microsoft](https://learn.microsoft.com/en-us/powershell/module/psscriptanalyzer/)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [MCP Specification](https://modelcontextprotocol.io/)

---

## Appendice A: Regole PSScriptAnalyzer per Categoria

### Security (Sicurezza)

| Regola | Severità | Descrizione |
|--------|----------|-------------|
| `PSAvoidUsingPlainTextForPassword` | Error | Password in chiaro |
| `PSAvoidUsingUserNameAndPassword` | Warning | Credenziali separate |
| `PSUsePSCredentialType` | Warning | Uso di PSCredential |
| `PSAvoidUsingInvokeExpression` | Warning | Rischio injection |
| `PSAvoidUsingConvertToSecureStringWithPlainText` | Warning | SecureString non sicuro |

### Performance

| Regola | Severità | Descrizione |
|--------|----------|-------------|
| `PSAvoidUsingPositionalParameters` | Warning | Parametri posizionali |
| `PSAvoidDefaultValueForMandatoryParameter` | Warning | Parametri obbligatori con default |
| `PSAvoidUsingCmdletAliases` | Warning | Alias invece di nomi completi |

### Best Practices

| Regola | Severità | Descrizione |
|--------|----------|-------------|
| `PSUseApprovedVerbs` | Warning | Verbi non approvati |
| `PSUseSingularNouns` | Warning | Nomi plurali |
| `PSUseShouldProcessForStateChangingFunctions` | Warning | Manca ShouldProcess |
| `PSProvideCommentHelp` | Information | Manca help comment |

---

## Appendice B: Esempio di Codice Python

```python
# src/pssa/runner.py
import subprocess
import json
from typing import Optional, List
from pathlib import Path

class PSScriptAnalyzerRunner:
    """Esegue PSScriptAnalyzer e restituisce risultati strutturati."""
    
    def __init__(self, pwsh_path: str = "pwsh"):
        self.pwsh_path = pwsh_path
    
    def analyze(
        self,
        path: str,
        severity: Optional[List[str]] = None,
        include_rules: Optional[List[str]] = None,
        exclude_rules: Optional[List[str]] = None,
        recurse: bool = False
    ) -> dict:
        """Analizza uno script o directory PowerShell."""
        
        # Costruzione comando
        cmd = [
            self.pwsh_path,
            "-NoProfile",
            "-Command",
            self._build_command(path, severity, include_rules, exclude_rules, recurse)
        ]
        
        # Esecuzione
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8"
        )
        
        # Parsing output
        if result.returncode != 0:
            raise RuntimeError(f"PSScriptAnalyzer failed: {result.stderr}")
        
        return self._parse_output(result.stdout)
    
    def _build_command(self, path, severity, include_rules, exclude_rules, recurse):
        """Costruisce il comando PowerShell."""
        parts = [
            "Invoke-ScriptAnalyzer",
            f"-Path '{path}'",
            "-ErrorAction SilentlyContinue"
        ]
        
        if recurse:
            parts.append("-Recurse")
        
        if severity:
            parts.append(f"-Severity {','.join(severity)}")
        
        if include_rules:
            parts.append(f"-IncludeRule {','.join(include_rules)}")
        
        if exclude_rules:
            parts.append(f"-ExcludeRule {','.join(exclude_rules)}")
        
        parts.append("| ConvertTo-Json -Depth 5")
        
        return " ".join(parts)
    
    def _parse_output(self, output: str) -> dict:
        """Converte output JSON in struttura Python."""
        if not output.strip():
            return {"violations": [], "summary": {"total": 0}}
        
        violations = json.loads(output)
        if not isinstance(violations, list):
            violations = [violations]
        
        summary = {
            "total": len(violations),
            "errors": sum(1 for v in violations if v.get("Severity") == "Error"),
            "warnings": sum(1 for v in violations if v.get("Severity") == "Warning"),
            "information": sum(1 for v in violations if v.get("Severity") == "Information")
        }
        
        return {
            "violations": violations,
            "summary": summary
        }
```

---

**Fine Documento**

*Generato il 3 Marzo 2026*

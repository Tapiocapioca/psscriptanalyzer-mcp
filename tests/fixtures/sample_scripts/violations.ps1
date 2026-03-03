# Sample PowerShell script with violations for testing

# PSAvoidUsingCmdletAliases - using alias instead of full name
dir C:\Temp | ? { $_.Name -like '*.txt' }

# PSAvoidUsingWriteHost - should use Write-Output
Write-Host "Processing files..."

# PSAvoidUsingPlainTextForPassword - security issue
function Get-UserData {
    param(
        [string]$UserName,
        [string]$Password
    )
    # Connect with credentials
    Connect-Service -User $UserName -Password $Password
}

# PSUseShouldProcessForStateChangingFunctions - missing ShouldProcess
function Remove-OldData {
    param([string]$Path)
    Remove-Item $Path -Recurse -Force
}

# Missing help comment (PSProvideCommentHelp)
function Test-Connection {
    param([string]$Server)
    Test-NetConnection -ComputerName $Server
}

# PSAvoidUsingInvokeExpression - security risk
$command = "Get-Process"
Invoke-Expression $command

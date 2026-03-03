# Clean PowerShell script - no violations

<#
.SYNOPSIS
    Gets user data from the service.

.DESCRIPTION
    Retrieves user information from the configured service endpoint.

.PARAMETER Credential
    The credentials to use for authentication.

.EXAMPLE
    Get-UserData -Credential $cred
#>
function Get-UserData {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [PSCredential]$Credential
    )

    process {
        $result = Invoke-RestMethod -Uri $env:API_URL -Credential $Credential
        Write-Output $result
    }
}

<#
.SYNOPSIS
    Removes old data files.

.DESCRIPTION
    Removes files older than the specified number of days.

.PARAMETER Path
    The path to clean up.

.PARAMETER DaysOld
    Remove files older than this many days.

.EXAMPLE
    Remove-OldData -Path 'C:\Temp' -DaysOld 30
#>
function Remove-OldData {
    [CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'High')]
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,

        [Parameter(Mandatory = $false)]
        [int]$DaysOld = 30
    )

    process {
        if ($PSCmdlet.ShouldProcess($Path, "Remove files older than $DaysOld days")) {
            $cutoff = (Get-Date).AddDays(-$DaysOld)
            Get-ChildItem -Path $Path -File |
                Where-Object { $_.LastWriteTime -lt $cutoff } |
                Remove-Item -Force
        }
    }
}

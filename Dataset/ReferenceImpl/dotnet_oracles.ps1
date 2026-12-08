$ErrorActionPreference = 'Stop'

# ASCII JSON transport preserves null, control characters and exact code points.
$requests = [Console]::In.ReadToEnd() | ConvertFrom-Json -AsHashtable -DateKind String
$results = foreach ($request in $requests) {
    $inputValue = $request['input']
    switch ($request['requirement']) {
        'R01' {
            if ($null -eq $inputValue) {
                @{
                    value = [string]::IsNullOrWhiteSpace(
                        [System.Management.Automation.Language.NullString]::Value
                    )
                }
            } else {
                @{ value = [string]::IsNullOrWhiteSpace([string]$inputValue) }
            }
        }
        'R02' {
            try {
                @{
                    value = [Math]::Clamp(
                        [int]$inputValue[0], [int]$inputValue[1], [int]$inputValue[2]
                    )
                }
            } catch [System.Management.Automation.MethodInvocationException] {
                @{ exception = $_.Exception.InnerException.GetType().Name }
            }
        }
        default { throw "Unsupported .NET oracle $($request['requirement'])" }
    }
}

ConvertTo-Json -Compress -Depth 4 -InputObject @{
    runtime = [Environment]::Version.ToString()
    powershell = $PSVersionTable.PSVersion.ToString()
    results = @($results)
}

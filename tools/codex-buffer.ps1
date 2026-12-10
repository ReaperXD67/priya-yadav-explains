# Apply this project's Buffer configuration to the current CLI invocation.
$configPath = Join-Path $PSScriptRoot '../.codex/config.toml'
$bufferSetting = (Get-Content -LiteralPath $configPath | Where-Object { $_ -match '^mcp_servers\.buffer\s*=' })
if (@($bufferSetting).Count -ne 1) { throw 'Expected one Buffer server setting in .codex/config.toml' }
& codex --config $bufferSetting @args
exit $LASTEXITCODE

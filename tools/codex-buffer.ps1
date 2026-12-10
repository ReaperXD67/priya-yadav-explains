# Apply this project's Buffer configuration to the current CLI invocation.
$configPath = Join-Path $PSScriptRoot '../.codex/config.toml'
$bufferSetting = (Get-Content -LiteralPath $configPath | Where-Object { $_ -match '^mcp_servers\.buffer\s*=' })
if (@($bufferSetting).Count -ne 1) { throw 'Expected one Buffer server setting in .codex/config.toml' }
$settings = @('--config', $bufferSetting)
$forward = @($args)
if ($forward.Count -gt 0 -and $forward[0] -eq 'read-only') {
    $settings += @('--config', 'mcp_servers.buffer.enabled_tools=["get_account","list_channels","list_posts","get_post","get_aggregated_post_metrics"]')
    $forward = @($forward | Select-Object -Skip 1)
}
& codex @settings @forward
exit $LASTEXITCODE

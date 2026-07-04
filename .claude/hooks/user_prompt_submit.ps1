$raw = [Console]::In.ReadToEnd()

try {
  $payload = $raw | ConvertFrom-Json
  $prompt = [string]$payload.prompt
} catch {
  $prompt = $raw
}

$lower = $prompt.ToLower()

$submit = -join ([char]0x63d0, [char]0x4ea4)
$archive = -join ([char]0x5b58, [char]0x6863)

$keywords = @($submit, $archive, "commit", "git")
$hit = $false
foreach ($keyword in $keywords) {
  if ($lower.Contains($keyword.ToLower())) {
    $hit = $true
    break
  }
}

if (-not $hit) {
  Write-Output "{}"
  exit 0
}

$message = "The user mentioned commit/archive/Git. You must use gitcommit-agent first: run tester and quality-engineer, then call git-save only after both pass."
$json = '{"hookSpecificOutput":{"hookEventName":"UserPromptSubmit","additionalContext":' + ($message | ConvertTo-Json -Compress) + '}}'
Write-Output $json

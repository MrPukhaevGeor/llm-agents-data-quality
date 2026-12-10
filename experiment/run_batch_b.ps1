Set-Location $PSScriptRoot
$env:LLM_BACKEND = 'cli'
$env:PYTHONUNBUFFERED = '1'
foreach ($s in 0,1,2) {
  "=== seed $s $(Get-Date) ==="
  python run_experiment.py --modes none exec critic critic_data --errors none leak --seeds $s --out results/runs_cli.jsonl
  if ($LASTEXITCODE -ne 0) { "seed $s stopped with exit code $LASTEXITCODE"; break }
}
"=== done $(Get-Date) ==="

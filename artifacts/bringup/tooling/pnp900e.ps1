$c = (Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like '*PID_900E*' } | Measure-Object).Count
if ($c -gt 0) { Write-Output 'YES' } else { Write-Output 'NO' }

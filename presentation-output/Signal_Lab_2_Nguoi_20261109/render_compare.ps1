$ErrorActionPreference='Stop'
$taskRoot='D:\Project\IOT\presentation-output\Signal_Lab_2_Nguoi_20261109'
$taskApp=$null
$taskOwnApp=$false
$taskDeck=$null
try {
 try {$taskApp=[Runtime.InteropServices.Marshal]::GetActiveObject('PowerPoint.Application')}
 catch {$taskApp=New-Object -ComObject PowerPoint.Application; $taskOwnApp=($taskApp.Presentations.Count -eq 0)}
 foreach($taskItem in @(@('sources\source.pptx','preview-source'),@('Signal_Lab_2_Nguoi.pptx','preview'))) {
  $taskFolder=Join-Path $taskRoot $taskItem[1]
  New-Item -ItemType Directory -Path $taskFolder -Force | Out-Null
  $taskDeck=$taskApp.Presentations.Open((Join-Path $taskRoot $taskItem[0]),-1,0,0)
  $taskDeck.Export($taskFolder,'PNG',1280,720)
  Write-Output ($taskItem[1]+': '+$taskDeck.Slides.Count+' slides rendered')
  $taskDeck.Close();$taskDeck=$null
 }
} finally {
 if($null -ne $taskDeck){$taskDeck.Close()}
 if($taskOwnApp -and $null -ne $taskApp -and $taskApp.Presentations.Count -eq 0){$taskApp.Quit()}
}

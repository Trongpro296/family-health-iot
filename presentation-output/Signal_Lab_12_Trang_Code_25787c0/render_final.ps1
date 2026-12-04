$ErrorActionPreference='Stop'
$taskRoot='D:\Project\IOT\presentation-output\Signal_Lab_12_Trang_Code_25787c0'
$taskApp=$null;$taskOwnApp=$false;$taskDeck=$null
try {
 try {$taskApp=[Runtime.InteropServices.Marshal]::GetActiveObject('PowerPoint.Application')}
 catch {$taskApp=New-Object -ComObject PowerPoint.Application; $taskOwnApp=($taskApp.Presentations.Count -eq 0)}
 $taskFolder=Join-Path $taskRoot 'preview'
 New-Item -ItemType Directory -Path $taskFolder -Force | Out-Null
 $taskDeck=$taskApp.Presentations.Open((Join-Path $taskRoot 'Signal_Lab_12_Trang_CapNhat_25787c0.pptx'),-1,0,0)
 $taskDeck.Export($taskFolder,'PNG',1280,720)
 Write-Output ('Rendered '+$taskDeck.Slides.Count+' final slides')
 $taskDeck.Close();$taskDeck=$null
} finally {
 if($null -ne $taskDeck){$taskDeck.Close()}
 if($taskOwnApp -and $null -ne $taskApp -and $taskApp.Presentations.Count -eq 0){$taskApp.Quit()}
}

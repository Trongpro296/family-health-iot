$ErrorActionPreference = 'Stop'
$taskProject='D:\Project\IOT\presentation-output\Signal_Lab_IoT_Defense_ppt169_20261103'
$taskInput=Get-Item -LiteralPath ($taskProject+'\Signal_Lab_IoT_Defense.pptx')
$taskOutput=$taskProject+'\preview'
New-Item -ItemType Directory -Path $taskOutput -Force | Out-Null
$taskPowerPoint=$null
$taskDeck=$null
try {
 $taskPowerPoint=New-Object -ComObject PowerPoint.Application
 $taskDeck=$taskPowerPoint.Presentations.Open($taskInput.FullName,-1,0,0)
 $taskDeck.Export($taskOutput,'PNG',1600,900)
 $taskDeck.SaveAs(($taskProject+'\Signal_Lab_IoT_Defense_Preview.pdf'),32)
 Write-Output ('Rendered '+$taskDeck.Slides.Count+' slides; PDF exported.')
} finally {
 if ($null -ne $taskDeck) { $taskDeck.Close() }
 if ($null -ne $taskPowerPoint) { $taskPowerPoint.Quit() }
}

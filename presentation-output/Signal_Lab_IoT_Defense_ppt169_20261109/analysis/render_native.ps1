$ErrorActionPreference='Stop'
$taskProject='D:\Project\IOT\presentation-output\Signal_Lab_IoT_Defense_ppt169_20261109'
$taskSource=$taskProject+'\Signal_Lab_IoT_Defense.pptx'
$taskOutput=$taskProject+'\preview'
New-Item -ItemType Directory -Path $taskOutput -Force | Out-Null
$taskApp=$null
$taskDeck=$null
try {
 $taskApp=New-Object -ComObject PowerPoint.Application
 $taskDeck=$taskApp.Presentations.Open($taskSource,-1,0,0)
 $taskDeck.Export($taskOutput,'PNG',1600,900)
 $taskDeck.SaveAs(($taskProject+'\Signal_Lab_IoT_Defense_CapNhat_09-11-2026.pdf'),32)
 Write-Output ('Rendered '+$taskDeck.Slides.Count+' pages and exported updated PDF.')
} finally {
 if($null -ne $taskDeck){$taskDeck.Close()}
 if($null -ne $taskApp){$taskApp.Quit()}
}

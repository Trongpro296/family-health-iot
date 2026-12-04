$ErrorActionPreference='Stop'
$taskRoot='D:\Project\IOT\report-work\citations-2026-11-10'
$taskDocPath='D:\Project\IOT\BTL-IoT-11-bo-sung-trich-dan.docx'
$taskWord=$null;$taskDocument=$null
try {
 'Creating isolated Word instance' | Set-Content ($taskRoot+'\word-stage.txt')
 $taskWord=New-Object -ComObject Word.Application
 $taskWord.Visible=$false
 $taskWord.DisplayAlerts=0
 'Opening output document' | Set-Content ($taskRoot+'\word-stage.txt')
 $taskDocument=$taskWord.Documents.Open($taskDocPath,$false,$false,$false)
 'Updating fields' | Set-Content ($taskRoot+'\word-stage.txt')
 $taskDocument.Fields.Update() | Out-Null
 $taskDocument.Repaginate()
 $taskDocument.Save()
 'Exporting PDF' | Set-Content ($taskRoot+'\word-stage.txt')
 $taskDocument.ExportAsFixedFormat(($taskRoot+'\qa.pdf'),17)
 Write-Output ('Exported '+$taskDocument.ComputeStatistics(2)+' pages')
 'Complete' | Set-Content ($taskRoot+'\word-stage.txt')
} finally {
 if($null -ne $taskDocument){$taskDocument.Close(0)}
 if($null -ne $taskWord -and $taskWord.Documents.Count -eq 0){$taskWord.Quit()}
}

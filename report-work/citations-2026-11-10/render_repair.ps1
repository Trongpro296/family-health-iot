$ErrorActionPreference='Stop'
$taskRoot='D:\Project\IOT\report-work\citations-2026-11-10'
$taskWord=$null;$taskDocument=$null
try {
 $taskWord=New-Object -ComObject Word.Application
 $taskWord.Visible=$false;$taskWord.DisplayAlerts=0
 $taskMissing=[Type]::Missing
 'Opening without update prompt' | Set-Content ($taskRoot+'\repair-stage.txt')
 $taskDocument=$taskWord.Documents.OpenNoRepairDialog('D:\Project\IOT\BTL-IoT-11-da-bo-sung-trich-dan.docx',$false,$false,$false)
 $taskDocument.Fields.Update() | Out-Null
 $taskDocument.Repaginate()
 $taskDocument.Save()
 'Exporting PDF' | Set-Content ($taskRoot+'\repair-stage.txt')
 $taskDocument.Repaginate()
 $taskDocument.ExportAsFixedFormat(($taskRoot+'\qa.pdf'),17)
 Write-Output ('Exported '+$taskDocument.ComputeStatistics(2)+' pages')
} finally {
 if($null -ne $taskDocument){$taskDocument.Close(0)}
 if($null -ne $taskWord -and $taskWord.Documents.Count -eq 0){$taskWord.Quit()}
}

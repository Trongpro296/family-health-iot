$ErrorActionPreference='Stop'
$taskRoot='D:\Project\IOT\report-work\update-2026-11-09'
$taskDocPath='D:\Project\IOT\bao-cao-IoT-cap-nhat-code-09-11-2026.docx'
$taskWord=$null
$taskDocument=$null
$taskOwnWord=$false
try {
 try {$taskWord=[Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')}
 catch {$taskWord=New-Object -ComObject Word.Application; $taskOwnWord=$true}
 $taskDocument=$taskWord.Documents.Open($taskDocPath,$false,$true,$false)
 $taskDocument.Repaginate()
 $taskDocument.ExportAsFixedFormat(($taskRoot+'\qa.pdf'),17)
 Write-Output ('Exported '+$taskDocument.ComputeStatistics(2)+' pages')
} finally {
 if($null -ne $taskDocument){$taskDocument.Close(0)}
 if($taskOwnWord -and $null -ne $taskWord -and $taskWord.Documents.Count -eq 0){$taskWord.Quit()}
}

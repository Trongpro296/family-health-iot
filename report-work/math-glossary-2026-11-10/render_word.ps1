$ErrorActionPreference='Stop'
$taskRoot='D:\Project\IOT\report-work\math-glossary-2026-11-10'
$taskDocPath='D:\Project\IOT\bao-cao-IoT-bo-sung-tu-viet-tat-va-cong-thuc-10-11-2026.docx'
$taskWord=$null;$taskDocument=$null;$taskOwnWord=$false
try {
 try {$taskWord=[Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')}
 catch {$taskWord=New-Object -ComObject Word.Application;$taskOwnWord=$true}
 $taskDocument=$taskWord.Documents.Open($taskDocPath,$false,$false,$false)
 for($taskMathIndex=1;$taskMathIndex -le $taskDocument.OMaths.Count;$taskMathIndex++){
  $taskMath=$taskDocument.OMaths.Item($taskMathIndex)
  if($taskMath.Range.ParagraphFormat.Alignment -eq 1){
   $taskMath.Type=0
   $taskMath.BuildUp()
   $taskMath.Range.ParagraphFormat.LineSpacingRule=3
   $taskMath.Range.ParagraphFormat.LineSpacing=24
  }
 }
 $taskDocument.Fields.Update() | Out-Null
 $taskDocument.Repaginate()
 $taskDocument.Save()
 $taskDocument.ExportAsFixedFormat(($taskRoot+'\qa.pdf'),17)
 Write-Output ('Exported '+$taskDocument.ComputeStatistics(2)+' pages')
} finally {
 if($null -ne $taskDocument){$taskDocument.Close(0)}
 if($taskOwnWord -and $null -ne $taskWord -and $taskWord.Documents.Count -eq 0){$taskWord.Quit()}
}


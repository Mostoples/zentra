param($d,$p)
$w=New-Object -ComObject Word.Application;$w.Visible=$false;$w.DisplayAlerts=0
try{$x=$w.Documents.Open($d)
foreach($t in $x.TablesOfContents){$t.Update();$t.Range.ParagraphFormat.SpaceAfter=0;$t.Range.ParagraphFormat.LineSpacingRule=0;$x.Repaginate();$t.UpdatePageNumbers()}
$x.Save();$x.SaveAs([ref]$p,[ref]17);$x.Close($false)}finally{$w.Quit()}

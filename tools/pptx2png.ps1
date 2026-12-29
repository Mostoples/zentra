param($f,$o)
$f=(Resolve-Path $f).Path; New-Item -ItemType Directory -Force $o | Out-Null; $o=(Resolve-Path $o).Path
$a=New-Object -ComObject PowerPoint.Application; $d=$a.Presentations.Open($f,-1,0,0)
$d.SaveAs(($f -replace '\.pptx$','.pdf'),32); $i=1; foreach($s in $d.Slides){$s.Export("$o\s{0:d2}.png" -f $i,'PNG',1280,720);$i++}
$d.Close(); if($a.Presentations.Count -eq 0){$a.Quit()}

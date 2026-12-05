# Export every slide of the deck to PNG via PowerPoint (visual QA) and a PDF copy.
param([string]$Deck = "C:\dev\gadget-guide-rag\docs\GadgetGuide_Group2_Deck.pptx",
      [string]$Out = "C:\dev\gadget-guide-rag\deck\render")
New-Item -ItemType Directory -Force $Out | Out-Null
Remove-Item "$Out\*.png" -ErrorAction SilentlyContinue
$pp = New-Object -ComObject PowerPoint.Application
$pres = $pp.Presentations.Open($Deck, $true, $false, $false)
$i = 1
foreach ($s in $pres.Slides) { $s.Export("$Out\slide-$i.png", "PNG", 1600, 900); $i++ }
$pres.SaveAs(($Deck -replace '\.pptx$', '.pdf'), 32)
$pres.Close()
$pp.Quit()
"rendered $($i-1) slides"

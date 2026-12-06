$ErrorActionPreference = "Stop"
$B = "C:\Users\Chien\AppData\Local\Temp\claude\17de54951fbeb83f\25a39018-4b32-4005-a8c6-a419cffc962f\scratchpad\build"
$ppt = New-Object -ComObject PowerPoint.Application
try {
  $d = $ppt.Presentations.Open("$B\deck_wt.pptx", 0, 0, 0)
  if ($d.Slides.Count -ne 29) { throw "expected 29 slides in the Part 1-2 deck" }
  # Part 3 divider = copy of the Part 2 divider (slide 16), placed after the Part 2 recap
  $dup = $d.Slides.Item(16).Duplicate()
  $dup.MoveTo(28)
  [void]$d.Slides.InsertFromFile("$B\p3.pptx", 28, 1, 18)          # -> 29..46
  [void]$d.Slides.InsertFromFile("$B\cuong_scaled.pptx", 46, 28, 39) # -> 47..58
  [void]$d.Slides.InsertFromFile("$B\p3.pptx", 60, 19, 19)           # Part 3 references -> 61
  "total slides: " + $d.Slides.Count
  $d.SaveAs("$B\assembled.pptx")
  $d.Close()
} finally { $ppt.Quit() }

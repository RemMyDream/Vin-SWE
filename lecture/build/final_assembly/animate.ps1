# Fade in each "Round two" picture on click (Part 3 two-round demos).
$ErrorActionPreference = "Stop"
$ppt = New-Object -ComObject PowerPoint.Application
try {
  $d = $ppt.Presentations.Open("C:\Users\Chien\AppData\Local\Temp\claude\17de54951fbeb83f\25a39018-4b32-4005-a8c6-a419cffc962f\scratchpad\build\final.pptx", 0, 0, 0)
  $n = 0
  foreach ($s in $d.Slides) {
    foreach ($sh in $s.Shapes) {
      if ($sh.Name -eq "Round two") {
        [void]$s.TimeLine.MainSequence.AddEffect($sh, 10, 0, 1)   # msoAnimEffectFade, on page click
        $n++; "slide " + $s.SlideIndex + ": round-two fade added"
      }
    }
  }
  if ($n -ne 2) { throw "expected 2 round-two pictures, found $n" }
  $d.Save()
  $d.Close()
} finally { $ppt.Quit() }

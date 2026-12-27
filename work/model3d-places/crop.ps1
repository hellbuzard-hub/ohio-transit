param([string]$in, [int]$x, [int]$y, [int]$w, [int]$h, [int]$s, [string]$out)
Add-Type -AssemblyName System.Drawing
$im = [System.Drawing.Image]::FromFile($in); $b = New-Object System.Drawing.Bitmap ($w * $s), ($h * $s); $g = [System.Drawing.Graphics]::FromImage($b)
$g.InterpolationMode = 'NearestNeighbor'; $g.PixelOffsetMode = 'Half'
$g.DrawImage($im, (New-Object System.Drawing.Rectangle 0, 0, ($w * $s), ($h * $s)), (New-Object System.Drawing.Rectangle $x, $y, $w, $h), [System.Drawing.GraphicsUnit]::Pixel)
$b.Save($out); $g.Dispose(); $b.Dispose(); $im.Dispose()

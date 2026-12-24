# Builds ..\build\DeskPets.exe from the .cs files here and every ..\animals\*.json that is whole.
#   powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1 [-Test]      -Test: runs the self-test too, without any window
# Nothing is downloaded and nothing is deleted: an older DeskPets.exe goes to ..\build\Old versions with its date.
param([switch]$Test)
$ErrorActionPreference = 'Stop'
$src = $PSScriptRoot
$root = Split-Path $src
$build = Join-Path $root 'build'
$work = Join-Path $build 'engine'
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path $csc)) { $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe' }
New-Item -ItemType Directory -Force $work, "$work\pets", "$build\Old versions" | Out-Null
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Web.Extensions

# 1. The pets: checked with the program's own reader (Art.cs), then packed.
$check = Join-Path $work 'PetCheck.exe'
$checkSource = Join-Path $work 'PetCheck.cs'
@'
using System; using System.IO; using System.Text;
static class PetCheck {
  static int Main(string[] a) {
    foreach (string f in a) {
      try { string t = File.ReadAllText(f, Encoding.UTF8); string id = DeskPets.PetArt.Read(t).Id; if (id != Path.GetFileNameWithoutExtension(f)) throw new Exception("its id is " + id); Console.WriteLine("ok"); }
      catch (Exception e) { Console.WriteLine(e.Message.Replace("\r", " ").Replace("\n", " ")); }
    }
    return 0;
  }
}
'@ | Set-Content -Encoding UTF8 $checkSource
& $csc /nologo /target:exe /nowarn:649 "/out:$check" /r:System.Web.Extensions.dll $checkSource "$src\Art.cs" "$src\Model.cs"
if ($LASTEXITCODE -ne 0) { throw 'The pet checker could not be built.' }

$list = @(Get-ChildItem "$root\animals" -Filter *.json | Where-Object { $_.Name -notlike '_*' } | Sort-Object Name)
# A copy first: a pet file may be written again while it is being packed.
$copies = @(); foreach ($f in $list) { $c = Join-Path "$work\pets" $f.Name; Copy-Item $f.FullName $c -Force; $copies += $c }
$answers = @(); if ($copies.Count -gt 0) { $answers = @(& $check @copies) }
function Compress-File($from, $to) {
  $bytes = [IO.File]::ReadAllBytes($from)
  $out = [IO.File]::Create($to)
  $zip = New-Object IO.Compression.GZipStream($out, [IO.Compression.CompressionMode]::Compress)
  $zip.Write($bytes, 0, $bytes.Length); $zip.Dispose(); $out.Dispose()
}
$resources = @(); $packed = @()
for ($i = 0; $i -lt $copies.Count; $i++) {
  $id = [IO.Path]::GetFileNameWithoutExtension($copies[$i])
  if ($answers[$i] -ne 'ok') { Write-Output "SKIPPED $id.json: $($answers[$i])"; continue }
  $gz = Join-Path "$work\pets" "$id.gz"; Compress-File $copies[$i] $gz
  $resources += "/resource:$gz,pet.$id"; $packed += $id
}
if ($packed.Count -eq 0) { throw 'There is no pet to pack.' }
$fx = Join-Path $root 'animals\_fx.json'
if (Test-Path $fx) { Copy-Item $fx "$work\pets\_fx.json" -Force; Compress-File "$work\pets\_fx.json" "$work\pets\_fx.gz"; $resources += "/resource:$work\pets\_fx.gz,pet._fx" }

# 2. The icon: the white bunny (or the first pet) in seven sizes.
$iconPet = if ($packed -contains 'bunny') { 'bunny' } else { $packed[0] }
$js = New-Object System.Web.Script.Serialization.JavaScriptSerializer; $js.MaxJsonLength = [int]::MaxValue
$pet = $js.DeserializeObject([IO.File]::ReadAllText("$work\pets\$iconPet.json"))
$rows = $pet['frames'][$pet['anims']['sit']['frames'][0]]; $palette = $pet['colours'][0]['palette']
$x0 = 99; $x1 = 0; $y0 = 99; $y1 = 0
for ($y = 0; $y -lt 42; $y++) { for ($x = 0; $x -lt 44; $x++) { if ($rows[$y][$x] -ne '.') { $x0 = [Math]::Min($x0, $x); $x1 = [Math]::Max($x1, $x); $y0 = [Math]::Min($y0, $y); $y1 = [Math]::Max($y1, $y) } } }
$side = [Math]::Max($x1 - $x0, $y1 - $y0) + 1
$one = New-Object Drawing.Bitmap($side, $side)
for ($y = $y0; $y -le $y1; $y++) { for ($x = $x0; $x -le $x1; $x++) { $l = [string]$rows[$y][$x]; if ($l -ne '.') { $one.SetPixel($x - $x0 + [int][Math]::Floor(($side - ($x1 - $x0 + 1)) / 2), $y - $y0 + $side - ($y1 - $y0 + 1), [Drawing.ColorTranslator]::FromHtml($palette[$l].Substring(0, 7))) } } }
$pictures = foreach ($s in 16, 20, 24, 32, 48, 64, 256) {
  $b = New-Object Drawing.Bitmap($s, $s); $g = [Drawing.Graphics]::FromImage($b)
  $k = [Math]::Floor($s / $side)
  if ($k * $side -ge 0.75 * $s) { $g.InterpolationMode = 'NearestNeighbor'; $w = $k * $side } else { $g.InterpolationMode = 'HighQualityBicubic'; $w = $s }
  $g.PixelOffsetMode = 'Half'; $g.DrawImage($one, (New-Object Drawing.Rectangle([int][Math]::Floor(($s - $w) / 2), [int]($s - $w), [int]$w, [int]$w))); $g.Dispose()
  $m = New-Object IO.MemoryStream
  if ($s -eq 256) { $b.Save($m, [Drawing.Imaging.ImageFormat]::Png) }
  else {
    # An ordinary icon picture: header, colours from the bottom up, and an empty mask.
    $bw = New-Object IO.BinaryWriter($m)
    foreach ($v in 40, $s, (2 * $s)) { $bw.Write([int]$v) }; $bw.Write([int16]1); $bw.Write([int16]32); foreach ($v in 0, 0, 0, 0, 0, 0) { $bw.Write([int]$v) }
    for ($y = $s - 1; $y -ge 0; $y--) { for ($x = 0; $x -lt $s; $x++) { $bw.Write([int]$b.GetPixel($x, $y).ToArgb()) } }
    $bw.Write((New-Object byte[] ([int]([Math]::Ceiling($s / 32) * 4 * $s)))); $bw.Flush()
  }
  $b.Dispose(); , @($s, $m.ToArray())
}
$icon = Join-Path $work 'DeskPets.ico'
$bw = New-Object IO.BinaryWriter([IO.File]::Create($icon))
$bw.Write([int16]0); $bw.Write([int16]1); $bw.Write([int16]$pictures.Count); $at = 6 + 16 * $pictures.Count
foreach ($p in $pictures) { $n = [byte]($p[0] % 256); $bw.Write($n); $bw.Write($n); $bw.Write([int16]0); $bw.Write([int16]1); $bw.Write([int16]32); $bw.Write([int]$p[1].Length); $bw.Write([int]$at); $at += $p[1].Length }
foreach ($p in $pictures) { $bw.Write([byte[]]$p[1]) }
$bw.Dispose()

# 3. The program. No network code may slip in.
$code = @(Get-ChildItem $src -Filter *.cs)
if (Select-String -Path $code.FullName -Pattern 'System\.Net|WebClient|HttpClient|Sockets' -Quiet) { throw 'Network code found.' }
$new = Join-Path $work 'DeskPets.exe'
& $csc /nologo /target:winexe /platform:anycpu /optimize+ /warn:4 "/out:$new" "/win32icon:$icon" "/win32manifest:$src\app.manifest" /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.Web.Extensions.dll @resources @($code.FullName)
if ($LASTEXITCODE -ne 0) { throw 'The program could not be built.' }

# 4. The self-test: no window, no tray icon.
if ($Test) {
  $env:DESKPETS_NO_UI = '1'
  $p = Start-Process $new -ArgumentList '--selftest', "`"$build\engine\selftest`"" -PassThru -WindowStyle Hidden
  $null = $p.Handle
  if (-not $p.WaitForExit(540000)) { $p.Kill(); throw 'The self-test took too long.' }
  Get-Content "$build\engine\selftest\report.txt" -Encoding UTF8
  if ($p.ExitCode -ne 0) { throw "The self-test went wrong (code $($p.ExitCode)); build\DeskPets.exe was not replaced." }
}
$exe = Join-Path $build 'DeskPets.exe'
if (Test-Path $exe) { Move-Item $exe (Join-Path "$build\Old versions" ("DeskPets {0:yyyy-MM-dd HHmmss}.exe" -f (Get-Date))) }
Copy-Item $new $exe
Write-Output ("{0}: {1} KB, {2} pets ({3})" -f $exe, [Math]::Round((Get-Item $exe).Length / 1KB), $packed.Count, ($packed -join ', '))

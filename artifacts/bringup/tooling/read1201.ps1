param(
    [string]$winHex = 'a3108600',
    [int]$winLen = 65536,
    [string]$stkHex = 'a30c4878',
    [int]$stkLen = 128,
    [string]$outWin = 'vals-v1201-win.bin',
    [string]$outStk = 'vals-v1201-stk.bin',
    [string]$legHex = 'a2001000',
    [int]$legLen = 4096,
    [string]$rfsHex = 'a317e871',
    [int]$rfsLen = 64,
    [string]$outLeg = 'vals-v1201-leg.bin',
    [string]$outRfs = 'vals-v1201-rfs.bin',
    [string]$win2Hex = 'a3158000',
    [int]$win2Len = 4096,
    [string]$outWin2 = 'vals-v1201-win2.bin'
)
$ErrorActionPreference = 'Stop'
$sp = New-Object System.IO.Ports.SerialPort 'COM3',120100,'None',8,'One'
$sp.ReadTimeout = 5000
$sp.WriteTimeout = 5000
$sp.Open()
function Read-Exact([int]$n) {
    $b = New-Object byte[] $n
    $off = 0
    while ($off -lt $n) {
        $r = $script:sp.Read($b, $off, $n - $off)
        if ($r -le 0) { throw "short read $off/$n" }
        $off += $r
    }
    return ,$b
}
$hello = $null
for ($i = 0; $i -lt 60; $i++) {
    if ($sp.BytesToRead -ge 48) {
        $b = Read-Exact 48
        if ([BitConverter]::ToUInt32($b, 0) -eq 1) { $hello = $b; break }
    }
    Start-Sleep -Milliseconds 300
}
if ($null -eq $hello) { throw 'NO HELLO' }
$mode = [BitConverter]::ToUInt32($hello, 20)
"HELLO ok mode=$mode"
$resp = New-Object byte[] 48
[BitConverter]::GetBytes([uint32]2).CopyTo($resp, 0)
[BitConverter]::GetBytes([uint32]0x30).CopyTo($resp, 4)
[BitConverter]::GetBytes([uint32]2).CopyTo($resp, 8)
[BitConverter]::GetBytes([uint32]1).CopyTo($resp, 12)
[BitConverter]::GetBytes([uint32]0).CopyTo($resp, 16)
[BitConverter]::GetBytes([uint32]$mode).CopyTo($resp, 20)
$sp.Write($resp, 0, 48)
$hdr = Read-Exact 8
$plen = [BitConverter]::ToUInt32($hdr, 4)
if ($plen -gt 8) { $null = Read-Exact ([int]$plen - 8) }
$hc = [BitConverter]::ToUInt32($hdr, 0)
"READY hdr cmd=0x{0:x} plen={1}" -f $hc, $plen
function Read-Region([uint64]$addr, [int]$len) {
    $all = New-Object System.Collections.Generic.List[byte]
    $cur = $addr
    $left = $len
    while ($left -gt 0) {
        $n = [Math]::Min(256, $left)
        $rd = New-Object byte[] 24
        [BitConverter]::GetBytes([uint32]0x11).CopyTo($rd, 0)
        [BitConverter]::GetBytes([uint32]0x18).CopyTo($rd, 4)
        [BitConverter]::GetBytes([uint64]$cur).CopyTo($rd, 8)
        [BitConverter]::GetBytes([uint64]$n).CopyTo($rd, 16)
        $sp.Write($rd, 0, 24)
        $buf = Read-Exact $n
        $all.AddRange($buf)
        $cur += $n
        $left -= $n
    }
    return ,$all.ToArray()
}
$w = Read-Region ([Convert]::ToUInt64($winHex, 16)) $winLen
[System.IO.File]::WriteAllBytes($outWin, $w)
"WIN_OK {0} bytes -> {1}" -f $w.Length, $outWin
$w2 = Read-Region ([Convert]::ToUInt64($win2Hex, 16)) $win2Len
[System.IO.File]::WriteAllBytes($outWin2, $w2)
"WIN2_OK {0} bytes -> {1}" -f $w2.Length, $outWin2
$s = Read-Region ([Convert]::ToUInt64($stkHex, 16)) $stkLen
[System.IO.File]::WriteAllBytes($outStk, $s)
"STK_OK {0} bytes -> {1}" -f $s.Length, $outStk
$g = Read-Region ([Convert]::ToUInt64($legHex, 16)) $legLen
[System.IO.File]::WriteAllBytes($outLeg, $g)
"LEG_OK {0} bytes -> {1}" -f $g.Length, $outLeg
$r = Read-Region ([Convert]::ToUInt64($rfsHex, 16)) $rfsLen
[System.IO.File]::WriteAllBytes($outRfs, $r)
"RFS_OK {0} bytes -> {1}" -f $r.Length, $outRfs
$sp.Close()
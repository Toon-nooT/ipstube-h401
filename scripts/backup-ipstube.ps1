#Requires -Version 5.1
<#
.SYNOPSIS
    Read-only full flash backup of an EleksTubeHAX supported clock (IPSTube, EleksTube, ...).

.DESCRIPTION
    Wraps the esptool.exe that ships with the EleksTubeHAX repository and:

      1. identifies chip type, MAC address and the real SPI flash size (flash_id),
      2. dumps the complete flash (bootloader + partition table + application +
         LittleFS clock faces + NVS/WiFi credentials) into one .bin file,
      3. reads the flash a second time and compares SHA256 hashes (verification),
      4. documents the partition table, the ESP-IDF app description and version
         strings in a companion *_info.txt file and writes a .sha256 file.

    Nothing is ever written to the clock - only flash_id and read_flash are used.
    This is the backup procedure from README.md section 4 "Backup first" and
    firmware/README.md section 2, without editing the tracked .cmd files.

    Most IPSTube clocks do not auto-reset into download mode: unplug the USB-C
    cable, hold the clock button, plug the cable back in, keep the button held
    for about a second, then release it. The script retries the connection for
    -ConnectTimeoutSec seconds, so start it first and then do the plug dance.

.PARAMETER Port
    Serial port of the clock, e.g. COM5 (see Device Manager, "USB-SERIAL CH340").

.PARAMETER Baud
    Download baud rate. 921600 is what the repo scripts use; drop to 460800 or
    115200 when a read fails or is reported as incomplete.

.PARAMETER Before
    esptool --before strategy. Default 'no_reset' is right for clocks that are
    held in download mode by the button procedure (IPSTube). Use 'default_reset'
    only for clocks whose USB-serial auto-reset circuit works - on an IPSTube it
    just resets the chip into the normal firmware, because only RTS is wired.

.PARAMETER ConnectTimeoutSec
    How long to keep retrying the initial connection.

.PARAMETER RepoRoot
    Workspace root that contains the EleksTubeHAX folder. Defaults to the parent
    folder of this script.

.PARAMETER OutDir
    Folder for the backup files. Defaults to <RepoRoot>\backups.

.PARAMETER VerifyDump
    Verification mode: path of an existing dump. The clock is read (read-only
    verify_flash) and compared with that file. Use this after a second manual
    download-mode entry; the clock must be power-cycled for it, because esptool
    leaves the flasher stub at 921600 baud after a read.

.EXAMPLE
    .\backup-ipstube.ps1 -Port COM5

.EXAMPLE
    .\backup-ipstube.ps1 -Port COM5 -VerifyDump .\backups\flashbackup_..._full8MB.bin

.EXAMPLE
    .\backup-ipstube.ps1 -Port COM5 -Before default_reset   # clock with working auto-reset
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^COM\d+$')]
    [string]$Port,

    [int]$Baud = 921600,

    [ValidateSet('default_reset', 'usb_reset', 'no_reset', 'no_reset_no_sync')]
    [string]$Before = 'no_reset',

    [int]$ConnectTimeoutSec = 90,

    [string]$RepoRoot,

    [string]$OutDir,

    [string]$VerifyDump
)

$ErrorActionPreference = 'Stop'

# --- paths --------------------------------------------------------------------
if (-not $RepoRoot) { $RepoRoot = Split-Path -Parent $PSScriptRoot }
$Esptool = Join-Path $RepoRoot 'EleksTubeHAX\firmware\esptool.exe'
if (-not (Test-Path -LiteralPath $Esptool)) {
    throw "esptool.exe not found at '$Esptool'. Use -RepoRoot to point at the workspace root."
}
if (-not $OutDir) { $OutDir = Join-Path $RepoRoot 'backups' }
if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
    Write-Host "Created backup folder: $OutDir"
}


# --- helpers ------------------------------------------------------------------
function Invoke-Esptool {
    param([Parameter(Mandatory = $true)][string[]]$Arguments)

    Write-Verbose ('esptool ' + ($Arguments -join ' '))
    $raw = & $Esptool @Arguments 2>&1
    $exit = $LASTEXITCODE
    $lines = @($raw | ForEach-Object { $_.ToString() })

    [pscustomobject]@{
        ExitCode = $exit
        Lines    = $lines
        Text     = ($lines -join [Environment]::NewLine)
        Command  = ('esptool ' + ($Arguments -join ' '))
    }
}

function Read-FlashRegion {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][long]$Offset,
        [Parameter(Mandatory = $true)][int]$Count
    )

    $stream = [System.IO.File]::OpenRead($Path)
    try {
        if ($Offset -ge $stream.Length) { return $null }
        if (($Offset + $Count) -gt $stream.Length) { $Count = [int]($stream.Length - $Offset) }

        $buffer = New-Object byte[] $Count
        $stream.Position = $Offset
        $total = 0
        while ($total -lt $Count) {
            $read = $stream.Read($buffer, $total, $Count - $total)
            if ($read -le 0) { break }
            $total += $read
        }

        # the comma keeps the byte[] intact when it leaves the function
        if ($total -eq $Count) { return , $buffer }
        $trimmed = New-Object byte[] $total
        [System.Array]::Copy($buffer, $trimmed, $total)
        return , $trimmed
    }
    finally {
        $stream.Dispose()
    }
}

function Get-PartitionTable {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [long]$Offset = 0x8000
    )

    $raw = Read-FlashRegion -Path $Path -Offset $Offset -Count 0x1000
    if (-not $raw) { return @() }

    $appSubtypes = @{ 0x00 = 'factory'; 0x10 = 'ota_0'; 0x11 = 'ota_1'; 0x20 = 'test' }
    $dataSubtypes = @{
        0x00 = 'ota'; 0x01 = 'phy'; 0x02 = 'nvs'; 0x03 = 'coredump'; 0x04 = 'nvs_keys'
        0x05 = 'efuse'; 0x06 = 'undefined'; 0x80 = 'esphttpd'; 0x81 = 'fat'; 0x82 = 'spiffs'; 0x83 = 'littlefs'
    }

    $entries = New-Object System.Collections.ArrayList
    for ($i = 0; $i -lt 95; $i++) {
        $pos = $i * 32
        if (([BitConverter]::ToUInt16($raw, $pos)) -ne 0x50AA) { break }

        $type = $raw[$pos + 2]
        $subtype = $raw[$pos + 3]
        $partOffset = [BitConverter]::ToUInt32($raw, $pos + 4)
        $partSize = [BitConverter]::ToUInt32($raw, $pos + 8)
        $label = ([System.Text.Encoding]::ASCII.GetString($raw, $pos + 0x0C, 16)).TrimEnd([char]0)

        if ($type -eq 0) { $typeName = 'app'; $subName = $appSubtypes[[int]$subtype] }
        elseif ($type -eq 1) { $typeName = 'data'; $subName = $dataSubtypes[[int]$subtype] }
        else { $typeName = ('0x{0:X2}' -f $type); $subName = $null }
        if (-not $subName) { $subName = ('0x{0:X2}' -f $subtype) }

        [void]$entries.Add([pscustomobject]@{
            Index   = $i
            Label   = $label
            Type    = $typeName
            SubType = $subName
            Offset  = $partOffset
            Size    = $partSize
        })
    }
    return $entries.ToArray()
}

function Get-AppDescription {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][long]$AppOffset
    )

    # The ESP application image starts with 0xE9 and carries esp_app_desc_t near
    # its beginning (0x20 in ESP-IDF 4.x). Scan the first block so that images
    # built with other IDF versions are handled as well.
    $head = Read-FlashRegion -Path $Path -Offset $AppOffset -Count 0x1000
    if (-not $head -or $head.Length -lt 0xA0) { return $null }
    if ($head[0] -ne 0xE9) { return $null }

    $descOffset = -1
    for ($i = 4; $i -le ($head.Length - 0x90); $i++) {
        # ESP_APP_DESC_MAGIC_WORD = 0xABCD5432 (compared as signed Int32 on purpose:
        # PowerShell turns the hex literal into a negative Int32)
        if ([BitConverter]::ToInt32($head, $i) -eq 0xABCD5432) { $descOffset = $i; break }
    }
    if ($descOffset -lt 0) { return $null }

    $raw = New-Object byte[] 0x90
    [System.Array]::Copy($head, $descOffset, $raw, 0, 0x90)

    $ascii = [System.Text.Encoding]::ASCII
    $getField = {
        param([int]$fieldOffset, [int]$fieldLength)
        ($ascii.GetString($raw, $fieldOffset, $fieldLength)).TrimEnd([char]0).Trim()
    }

    [pscustomobject]@{
        Version     = (& $getField 0x10 32)
        ProjectName = (& $getField 0x30 32)
        BuildTime   = (& $getField 0x50 16)
        BuildDate   = (& $getField 0x60 16)
        IdfVersion  = (& $getField 0x70 32)
    }
}

function Get-VersionStrings {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][long]$Offset,
        [Parameter(Mandatory = $true)][long]$Length,
        [int]$MaxLength = 0x200000
    )

    $count = [int][Math]::Min($Length, [long]$MaxLength)
    $raw = Read-FlashRegion -Path $Path -Offset $Offset -Count $count
    if (-not $raw) { return $null }

    $text = [System.Text.Encoding]::ASCII.GetString($raw)

    $markers = @()
    foreach ($marker in @('EleksTubeHAX', 'EleksTube', 'IPSTube', 'MarvelTubes', 'PunkCyber')) {
        if ($text.Contains($marker)) { $markers += $marker }
    }

    $versions = @([regex]::Matches($text, '(?<![0-9.])(1\.[0-9]{1,2}\.[0-9]{1,2})(?![0-9])') |
        ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique)

    [pscustomobject]@{
        Markers  = $markers
        Versions = $versions
    }
}

function Get-OtaEntries {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [long]$Offset = 0xE000
    )

    $raw = Read-FlashRegion -Path $Path -Offset $Offset -Count 64
    if (-not $raw -or $raw.Length -lt 64) { return @() }

    $entries = @()
    for ($i = 0; $i -lt 2; $i++) {
        $p = $i * 32
        $entries += [pscustomobject]@{
            Index    = $i
            OtaSeq   = [BitConverter]::ToUInt32($raw, $p)
            SeqLabel = [BitConverter]::ToUInt32($raw, $p + 4)
            OtaState = [BitConverter]::ToUInt32($raw, $p + 8)
        }
    }
    return $entries
}

function New-BackupReport {
    param(
        [Parameter(Mandatory = $true)][string]$BinPath,
        [Parameter(Mandatory = $true)][hashtable]$Meta
    )

    $partitions = @(Get-PartitionTable -Path $BinPath)
    $appParts = @($partitions | Where-Object { $_.Type -eq 'app' })
    $otaPart = $partitions | Where-Object { $_.SubType -eq 'ota' } | Select-Object -First 1
    $otaOffset = 0xE000
    if ($otaPart) { $otaOffset = [long]$otaPart.Offset }
    $ota = @(Get-OtaEntries -Path $BinPath -Offset $otaOffset)

    $report = New-Object System.Collections.Generic.List[string]
    $report.Add('IPSTube / EleksTubeHAX - flash backup report')
    $report.Add('==============================================')
    $report.Add('')
    $report.Add(('Backup file      : {0}' -f $BinPath))
    $report.Add(('Created          : {0}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')))
    $report.Add(('Created on       : {0}' -f $env:COMPUTERNAME))
    $report.Add(('COM port         : {0} read at {1} baud' -f $Meta.Port, $Meta.Baud))
    $report.Add(('esptool          : {0}' -f $Meta.EsptoolVersion))
    $report.Add('')
    $report.Add('Hardware')
    $report.Add(('  chip           : {0}' -f $Meta.Chip))
    $report.Add(('  MAC            : {0}' -f $(if ($Meta.Mac) { $Meta.Mac } else { 'unknown' })))
    $report.Add(('  flash size     : {0} MB ({1} bytes)' -f $Meta.FlashMb, $Meta.FlashBytes))
    foreach ($line in $Meta.IdentLines) {
        if ($line -match 'Manufacturer|Device|Crystal|Features|Flash voltage') {
            $report.Add('  ' + $line.Trim())
        }
    }
    $report.Add('')
    $report.Add('File integrity')
    $report.Add(('  size           : {0} bytes' -f $Meta.Written))
    $report.Add(('  SHA256         : {0}' -f $Meta.Sha1))
    if ($Meta.Verified) {
        $report.Add(('  Verification   : MATCHED - verify_flash compared the clock with this dump'))
    }
    else {
        $report.Add('  Verification   : not yet - run backup-ipstube.ps1 -VerifyDump <file> after')
        $report.Add('                   a fresh download-mode entry of the clock')
    }
    $report.Add('')
    $report.Add('Partition table (offset 0x8000)')
    if ($partitions.Count -eq 0) { $report.Add('  (no valid partition table found at 0x8000)') }
    foreach ($p in $partitions) {
        $report.Add(('  {0,-12} {1,-5} {2,-10} 0x{3:X6}  size 0x{4:X6} ({5:n0} kB)' -f
                $p.Label, $p.Type, $p.SubType, $p.Offset, $p.Size, ($p.Size / 1KB)))
    }
    $report.Add('')
    $report.Add('Application slots')
    if ($appParts.Count -eq 0) { $report.Add('  (no app partition found)') }
    foreach ($p in $appParts) {
        $desc = Get-AppDescription -Path $BinPath -AppOffset ([long]$p.Offset)
        $ver = Get-VersionStrings -Path $BinPath -Offset ([long]$p.Offset) -Length ([long]$p.Size)
        $report.Add(('  {0} ({1}) at 0x{2:X6}' -f $p.Label, $p.SubType, $p.Offset))
        if ($desc) {
            $report.Add(('    project        : {0}' -f $desc.ProjectName))
            $report.Add(('    version        : {0}' -f $desc.Version))
            $report.Add(('    built          : {0} {1} (IDF {2})' -f $desc.BuildDate, $desc.BuildTime, $desc.IdfVersion))
        }
        else {
            $report.Add('    (no ESP-IDF app description - slot empty or not an ESP image)')
        }
        if ($ver -and $ver.Versions.Count -gt 0) {
            if ($ver.Markers -contains 'EleksTubeHAX') {
                $report.Add('    family         : EleksTubeHAX custom firmware')
            }
            elseif ($ver.Markers.Count -gt 0) {
                $report.Add('    family         : original factory firmware (no EleksTubeHAX marker)')
            }
            $report.Add(('    markers        : {0}' -f $(if ($ver.Markers.Count) { $ver.Markers -join ', ' } else { 'none' })))
            $report.Add(('    1.x.y strings  : {0}' -f ($ver.Versions -join ', ')))
        }
    }
    $report.Add('')
    $report.Add(('OTA data (offset 0x{0:X6})' -f $otaOffset))
    foreach ($e in $ota) {
        $report.Add(('  entry {0}       : ota_seq={1} seq_label={2} ota_state=0x{3:X8}' -f
                $e.Index, $e.OtaSeq, $e.SeqLabel, $e.OtaState))
    }
    $valid = @($ota | Where-Object { $_.OtaSeq -ne [uint32]::MaxValue })
    if ($valid.Count -gt 0 -and $appParts.Count -gt 0) {
        $active = $valid | Sort-Object -Property OtaSeq -Descending | Select-Object -First 1
        # ESP-IDF bootloader: ota_slot = (ota_seq - 1) % ota_app_count
        $slot = ([long]$active.OtaSeq - 1) % $appParts.Count
        $slotName = $appParts[$slot].Label
        $slotDesc = Get-AppDescription -Path $BinPath -AppOffset ([long]$appParts[$slot].Offset)
        $report.Add(('  boot slot      : {0} ((ota_seq {1} - 1) mod {2} app slots)' -f
                $slotName, $active.OtaSeq, $appParts.Count))
        if (-not $slotDesc) {
            $report.Add('                   WARNING: this slot holds no valid image - the bootloader')
            $report.Add('                   falls back to the first slot with a valid image')
        }
    }
    else {
        $report.Add('  boot slot      : no valid OTA entry - the bootloader uses the first app slot')
    }
    $report.Add('')
    $report.Add('Restore (only when really needed):')
    $report.Add(('  esptool --port {0} --baud {1} write_flash 0x0 "{2}"' -f
            $Meta.Port, $Meta.Baud, (Split-Path -Leaf $BinPath)))
    $report.Add('  This restores the complete original flash, including the clock faces in')
    $report.Add('  the filesystem partition and the stored WiFi configuration.')

    $infoPath = ($BinPath -replace '\.bin$', '') + '_info.txt'
    $shaPath = $BinPath + '.sha256'
    Set-Content -LiteralPath $infoPath -Value ($report -join [Environment]::NewLine) -Encoding UTF8
    Set-Content -LiteralPath $shaPath -Value ('{0} *{1}' -f $Meta.Sha1, (Split-Path -Leaf $BinPath)) -Encoding ASCII

    [pscustomobject]@{
        InfoPath = $infoPath
        ShaPath  = $shaPath
        Lines    = $report.ToArray()
    }
}

# --- verification mode: compare an existing dump with the clock ----------------
if ($VerifyDump) {
    if (-not (Test-Path -LiteralPath $VerifyDump)) { throw "Dump file not found: $VerifyDump" }
    $dumpPath = (Resolve-Path -LiteralPath $VerifyDump).Path
    $dumpSize = (Get-Item -LiteralPath $dumpPath).Length

    Write-Host ''
    Write-Host ("== Verification: clock vs {0} ==" -f [System.IO.Path]::GetFileName($dumpPath)) -ForegroundColor Cyan
    Write-Host ("    {0:n0} bytes, read-only verify_flash" -f $dumpSize)

    $deadline = (Get-Date).AddSeconds($ConnectTimeoutSec)
    $verify = $null
    $attempt = 0
    while ($true) {
        $attempt++
        $verify = Invoke-Esptool -Arguments @('--port', $Port, '--baud', "$Baud", '--before', 'no_reset',
            '--after', 'hard_reset', 'verify_flash', '0x0', $dumpPath)
        if ($verify.ExitCode -eq 0) { break }
        if ((Get-Date) -ge $deadline) { break }
        Write-Host ("    attempt {0} failed - waiting for the clock in download mode" -f $attempt) -ForegroundColor DarkYellow
        Start-Sleep -Seconds 3
    }

    $verify.Lines | ForEach-Object { Write-Host "    $_" }
    if ($verify.ExitCode -ne 0) {
        throw @"
Verification failed.

The clock must be in download mode for this: unplug the USB-C cable, hold the
clock button, plug the cable back in, keep the button held for about a second,
release it - then run the same command again.
"@
    }

    Write-Host ''
    Write-Host 'VERIFIED: the flash content of the clock matches the dump byte for byte.' -ForegroundColor Green

    $infoFile = ($dumpPath -replace '\.bin$', '') + '_info.txt'
    if (Test-Path -LiteralPath $infoFile) {
        $note = 'Verification     : MATCHED - verify_flash compared the clock with this dump ({0})' -f `
            (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
        Add-Content -LiteralPath $infoFile -Value $note -Encoding UTF8
        Write-Host ("Verification note appended to {0}" -f $infoFile)
    }
    return
}

# --- step 1: identify the clock -----------------------------------------------
# flash_id runs at the ROM baud rate on purpose: esptool connects at 115200 and a
# stub that was left at 921600 could not be reached again by the next command.
$identBaud = 115200

Write-Host ''
Write-Host "== Step 1/3: identify clock on $Port (read-only flash_id) ==" -ForegroundColor Cyan

$deadline = (Get-Date).AddSeconds($ConnectTimeoutSec)
$ident = $null
$attempt = 0
while ($true) {
    $attempt++
    # --after no_reset keeps the clock in download mode for the read below
    $probe = Invoke-Esptool -Arguments @('--port', $Port, '--baud', "$identBaud", '--before', $Before,
        '--after', 'no_reset', 'flash_id')
    if ($probe.ExitCode -eq 0 -and $probe.Text -match 'Detected flash size') { $ident = $probe; break }
    if ((Get-Date) -ge $deadline) { break }
    $reason = ($probe.Lines | Where-Object { $_ -match 'error|Failed|A fatal' } | Select-Object -Last 1)
    if (-not $reason) { $reason = ($probe.Lines | Select-Object -Last 1) }
    Write-Host ("    attempt {0} failed: {1}" -f $attempt, $reason) -ForegroundColor DarkYellow
    Start-Sleep -Seconds 3
}

if (-not $ident) {
    throw @"
Could not connect to the clock on $Port within $ConnectTimeoutSec seconds.

Put the clock into download mode and try again:
  1. unplug the USB-C cable,
  2. press and hold the clock button,
  3. plug the cable back in, keep the button held ~1 s, release.
Then run:  .\backup-ipstube.ps1 -Port $Port
"@
}

$ident.Lines | ForEach-Object { Write-Host "    $_" }


$chip = 'unknown'
$m = [regex]::Match($ident.Text, 'Chip is\s+([^\s(]+)')
if ($m.Success) { $chip = $m.Groups[1].Value }

$mac = $null
$m = [regex]::Match($ident.Text, 'MAC:\s*([0-9a-fA-F:]{17})')
if ($m.Success) { $mac = $m.Groups[1].Value.ToLowerInvariant() }

$flashMb = 0
$m = [regex]::Match($ident.Text, 'Detected flash size:\s*(\d+)\s*MB')
if ($m.Success) { $flashMb = [int]$m.Groups[1].Value }
if ($flashMb -le 0) { throw "Could not determine the flash size from the esptool output above." }

$flashBytes = [long]$flashMb * 1MB
$chipToken = ($chip -replace '[^A-Za-z0-9]+', '-').Trim('-')
$macToken = 'unknown-mac'
if ($mac) { $macToken = $mac.Replace(':', '') }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$baseName = 'flashbackup_{0}_{1}_{2}_full{3}MB' -f $chipToken, $macToken, $stamp, $flashMb
$binPath = Join-Path $OutDir ($baseName + '.bin')
$infoPath = Join-Path $OutDir ($baseName + '_info.txt')
$shaPath = Join-Path $OutDir ($baseName + '.bin.sha256')

Write-Host ''
Write-Host ("    chip        : {0}" -f $chip)
Write-Host ("    MAC         : {0}" -f $(if ($mac) { $mac } else { 'unknown' }))
Write-Host ("    flash size  : {0} MB ({1} bytes)" -f $flashMb, $flashBytes)
Write-Host ("    backup file : {0}" -f $binPath)

# --- step 2: read the whole flash ---------------------------------------------
Write-Host ''
Write-Host ("== Step 2/3: reading the complete flash ({0} MB at {1} baud) ==" -f $flashMb, $Baud) -ForegroundColor Cyan

$watch = [System.Diagnostics.Stopwatch]::StartNew()
$read = Invoke-Esptool -Arguments @('--port', $Port, '--baud', "$Baud", '--before', 'no_reset', '--after', 'hard_reset',
    'read_flash', '0x000000', 'ALL', $binPath)
$watch.Stop()

if ($read.ExitCode -ne 0) {
    $read.Lines | ForEach-Object { Write-Host "    $_" }
    throw @"
read_flash failed.

If the output above says "Failed to connect", the clock dropped out of download
mode: redo the button procedure and run the script again. If the transfer broke
off in the middle, retry with a slower link:  -Baud 460800  (or 115200).
"@
}
if (-not (Test-Path -LiteralPath $binPath)) { throw "read_flash reported success but '$binPath' does not exist." }

$written = (Get-Item -LiteralPath $binPath).Length
Write-Host ("    read {0:n0} bytes in {1:n0} s ({2:n1} kB/s)" -f $written, $watch.Elapsed.TotalSeconds,
    ($written / 1KB / [Math]::Max($watch.Elapsed.TotalSeconds, 0.001)))
if ($written -ne $flashBytes) {
    throw ("Read size mismatch: expected {0} bytes, got {1} bytes. Retry with -Baud 460800." -f $flashBytes, $written)
}

$sha1 = (Get-FileHash -LiteralPath $binPath -Algorithm SHA256).Hash
Write-Host ("    SHA256: {0}" -f $sha1)


# --- step 3: document what was backed up --------------------------------------
Write-Host ''
Write-Host "== Step 3/3: documenting chip, partitions and firmware versions ==" -ForegroundColor Cyan

$meta = @{
    Port           = $Port
    Baud           = $Baud
    Chip           = $chip
    Mac            = $mac
    FlashMb        = $flashMb
    FlashBytes     = $flashBytes
    Written        = $written
    Sha1           = $sha1
    Verified       = $false
    IdentLines     = $ident.Lines
    EsptoolVersion = ($ident.Lines | Select-Object -First 1)
}

$doc = New-BackupReport -BinPath $binPath -Meta $meta
$infoPath = $doc.InfoPath
$shaPath = $doc.ShaPath
$doc.Lines | ForEach-Object { Write-Host ('    ' + $_) }

Write-Host ''
Write-Host "BACKUP WRITTEN: $binPath" -ForegroundColor Green
Write-Host ("Report : {0}" -f $infoPath)
Write-Host ("SHA256 : {0}" -f $shaPath)
Write-Host ''
Write-Host 'Next step - verify the dump against the clock (recommended):'
Write-Host '  1. unplug the USB-C cable, hold the clock button, plug the cable back in,'
Write-Host '     keep the button held ~1 s and release it (display stays dark),'
Write-Host '  2. run:'
Write-Host ('     .\scripts\backup-ipstube.ps1 -Port {0} -VerifyDump "{1}"' -f $Port, $binPath)
Write-Host ''
Write-Host 'Then copy the .bin, the _info.txt and the .sha256 file somewhere safe.'
Write-Host 'Note: the dump contains your WiFi credentials from NVS - treat it as a secret.'



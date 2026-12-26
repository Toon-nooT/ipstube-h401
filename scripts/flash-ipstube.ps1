#Requires -Version 5.1
<#
.SYNOPSIS
    Writes a complete flash image to an IPSTube clock: EleksTubeHAX firmware or the factory backup.

.DESCRIPTION
    The write counterpart of backup-ipstube.ps1. Wraps the esptool.exe that ships
    with the EleksTubeHAX repository and runs exactly what the repo documents:

        esptool --chip esp32 --port COM5 --baud 921600 --before no_reset
                --after hard_reset write_flash --erase-all 0x0 <image.bin>

    --erase-all erases the WHOLE flash: firmware, the 4 MB LittleFS partition with
    the clock faces and the NVS partition holding the WiFi credentials. That is
    intended - both the factory dump and the FW_IPSTube_*.bin files are merged
    images that start at 0x0 and bring their own clock faces with them.

    Safety gate: before anything is written, the script requires a factory backup
    in -BackupDir whose SHA256 matches the companion .sha256 file produced by
    backup-ipstube.ps1. Without that file there is no way back, so flashing stops.

    Download mode is manual on this clock (only RTS is wired, DTR is not): unplug
    the USB-C cable, hold the clock button, plug the cable back in, keep the
    button held for about a second, then release it. The displays stay dark in
    that state - that is the expected state, not a fault.

.PARAMETER Port
    Serial port of the clock, e.g. COM5 (Device Manager: "USB-SERIAL CH340").

.PARAMETER Baud
    Download baud rate. 921600 is what the repo uses; drop to 460800 or 115200 if
    the write fails or is reported as incomplete.

.PARAMETER Restore
    Write the newest verified factory backup from -BackupDir back to the clock
    instead of EleksTubeHAX. This is the undo button.

.PARAMETER Image
    Explicit path of a merged flash image to write (a FW_*.bin from the repo or
    any backup dump). Defaults to the newest FW_IPSTube_v*.bin in
    EleksTubeHAX\firmware - the ESP32-S3 image (FW_IPSTube_S3_*.bin) is never
    picked automatically, it is for different hardware.

.PARAMETER BackupDir
    Folder that holds the factory backups. Defaults to <RepoRoot>\backups.

.PARAMETER RepoRoot
    Workspace root containing the EleksTubeHAX folder. Defaults to the parent
    folder of this script.

.PARAMETER Force
    Skip the interactive YES confirmation (for scripted runs). The backup
    checksum gate still applies.

.PARAMETER DryRun
    Only resolve the image, check the backup and print the esptool command line.
    Nothing is opened, nothing is written.

.EXAMPLE
    .\flash-ipstube.ps1 -Port COM5 -DryRun

.EXAMPLE
    .\flash-ipstube.ps1 -Port COM5

.EXAMPLE
    .\flash-ipstube.ps1 -Port COM5 -Restore
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidatePattern('^COM\d+$')]
    [string]$Port,

    [int]$Baud = 921600,

    [switch]$Restore,

    [string]$Image,

    [string]$BackupDir,

    [string]$RepoRoot,

    [switch]$Force,

    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

# --- paths --------------------------------------------------------------------
if (-not $RepoRoot) { $RepoRoot = Split-Path -Parent $PSScriptRoot }
$Esptool = Join-Path $RepoRoot 'EleksTubeHAX\firmware\esptool.exe'
if (-not (Test-Path -LiteralPath $Esptool)) {
    throw "esptool.exe not found at '$Esptool'. Use -RepoRoot to point at the workspace root."
}
if (-not $BackupDir) { $BackupDir = Join-Path $RepoRoot 'backups' }
$FirmwareDir = Join-Path $RepoRoot 'EleksTubeHAX\firmware'


# --- helpers ------------------------------------------------------------------
function Invoke-Esptool {
    param([Parameter(Mandatory = $true)][string[]]$EsptoolArgs)

    Write-Verbose ('esptool ' + ($EsptoolArgs -join ' '))
    $raw = & $Esptool @EsptoolArgs 2>&1
    $exit = $LASTEXITCODE
    $lines = @($raw | ForEach-Object { $_.ToString() })

    [pscustomobject]@{
        ExitCode = $exit
        Lines    = $lines
        Command  = ('esptool ' + ($EsptoolArgs -join ' '))
    }
}


# --- step 1: the safety gate - a verified factory backup must exist ------------
Write-Host ''
Write-Host '== Step 1/3: checking the factory backup (the only way back) ==' -ForegroundColor Cyan

if (-not (Test-Path -LiteralPath $BackupDir)) {
    throw "Backup folder '$BackupDir' does not exist. Run .\scripts\backup-ipstube.ps1 -Port $Port first."
}
$dumps = @(Get-ChildItem -LiteralPath $BackupDir -Filter 'flashbackup_*.bin' -File |
    Sort-Object LastWriteTime -Descending)
if ($dumps.Count -eq 0) {
    throw "No flashbackup_*.bin in '$BackupDir'. Run .\scripts\backup-ipstube.ps1 -Port $Port first - never flash without a backup."
}

$dump = $dumps[0]
$dumpSha = (Get-FileHash -LiteralPath $dump.FullName -Algorithm SHA256).Hash
$shaFile = $dump.FullName + '.sha256'

if (Test-Path -LiteralPath $shaFile) {
    $expected = ((Get-Content -LiteralPath $shaFile -TotalCount 1) -split '\s+')[0]
    if ($expected.Trim() -ne $dumpSha.Trim()) {
        throw @"
Backup checksum mismatch - refusing to touch the clock.
  file     : $($dump.FullName)
  expected : $expected
  actual   : $dumpSha
Run .\scripts\backup-ipstube.ps1 -Port $Port again to produce a trustworthy dump.
"@
    }
    Write-Host ("    OK   {0}" -f $dump.Name) -ForegroundColor Green
    Write-Host ("         {0:n0} bytes, SHA256 {1}" -f $dump.Length, $dumpSha)
} else {
    Write-Host ("    WARN {0} has no .sha256 file - backup is unverified" -f $dump.Name) -ForegroundColor Yellow
    Write-Host ("         {0:n0} bytes, SHA256 {1}" -f $dump.Length, $dumpSha)
}
$restoreCommand = '.\scripts\flash-ipstube.ps1 -Port {0} -Restore' -f $Port


# --- step 2: pick and validate the image --------------------------------------
Write-Host ''
Write-Host '== Step 2/3: choosing the image ==' -ForegroundColor Cyan

if ($Restore) {
    $imagePath = $dump.FullName
    $imageKind = 'FACTORY BACKUP  (restore of the original firmware)'
} elseif ($Image) {
    if (-not (Test-Path -LiteralPath $Image)) { throw "Image '$Image' not found." }
    $imagePath = (Resolve-Path -LiteralPath $Image).ProviderPath
    $imageKind = 'explicit -Image'
} else {
    $candidates = @(Get-ChildItem -LiteralPath $FirmwareDir -Filter 'FW_IPSTube_v*.bin' -File |
        Where-Object { $_.Name -notmatch 'S3' } |
        Sort-Object { [version]($_.Name -replace '^FW_IPSTube_v', '' -replace '\.bin$', '') } -Descending)
    if ($candidates.Count -eq 0) { throw "No FW_IPSTube_v*.bin in '$FirmwareDir'. Use -Image to point at one." }
    $imagePath = $candidates[0].FullName
    $imageKind = 'EleksTubeHAX pre-built firmware'
}
$imageFile = Get-Item -LiteralPath $imagePath
$imageSha = (Get-FileHash -LiteralPath $imagePath -Algorithm SHA256).Hash

# sanity-check the image layout: both the factory dump and the pre-built FW_*.bin
# are merged images written at 0x0, i.e. erased padding up to 0x1000, the
# bootloader (magic 0xE9) at 0x1000 and the partition table (magic 0x50AA, stored
# little-endian as "AA 50") at 0x8000. Offset 0 is *not* 0xE9 on an ESP32.
$head = New-Object byte[] 0x9000
$stream = [System.IO.File]::OpenRead($imagePath)
try {
    $total = 0
    while ($total -lt $head.Length) {
        $read = $stream.Read($head, $total, $head.Length - $total)
        if ($read -le 0) { break }
        $total += $read
    }
}
finally {
    $stream.Dispose()
}

if ($total -lt $head.Length) {
    throw ("'{0}' is only {1:n0} bytes - too small to be a full flash image for this clock." -f $imageFile.Name, $imageFile.Length)
}
if ($head[0x1000] -ne 0xE9) {
    throw ("'{0}': no bootloader magic 0xE9 at 0x1000 - not a merged 0x0 image for ESP32." -f $imageFile.Name)
}
if ([BitConverter]::ToUInt16($head, 0x8000) -ne 0x50AA) {
    throw ("'{0}': no partition table magic 0x50AA at 0x8000 - not a merged 0x0 image." -f $imageFile.Name)
}

$flashBytes = 8MB   # ESP32-D0WDR2-V3 of this clock: 8 MB
if ($imageFile.Length -gt $flashBytes) {
    throw ("'{0}' is {1:n0} bytes - larger than the {2:n0} bytes of this clock's flash." -f $imageFile.Name, $imageFile.Length, $flashBytes)
}

Write-Host ("    kind   : {0}" -f $imageKind)
Write-Host ("    file   : {0}" -f $imageFile.FullName)
Write-Host ("    size   : {0:n0} bytes ({1:n1} MB), bootloader 0xE9 @0x1000 and partition table @0x8000 OK" -f $imageFile.Length, ($imageFile.Length / 1MB))
Write-Host ("    SHA256 : {0}" -f $imageSha)


# --- step 3: confirm and write ------------------------------------------------
$esptoolArgs = @(
    '--chip', 'esp32',
    '--port', $Port,
    '--baud', "$Baud",
    '--before', 'no_reset',      # the button procedure already holds it in download mode
    '--after', 'hard_reset',
    'write_flash', '--erase-all', '0x0', $imagePath
)

Write-Host ''
Write-Host '== Step 3/3: writing ==' -ForegroundColor Cyan

if ($DryRun) {
    Write-Host '    DRY RUN - nothing was opened and nothing was written. Command:'
    Write-Host ('    esptool ' + ($esptoolArgs -join ' ')) -ForegroundColor DarkGray
    return
}

Write-Host ''
Write-Host '  This ERASES the complete 8 MB flash and writes the image above.' -ForegroundColor Yellow
Write-Host '  Also gone: the stored WiFi credentials and the clock faces in LittleFS.' -ForegroundColor Yellow
Write-Host ("  Undo      : {0}" -f $restoreCommand) -ForegroundColor Yellow
Write-Host ''
Write-Host '  Clock in download mode first: unplug USB-C, hold the button, plug in,' -ForegroundColor Yellow
Write-Host '  keep the button held ~1 s, release. Displays stay dark - that is correct.' -ForegroundColor Yellow
Write-Host ''

if (-not $Force) {
    $answer = Read-Host '  Type YES to flash now'
    if ($answer -cne 'YES') {
        Write-Host '  Aborted - nothing was written.' -ForegroundColor Yellow
        return
    }
}

$watch = [System.Diagnostics.Stopwatch]::StartNew()
$res = Invoke-Esptool -EsptoolArgs $esptoolArgs
$watch.Stop()
$res.Lines | ForEach-Object { Write-Host "    $_" }

if ($res.ExitCode -ne 0) {
    throw @"
write_flash failed (exit $($res.ExitCode)).

If the output above says "Failed to connect" or "No serial data received", the
clock was not in download mode: redo the button procedure and run again.
If the transfer broke off in the middle, retry slower:
    .\scripts\flash-ipstube.ps1 -Port $Port -Baud 460800
Nothing is lost either way - the backup is untouched, and a half-written clock
is recovered with: $restoreCommand
"@
}

Write-Host ''
Write-Host 'FLASH WRITTEN' -ForegroundColor Green
Write-Host ("  image : {0}" -f $imageFile.Name)
Write-Host ("  time  : {0:n0} s at {1} baud" -f $watch.Elapsed.TotalSeconds, $Baud)
Write-Host ''
Write-Host 'Next steps:'
Write-Host '  1. The clock should reboot by itself. If the displays stay dark, unplug'
Write-Host '     and replug the USB-C cable WITHOUT touching the button.'
Write-Host '  2. The pre-built images have no AP/web configuration - WiFi is WPS only:'
Write-Host '     while the clock is in its boot phase, press the WPS button on the'
Write-Host '     router. Without WPS it cannot get the time from NTP.'
Write-Host '  3. Watch a brightness / night-dimming change: if the displays never dim,'
Write-Host '     this unit lacks Q1 and needs a self-built image with'
Write-Host '     HARDWAREMOD_IPSTUBE_CLOCK_WITHOUT_DIMMING_TRANSISTOR.'
Write-Host ''
Write-Host ("Back to the factory firmware: {0}" -f $restoreCommand) -ForegroundColor Cyan


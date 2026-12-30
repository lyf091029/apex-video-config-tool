<#
.SYNOPSIS
    Locate and edit Apex Legends videoconfig.txt across drives safely.

.DESCRIPTION
    Windows "Saved Games" is a relocatable known folder: it may be on C:, D:, or any
    other drive. This script resolves its real location from the registry, discovers
    every Respawn\Apex\local\videoconfig.txt copy, and picks the active one by the
    timestamps of settings.cfg / psoCache.pso (files the game itself writes).
    It backs up the file before editing, handles the ReadOnly attribute, and prints
    every key that changed.

.EXAMPLE
    .\apex_videoconfig.ps1 -List
    .\apex_videoconfig.ps1 -Preset competitive -WhatIf
    .\apex_videoconfig.ps1 -Preset low -Width 1920 -Height 1080
    .\apex_videoconfig.ps1 -Set @{ 'setting.mat_antialias_mode' = '12'; 'setting.csm_enabled' = '0' }
    .\apex_videoconfig.ps1 -Preset high -All -ReadOnly
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [ValidateSet('low', 'balanced', 'high', 'competitive')]
    [string]$Preset = 'low',

    [int]$Width,
    [int]$Height,

    [hashtable]$Set = @{},

    [string]$Path,

    [switch]$All,
    [switch]$List,
    [switch]$ReadOnly,
    [switch]$NoBackup,
    [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# FOLDERID_SavedGames from Windows Known Folders
$SavedGamesGuid = '{4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}'
$RelativeTail = 'Respawn\Apex\local\videoconfig.txt'

$Presets = @{
    low = @{
        'setting.stream_memory'                 = '0'
        'setting.dynamic_streaming_budget'      = '1'
        'setting.mat_picmip'                    = '2'
        'setting.mat_forceaniso'                = '1'
        'setting.mat_mip_linear'                = '0'
        'setting.r_lod_switch_scale'            = '0.6'
        'setting.map_detail_level'              = '1'
        'setting.fadeDistScale'                 = '1.000000'
        'setting.cl_particle_fallback_base'     = '3'
        'setting.cl_particle_fallback_multiplier' = '2'
        'setting.particle_cpu_level'            = '0'
        'setting.cl_ragdoll_maxcount'           = '0'
        'setting.cl_ragdoll_self_collision'     = '1'
        'setting.cl_gib_allow'                  = '0'
        'setting.r_decals'                      = '0'
        'setting.r_createmodeldecals'           = '0'
        'setting.shadow_enable'                 = '0'
        'setting.shadow_maxdynamic'             = '0'
        'setting.shadow_depth_dimen_min'        = '0'
        'setting.shadow_depth_upres_factor_max' = '0'
        'setting.csm_enabled'                   = '1'
        'setting.csm_coverage'                  = '1'
        'setting.csm_cascade_res'               = '512'
        'setting.volumetric_lighting'           = '0'
        'setting.volumetric_fog'                = '0'
        'setting.ssao_quality'                  = '0'
        'setting.mat_antialias_mode'            = '0'
    }
    balanced = @{
        'setting.stream_memory'                 = '160000'
        'setting.dynamic_streaming_budget'      = '1'
        'setting.mat_picmip'                    = '1'
        'setting.mat_forceaniso'                = '4'
        'setting.mat_mip_linear'                = '0'
        'setting.r_lod_switch_scale'            = '0.75'
        'setting.map_detail_level'              = '1'
        'setting.fadeDistScale'                 = '1.000000'
        'setting.cl_particle_fallback_base'     = '3'
        'setting.cl_particle_fallback_multiplier' = '2'
        'setting.particle_cpu_level'            = '0'
        'setting.cl_ragdoll_maxcount'           = '0'
        'setting.cl_ragdoll_self_collision'     = '1'
        'setting.cl_gib_allow'                  = '0'
        'setting.r_decals'                      = '0'
        'setting.r_createmodeldecals'           = '0'
        'setting.shadow_enable'                 = '0'
        'setting.shadow_maxdynamic'             = '0'
        'setting.shadow_depth_dimen_min'        = '0'
        'setting.shadow_depth_upres_factor_max' = '0'
        'setting.csm_enabled'                   = '1'
        'setting.csm_coverage'                  = '1'
        'setting.csm_cascade_res'               = '512'
        'setting.volumetric_lighting'           = '0'
        'setting.volumetric_fog'                = '0'
        'setting.ssao_quality'                  = '0'
        'setting.mat_antialias_mode'            = '0'
    }
    competitive = @{
        'setting.stream_memory'                 = '3000000'
        'setting.dynamic_streaming_budget'      = '1'
        'setting.mat_picmip'                    = '1'
        'setting.mat_forceaniso'                = '4'
        'setting.mat_mip_linear'                = '0'
        'setting.r_lod_switch_scale'            = '0.75'
        'setting.map_detail_level'              = '1'
        'setting.fadeDistScale'                 = '1.000000'
        'setting.cl_particle_fallback_base'     = '3'
        'setting.cl_particle_fallback_multiplier' = '2'
        'setting.particle_cpu_level'            = '0'
        'setting.cl_ragdoll_maxcount'           = '0'
        'setting.cl_ragdoll_self_collision'     = '0'
        'setting.cl_gib_allow'                  = '0'
        'setting.r_decals'                      = '0'
        'setting.r_createmodeldecals'           = '0'
        'setting.shadow_enable'                 = '0'
        'setting.shadow_maxdynamic'             = '0'
        'setting.shadow_depth_dimen_min'        = '0'
        'setting.shadow_depth_upres_factor_max' = '0'
        'setting.csm_enabled'                   = '0'
        'setting.csm_coverage'                  = '0'
        'setting.csm_cascade_res'               = '512'
        'setting.volumetric_lighting'           = '0'
        'setting.volumetric_fog'                = '0'
        'setting.ssao_quality'                  = '0'
        'setting.mat_antialias_mode'            = '0'
    }
    high = @{
        'setting.stream_memory'                 = '3000000'
        'setting.dynamic_streaming_budget'      = '1'
        'setting.mat_picmip'                    = '0'
        'setting.mat_forceaniso'                = '16'
        'setting.mat_mip_linear'                = '1'
        'setting.r_lod_switch_scale'            = '2'
        'setting.map_detail_level'              = '2'
        'setting.fadeDistScale'                 = '1.000000'
        'setting.cl_particle_fallback_base'     = '0'
        'setting.cl_particle_fallback_multiplier' = '1'
        'setting.particle_cpu_level'            = '2'
        'setting.cl_ragdoll_maxcount'           = '8'
        'setting.cl_ragdoll_self_collision'     = '1'
        'setting.cl_gib_allow'                  = '1'
        'setting.r_decals'                      = '256'
        'setting.r_createmodeldecals'           = '1'
        'setting.shadow_enable'                 = '1'
        'setting.shadow_maxdynamic'             = '4'
        'setting.shadow_depth_dimen_min'        = '512'
        'setting.shadow_depth_upres_factor_max' = '3'
        'setting.csm_enabled'                   = '1'
        'setting.csm_coverage'                  = '2'
        'setting.csm_cascade_res'               = '1024'
        'setting.volumetric_lighting'           = '1'
        'setting.volumetric_fog'                = '0'
        'setting.ssao_quality'                  = '4'
        'setting.mat_antialias_mode'            = '12'
    }
}

function Get-SavedGamesFolders {
    $result = [ordered]@{}
    $regKeys = @(
        'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders',
        'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders'
    )
    foreach ($key in $regKeys) {
        if (Test-Path -LiteralPath $key) {
            $props = Get-ItemProperty -LiteralPath $key
            foreach ($name in @($SavedGamesGuid, 'Saved Games')) {
                $prop = $props.PSObject.Properties[$name]
                $val = if ($prop) { $prop.Value } else { $null }
                if ($val) {
                    $expanded = [Environment]::ExpandEnvironmentVariables([string]$val)
                    if ($expanded -and -not $result.Contains($expanded)) {
                        $result[$expanded] = $key
                    }
                }
            }
        }
    }
    $fallback = Join-Path $env:USERPROFILE 'Saved Games'
    if (-not $result.Contains($fallback)) { $result[$fallback] = 'Default profile path' }
    return $result
}

function Get-CandidateConfigs {
    $found = [System.Collections.Generic.List[string]]::new()
    $roots = [System.Collections.Generic.List[string]]::new()

    foreach ($sg in (Get-SavedGamesFolders).Keys) { $roots.Add($sg) }

    foreach ($drive in (Get-PSDrive -PSProvider FileSystem | Where-Object { $_.Root -match '^[A-Z]:\\$' })) {
        foreach ($name in @('SavedGames', 'Saved Games', 'Games', 'SteamLibrary')) {
            $roots.Add((Join-Path $drive.Root $name))
        }
    }

    foreach ($root in ($roots | Select-Object -Unique)) {
        if (-not (Test-Path -LiteralPath $root -PathType Container)) { continue }
        $direct = Join-Path $root $RelativeTail
        if (Test-Path -LiteralPath $direct -PathType Leaf) {
            $found.Add((Resolve-Path -LiteralPath $direct).Path)
        }
        foreach ($child in (Get-ChildItem -LiteralPath $root -Directory -ErrorAction SilentlyContinue)) {
            $nested = Join-Path $child.FullName $RelativeTail
            if (Test-Path -LiteralPath $nested -PathType Leaf) {
                $found.Add((Resolve-Path -LiteralPath $nested).Path)
            }
        }
    }

    return @($found | Select-Object -Unique)
}

function Get-ActivityStamp([string]$ConfigPath) {
    $dir = Split-Path -Parent $ConfigPath
    $stamps = @()
    foreach ($name in @('settings.cfg', 'psoCache.pso')) {
        $item = Get-Item -LiteralPath (Join-Path $dir $name) -ErrorAction SilentlyContinue
        if ($item) { $stamps += $item.LastWriteTimeUtc }
    }
    if ($stamps.Count -gt 0) { return ($stamps | Measure-Object -Maximum).Maximum }
    return (Get-Item -LiteralPath $ConfigPath).LastWriteTimeUtc
}

function Get-ConfigReport([string]$ConfigPath) {
    $dir = Split-Path -Parent $ConfigPath
    $cfg = Get-Item -LiteralPath $ConfigPath -Force
    $settings = Get-Item -LiteralPath (Join-Path $dir 'settings.cfg') -ErrorAction SilentlyContinue
    [pscustomobject]@{
        Drive            = $ConfigPath.Substring(0, 2)
        Path             = $ConfigPath
        VideoConfigTime  = $cfg.LastWriteTime
        SettingsCfgTime  = if ($settings) { $settings.LastWriteTime } else { $null }
        ActivityStampUtc = Get-ActivityStamp $ConfigPath
        ReadOnly         = ($cfg.Attributes -band [System.IO.FileAttributes]::ReadOnly) -ne 0
    }
}

function Set-VideoConfigValues([string]$ConfigPath, [hashtable]$Values) {
    $item = Get-Item -LiteralPath $ConfigPath -Force
    $wasReadOnly = ($item.Attributes -band [System.IO.FileAttributes]::ReadOnly) -ne 0
    $original = [System.IO.File]::ReadAllLines($ConfigPath, [System.Text.Encoding]::UTF8)

    $output = [System.Collections.Generic.List[string]]::new()
    $changes = [System.Collections.Generic.List[string]]::new()
    $seen = @{}
    $closeIndex = -1

    foreach ($line in $original) {
        if ($closeIndex -lt 0 -and $line -match '^\s*\}\s*$') { $closeIndex = $output.Count }
        if ($line -match '^(\s*)"(setting\.[^"]+)"(\s+)"([^"]*)"(\s*)$') {
            $key = $Matches[2]
            if ($Values.ContainsKey($key) -and -not $seen.ContainsKey($key)) {
                $seen[$key] = $true
                $oldVal = $Matches[4]
                $newVal = [string]$Values[$key]
                if ($oldVal -ne $newVal) {
                    $output.Add(($Matches[1] + '"' + $key + '"' + $Matches[3] + '"' + $newVal + '"' + $Matches[5]))
                    $changes.Add(('  {0}: {1} -> {2}' -f $key, $oldVal, $newVal))
                    continue
                }
                $output.Add($line)
                continue
            }
        }
        $output.Add($line)
    }

    $missing = @($Values.Keys | Where-Object { -not $seen.ContainsKey($_) } | Sort-Object)
    if ($missing.Count -gt 0) {
        if ($closeIndex -lt 0) { throw "Cannot find closing brace in $ConfigPath" }
        $insert = [System.Collections.Generic.List[string]]::new()
        foreach ($key in $missing) {
            $insert.Add(('        "{0}" "{1}"' -f $key, [string]$Values[$key]))
            $changes.Add(('  + {0} = {1}' -f $key, $Values[$key]))
        }
        $output.InsertRange($closeIndex, $insert)
    }

    Write-Host "`nTarget: $ConfigPath"
    if ($changes.Count -eq 0) {
        Write-Host '  No changes needed (already matches requested values).'
        return
    }
    Write-Host ("  {0} setting(s) to change:" -f $changes.Count)
    $changes | ForEach-Object { Write-Host $_ }

    if ($PSCmdlet.ShouldProcess($ConfigPath, 'Apply graphics settings')) {
        if (-not $NoBackup) {
            $stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
            $backup = "$ConfigPath.bak_$stamp"
            Copy-Item -LiteralPath $ConfigPath -Destination $backup -Force
            Write-Host "  Backup: $backup"
        }
        if ($wasReadOnly) {
            $item.Attributes = $item.Attributes -band (-bnot [System.IO.FileAttributes]::ReadOnly)
        }
        [System.IO.File]::WriteAllLines($ConfigPath, $output, (New-Object System.Text.UTF8Encoding($false)))
        if ($wasReadOnly -or $ReadOnly) {
            $fresh = Get-Item -LiteralPath $ConfigPath -Force
            $fresh.Attributes = $fresh.Attributes -bor [System.IO.FileAttributes]::ReadOnly
        }
        Write-Host '  Done.'
    }
}

# --- Main ---
if ($Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Config not found: $Path" }
    $candidates = @((Resolve-Path -LiteralPath $Path).Path)
} else {
    $candidates = Get-CandidateConfigs
}

if ($candidates.Count -eq 0) {
    throw 'No videoconfig.txt found. Start Apex Legends once to generate it, or pass -Path.'
}

$reports = @($candidates | ForEach-Object { Get-ConfigReport $_ } | Sort-Object ActivityStampUtc -Descending)

Write-Host '=== Saved Games known folder(s) from registry ==='
(Get-SavedGamesFolders).GetEnumerator() | ForEach-Object { Write-Host ("  {0}   [{1}]" -f $_.Key, $_.Value) }

Write-Host "`n=== Discovered videoconfig.txt ($($reports.Count)) ==="
for ($i = 0; $i -lt $reports.Count; $i++) {
    $r = $reports[$i]
    $flags = @()
    if ($r.ReadOnly) { $flags += 'ReadOnly' }
    if ($i -eq 0) { $flags += 'ACTIVE (newest game activity)' }
    $cfgTime = if ($r.SettingsCfgTime) { $r.SettingsCfgTime.ToString('yyyy-MM-dd HH:mm:ss') } else { 'none' }
    Write-Host ("  [{0}] {1}" -f ($i + 1), $r.Path)
    Write-Host ("       videoconfig: {0} | settings.cfg: {1} | {2}" -f `
        $r.VideoConfigTime.ToString('yyyy-MM-dd HH:mm:ss'), $cfgTime, ($flags -join ', '))
}

if ($List) { return }

$targets = if ($All) { $reports } else { @($reports[0]) }
if (-not $All -and $reports.Count -gt 1) {
    Write-Host ("Active copy selected by newest game activity: {0}" -f $targets[0].Path)
}

$values = @{}
if ($PSBoundParameters.ContainsKey('Preset') -or $Set.Count -eq 0) {
    $Presets[$Preset].GetEnumerator() | ForEach-Object { $values[$_.Key] = $_.Value }
    Write-Host "`nPreset: $Preset"
} else {
    Write-Host "`nMode: custom keys only (-Set)"
}

foreach ($k in $Set.Keys) {
    $key = if ([string]$k -like 'setting.*') { [string]$k } else { 'setting.' + [string]$k }
    $values[$key] = [string]$Set[$k]
}
if ($PSBoundParameters.ContainsKey('Width')) {
    $values['setting.defaultres'] = [string]$Width
    $values['setting.last_display_width'] = [string]$Width
}
if ($PSBoundParameters.ContainsKey('Height')) {
    $values['setting.defaultresheight'] = [string]$Height
    $values['setting.last_display_height'] = [string]$Height
}

if (Get-Process -Name 'r5apex' -ErrorAction SilentlyContinue) {
    if (-not $Force) {
        Write-Warning 'Apex Legends (r5apex.exe) is running. Close the game first or rerun with -Force; the game may overwrite your edits on exit.'
        return
    }
    Write-Warning 'Apex Legends is running (-Force used). Changes may be overwritten when the game exits.'
}

foreach ($r in $targets) {
    Set-VideoConfigValues -ConfigPath $r.Path -Values $values
}

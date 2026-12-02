param(
    [Parameter(Mandatory)]
    [ValidateSet('Unpack', 'Pack', 'Install')]
    [string]$Action
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$project = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '..')).FullName
$divine = Join-Path $project 'resource\ExportTool-v1.20.4\Packed\Tools\Divine.exe'

function Invoke-Divine([string[]]$Arguments) {
    if (!(Test-Path -LiteralPath $divine -PathType Leaf)) {
        throw "Divine.exe not found at $divine"
    }
    & $divine -g dos2de @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Divine failed (exit $LASTEXITCODE). Check the output above and the .NET 8 x64 runtime."
    }
}

function Select-Item([object[]]$Items, [string]$Prompt) {
    if ($Items.Count -eq 0) { throw "No items available. $Prompt" }
    if ($Items.Count -eq 1) { return $Items[0] }

    for ($index = 0; $index -lt $Items.Count; $index++) {
        Write-Host ('{0}. {1}' -f ($index + 1), $Items[$index].FullName)
    }
    $choice = Read-Host "$Prompt [1]"
    if ($choice -eq '') { return $Items[0] }
    $number = 0
    if (![int]::TryParse($choice, [ref]$number) -or $number -lt 1 -or $number -gt $Items.Count) {
        throw 'Invalid selection.'
    }
    return $Items[$number - 1]
}

function Move-ProjectFolder([string]$Source, [string]$Destination) {
    $sourceFolder = Get-Item -LiteralPath $Source
    $targetParent = Get-Item -LiteralPath (Split-Path -Parent $Destination)
    $targetPath = Join-Path $targetParent.FullName (Split-Path -Leaf $Destination)
    $projectPrefix = $project.TrimEnd('\') + '\'
    if (!$sourceFolder.PSIsContainer -or
        !$sourceFolder.FullName.StartsWith($projectPrefix, [StringComparison]::OrdinalIgnoreCase) -or
        !$targetPath.StartsWith($projectPrefix, [StringComparison]::OrdinalIgnoreCase) -or
        ($sourceFolder.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        ($targetParent.Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        (Test-Path -LiteralPath $targetPath)) {
        throw "Cannot safely move $Source to $Destination"
    }
    Move-Item -LiteralPath $sourceFolder.FullName -Destination $targetPath
}

function Unpack-EE {
    $resource = Join-Path $project 'resource\EE Origins Beta'
    $packages = @(Get-ChildItem -LiteralPath $resource -File -Filter '*.pak' | Sort-Object Name)
    if ($packages.Count -eq 0) { throw "No .pak files found in $resource" }
    $unpacked = Get-Item -LiteralPath (Join-Path $project 'unpacked')
    if ($unpacked.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Use the unpacked directory inside this project.'
    }

    foreach ($package in $packages) {
        $destination = Join-Path $unpacked.FullName $package.BaseName
        $exists = Test-Path -LiteralPath $destination
        if ($exists -and (Read-Host "Refresh $($package.BaseName) and keep a backup? [y/N]") -ne 'y') {
            Write-Host "Using existing extraction at $destination"
            continue
        }

        $nonce = [guid]::NewGuid().ToString('N')
        $staging = Join-Path $unpacked.FullName ".$($package.BaseName).$nonce.pending"
        $backup = $null
        try {
            Invoke-Divine -Arguments @('-a', 'extract-package', '-s', $package.FullName, '-d', $staging)
            if (!(Test-Path -LiteralPath (Join-Path $staging 'Mods') -PathType Container)) {
                throw "Extracted package missing Mods directory at $staging"
            }
            if ($exists) {
                $backups = Join-Path $unpacked.FullName '.backups'
                New-Item -ItemType Directory -Path $backups -Force | Out-Null
                $backupPath = Join-Path $backups "$($package.BaseName)_$nonce"
                Move-ProjectFolder $destination $backupPath
                $backup = $backupPath
            }
            Move-ProjectFolder $staging $destination
        } catch {
            if ($backup -and !(Test-Path -LiteralPath $destination)) { Move-ProjectFolder $backup $destination }
            throw
        } finally {
            if (Test-Path -LiteralPath $staging) {
                $pending = Get-Item -LiteralPath $staging -Force
                $resolved = (Resolve-Path -LiteralPath $staging).ProviderPath
                if ($resolved -eq $staging -and (Split-Path -Parent $resolved) -eq $unpacked.FullName -and
                    !($pending.Attributes -band [IO.FileAttributes]::ReparsePoint) -and
                    !(Get-ChildItem -LiteralPath $resolved -Recurse -Force -Attributes ReparsePoint)) {
                    Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction Continue
                } else {
                    Write-Warning "Could not safely clean temporary extraction at $staging"
                }
            }
        }
        Write-Host "Unpacked $destination"
        if ($backup) { Write-Host "Previous extraction saved to $backup" }
    }
}

function Pack-Mod {
    $mods = @(Get-ChildItem -LiteralPath (Join-Path $project 'modding') -Directory | Where-Object {
        Test-Path -LiteralPath (Join-Path $_.FullName 'Mods') -PathType Container
    } | Sort-Object Name)
    $mod = Select-Item -Items $mods -Prompt 'Choose a mod to pack'
    $modules = @(Get-ChildItem -LiteralPath (Join-Path $mod.FullName 'Mods') -Directory)
    if ($modules.Count -ne 1) { throw 'The selected mod must contain one module directory under Mods.' }
    $module = $modules[0]

    [xml]$meta = Get-Content -LiteralPath (Join-Path $module.FullName 'meta.lsx') -Raw -Encoding UTF8
    $info = $meta.SelectSingleNode('//node[@id="ModuleInfo"]')
    if ($null -eq $info) { throw 'meta.lsx is missing ModuleInfo.' }
    $nameField = $info.SelectSingleNode('attribute[@id="Name"]/@value')
    $versionField = $info.SelectSingleNode('attribute[@id="Version"]/@value')
    if ($null -eq $nameField -or $null -eq $versionField) { throw 'ModuleInfo needs Name and Version.' }
    $name = $nameField.Value -replace '[<>:"/\\|?*\x00-\x1f]', '_'
    $version32 = [int64]$versionField.Value
    $version = @(($version32 -shr 28) -band 15
                 ($version32 -shr 24) -band 15
                 ($version32 -shr 16) -band 255
                 $version32 -band 65535) -join '.'
    $timestamp = Get-Date -Format 'yyyy-MM-dd_HH-mm-ss-fff'
    $build = Join-Path (Join-Path $project 'result') "${name}_${version}_${timestamp}"
    New-Item -ItemType Directory -Path $build | Out-Null
    $staging = Join-Path $build ($module.Name + '.pending.pak')
    $package = Join-Path $build ($module.Name + '.pak')

    try {
        Invoke-Divine -Arguments @('-a', 'create-package', '-s', $mod.FullName, '-d', $staging)
        if (!(Test-Path -LiteralPath $staging -PathType Leaf)) { throw 'Divine did not create the package.' }
        Invoke-Divine -Arguments @('-a', 'list-package', '-s', $staging)
        [IO.File]::Move($staging, $package)
    } finally {
        if (Test-Path -LiteralPath $staging -PathType Leaf) {
            Remove-Item -LiteralPath $staging -Force -ErrorAction Continue
        }
        if (!(Get-ChildItem -LiteralPath $build -Force)) { [IO.Directory]::Delete($build) }
    }
    Write-Host "Packed $package"
}

function Install-Mod {
    $packages = @(Get-ChildItem -LiteralPath (Join-Path $project 'result') -Recurse -File -Filter '*.pak' |
        Where-Object { $_.Name -notlike '*.pending.pak' } | Sort-Object LastWriteTime -Descending)
    $package = Select-Item -Items $packages -Prompt 'Choose a package to install (newest first)'
    $documents = [Environment]::GetFolderPath('MyDocuments')
    if (!$documents) { throw 'Windows Documents folder could not be found.' }
    $gameMods = Join-Path $documents 'Larian Studios\Divinity Original Sin 2 Definitive Edition\Mods'
    $target = Join-Path $gameMods $package.Name
    $exists = Test-Path -LiteralPath $target
    if ($exists -and (Read-Host "Replace $target and keep a backup? [y/N]") -ne 'y') {
        Write-Host 'Installation skipped.'
        return
    }

    New-Item -ItemType Directory -Path $gameMods -Force | Out-Null
    $nonce = [guid]::NewGuid().ToString('N')
    $staging = Join-Path $gameMods ".$($package.Name).$nonce.pending"
    $backup = $null
    try {
        Copy-Item -LiteralPath $package.FullName -Destination $staging
        if ($exists) {
            $backupPath = "$target.$nonce.bak"
            [IO.File]::Move($target, $backupPath)
            $backup = $backupPath
        }
        [IO.File]::Move($staging, $target)
    } catch {
        if ($backup -and !(Test-Path -LiteralPath $target)) { [IO.File]::Move($backup, $target) }
        throw
    } finally {
        if (Test-Path -LiteralPath $staging -PathType Leaf) {
            Remove-Item -LiteralPath $staging -Force -ErrorAction Continue
        }
    }
    if ($backup) { Write-Host "Previous package saved to $backup" }
    Write-Host "Installed $target"
}

switch ($Action) {
    'Unpack' { Unpack-EE }
    'Pack' { Pack-Mod }
    'Install' { Install-Mod }
}

# Install the Windows x64 release of keditor for the current user.
& {
    $ErrorActionPreference = 'Stop'
    $version = 'v0.2.1'
    $archive = 'ke-windows-x86_64.zip'
    $base = "https://github.com/klassic/keditor/releases/download/$version"
    if (-not [Environment]::Is64BitOperatingSystem) { throw 'keditor needs 64-bit Windows.' }
    $root = if ($env:KEDITOR_PREFIX) { $env:KEDITOR_PREFIX } else { Join-Path $env:LOCALAPPDATA 'Programs' }
    $store = Join-Path ([IO.Path]::GetFullPath($root)) 'keditor'
    $dest = Join-Path $store $version
    $tmp = Join-Path $store ('.install.' + [Guid]::NewGuid().ToString('N'))
    [void][IO.Directory]::CreateDirectory($tmp)

    function Get-KeditorAsset([string]$Name) {
        $to = Join-Path $tmp $Name
        if ($env:KEDITOR_DIST_DIR) {
            Copy-Item -LiteralPath (Join-Path $env:KEDITOR_DIST_DIR $Name) -Destination $to
        } else {
            Invoke-WebRequest -UseBasicParsing -Uri "$base/$Name" -OutFile $to
        }
    }

    try {
        Get-KeditorAsset 'SHA256SUMS'
        $checksums = Get-Content -LiteralPath (Join-Path $tmp 'SHA256SUMS') -Raw
        $pattern = '(?m)^([A-Fa-f0-9]{64})\s+' + [regex]::Escape($archive) + '\s*$'
        if ($checksums -notmatch $pattern) { throw "Missing checksum for $archive" }
        $expected = $Matches[1]
        if (Test-Path -LiteralPath $dest) {
            $stamp = Join-Path $dest '.sha256'
            if (-not (Test-Path -LiteralPath $stamp) -or (Get-Content -LiteralPath $stamp -Raw).Trim() -ne $expected) {
                throw "Already exists with different contents: $dest"
            }
        } else {
            Get-KeditorAsset $archive
            $zip = Join-Path $tmp $archive
            if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $expected) {
                throw "SHA-256 mismatch for $archive"
            }
            Expand-Archive -LiteralPath $zip -DestinationPath $tmp
            $stage = Join-Path $tmp 'ke'
            foreach ($name in 'ke.exe', 'gke.exe', 'plugins\json\run.exe') {
                if (-not (Test-Path -LiteralPath (Join-Path $stage $name) -PathType Leaf)) { throw "Missing $name" }
            }
            Set-Content -LiteralPath (Join-Path $stage '.sha256') -Value $expected -Encoding ASCII
            [IO.Directory]::Move($stage, $dest)
        }
        foreach ($name in 'ke.exe', 'gke.exe') {
            if (-not (Test-Path -LiteralPath (Join-Path $dest $name) -PathType Leaf)) { throw "Incomplete installation in $dest" }
        }
        if ($env:KEDITOR_NO_PATH -ne '1') {
            $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
            if (($userPath -split ';') -notcontains $dest) {
                [Environment]::SetEnvironmentVariable('Path', "$dest;$userPath", 'User')
            }
            [Environment]::SetEnvironmentVariable('KEDITOR_HOME', $dest, 'User')
        }
        $env:KEDITOR_HOME = $dest
        if (($env:Path -split ';') -notcontains $dest) { $env:Path = "$dest;$env:Path" }
        Write-Host "Installed keditor $version in $dest"
        Write-Host 'Try ke notes.txt or gke notes.txt'
    } finally {
        if ([IO.Path]::GetDirectoryName([IO.Path]::GetFullPath($tmp)) -eq [IO.Path]::GetFullPath($store) -and
            [IO.Path]::GetFileName($tmp) -match '^\.install\.[0-9a-f]{32}$' -and (Test-Path -LiteralPath $tmp)) {
            Remove-Item -LiteralPath $tmp -Recurse -Force
        }
    }
}

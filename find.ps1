function Find-LargeItemsInUserProfile {
    param (
        [string]$AdminUserName = "admin",
        [double]$MinSizeGB = 1
    )

    $UserProfilePath = "C:\Users\$AdminUserName"
    $MinSizeInBytes = $MinSizeGB * 1GB

    if (-not (Test-Path -Path $UserProfilePath -PathType Container)) {
        Write-Error "Ścieżka profilu użytkownika '$UserProfilePath' nie istnieje lub nie jest dostępna. Sprawdź nazwę użytkownika i uprawnienia."
        return
    }

    Write-Output "Rozpoczynanie skanowania profilu użytkownika '$AdminUserName' pod kątem elementów > $($MinSizeGB) GB. Czas startu: $(Get-Date)"
    Write-Output "Docelowa ścieżka: $UserProfilePath`n"
    Write-Output "--- Skanowanie folderów ---"
    
    try {
        $allFolders = Get-ChildItem -Path $UserProfilePath -Directory -Recurse -Force -ErrorAction SilentlyContinue

        foreach ($folder in $allFolders) {
            $folderSize = (Get-ChildItem -Path $folder.FullName -File -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
            
            if ($folderSize -ge $MinSizeInBytes) {
                $folderSizeGB = $folderSize / 1GB
                Write-Output "FOLDER: $($folder.FullName) - Rozmiar: $($folderSizeGB.ToString('N2')) GB"
            }
        }
    }
    catch {
        Write-Error "Wystąpił błąd podczas skanowania folderów: $($_.Exception.Message)"
    }

    Write-Output "`n--- Skanowanie pojedynczych plików ---"
    try {
        $allFiles = Get-ChildItem -Path $UserProfilePath -File -Recurse -Force -ErrorAction SilentlyContinue

        foreach ($file in $allFiles) {
            if ($file.Length -ge $MinSizeInBytes) {
                $fileSizeGB = $file.Length / 1GB
                Write-Output "PLIK:   $($file.FullName) - Rozmiar: $($fileSizeGB.ToString('N2')) GB"
            }
        }
    }
    catch {
        Write-Error "Wystąpił błąd podczas skanowania plików: $($_.Exception.Message)"
    }

    Write-Output "`nSkanowanie zakończone. Czas zakończenia: $(Get-Date)"
}


$TargetUserName = "admin"

$MinimumSizeGB = 1


$ReportFolderPath = "C:\Temp" 

if (-not (Test-Path -Path $ReportFolderPath -PathType Container)) {
    New-Item -Path $ReportFolderPath -ItemType Directory -Force | Out-Null
}

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$OutputFileName = "LargeItemsReport_${TargetUserName}_${MinimumSizeGB}GB_${Timestamp}.txt"
$OutputFilePath = Join-Path -Path $ReportFolderPath -ChildPath $OutputFileName

Find-LargeItemsInUserProfile -AdminUserName $TargetUserName -MinSizeGB $MinimumSizeGB | Out-File -FilePath $OutputFilePath -Encoding UTF8

Write-Host "Skanowanie zakonczone. Raport zostal zapisany pod adresem: $OutputFilePath"
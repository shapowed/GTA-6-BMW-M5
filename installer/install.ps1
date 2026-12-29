# Puts the car into the folder of VODKA, VODKA Continued or Darner. Game files are only read, never changed.
# Tables and shop parts that belong to the game are not in this download: they are read from your own game and only our changes are added.
param([string]$Vodka,[string]$Game,[switch]$Remove,[switch]$Quiet,[switch]$Test)
$ErrorActionPreference='Stop'
$here=$PSScriptRoot; $files=Join-Path (Split-Path $here) 'files'
$car=Get-Content (Join-Path $here 'car.json') -Raw | ConvertFrom-Json
function Stop-Here($t){Write-Host ''; Write-Host "STOPPED: $t" -ForegroundColor Red; exit 1}
trap {Write-Host ''; Write-Host "STOPPED: $_" -ForegroundColor Red; exit 1}
function Get-Sha($p){if(Test-Path -LiteralPath $p -PathType Leaf){(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()}else{''}}
function Get-BytesSha([byte[]]$b){$s=[Security.Cryptography.SHA256]::Create(); ([BitConverter]::ToString($s.ComputeHash($b)) -replace '-','').ToLower()}
function Select-Folder($t){if($Quiet){return ''}; Add-Type -AssemblyName System.Windows.Forms; $d=New-Object Windows.Forms.FolderBrowserDialog; $d.Description=$t; if($d.ShowDialog() -eq 'OK'){$d.SelectedPath}else{''}}

# 1. the VODKA or Darner folder
$places=@($env:VISE_GAME_DIR,$env:DARNER_GAME_DIR); foreach($d in (Get-PSDrive -PSProvider FileSystem).Root){foreach($s in 'Games\Grand Theft Auto VI','Grand Theft Auto VI','XboxGames\Grand Theft Auto VI','GTA VI','Games\GTA VI','GTA6','Games\GTA6','Darner','Games\Darner'){$places+="$d$s\game";$places+="$d$s\Content";$places+="$d$s"}}
$places=@($places | Where-Object {$_} | Select-Object -Unique)
function Test-Darner($p){$p -and (Split-Path $p -Leaf) -ne 'native' -and (Test-Path (Join-Path $p 'darner.exe'))}
if(-not $Vodka){
  $found=@('VODKA-Continued','VODKA' | ForEach-Object {Join-Path $env:LOCALAPPDATA $_} | Where-Object {Test-Path (Join-Path $_ 'mods')})
  $found+=@($places+@('Darner','Programs\Darner' | ForEach-Object {Join-Path $env:LOCALAPPDATA $_}) | Where-Object {Test-Darner $_})
  if($found.Count -eq 1){$Vodka=$found[0]}
  elseif($found.Count -gt 1 -and -not $Quiet){
    Write-Host 'Which one do you play with?'; for($i=0;$i -lt $found.Count;$i++){Write-Host "  $($i+1). $($found[$i])"}
    $n=Read-Host 'Type the number'; if($n -match '^\d+$' -and [int]$n -ge 1 -and [int]$n -le $found.Count){$Vodka=$found[[int]$n-1]}
  } else {$Vodka=Select-Folder 'Choose your VODKA folder (the one with "mods" in it) or your Darner folder (the one with darner.exe in it)'}
}
# Darner: VISE lies beside darner.exe or in its folder "native" (that one wins), and the car goes where VISE is
$darner=''
if($Vodka -and (Split-Path $Vodka -Leaf) -eq 'native' -and (Test-Darner (Split-Path $Vodka))){$Vodka=Split-Path $Vodka}
if(Test-Darner $Vodka){
  $darner=(Resolve-Path -LiteralPath $Vodka).Path; $Vodka=$darner; $inside=Join-Path $darner 'native'
  $has=@($inside,$darner | Where-Object {Test-Path (Join-Path $_ "car-backups\$($car.id)\installed.json")})
  if($Remove -and $has){$Vodka=$has[0]}
  elseif((Test-Path (Join-Path $inside 'vise_core.dll')) -and (Test-Path (Join-Path $inside 'xinput1_4.dll'))){$Vodka=$inside}
  if(-not $Remove -and (Test-Path (Join-Path $Vodka 'vise_core.dll'))){New-Item -ItemType Directory -Force (Join-Path $Vodka 'mods') | Out-Null}
}
if(-not $Vodka -or -not ($darner -or (Test-Path (Join-Path $Vodka 'mods')))){Stop-Here 'No VODKA folder with "mods" in it and no Darner folder was chosen.'}
$Vodka=(Resolve-Path -LiteralPath $Vodka).Path
Write-Host "Mod folder:   $Vodka"
if(-not $Test -and (Get-Process | Where-Object {$_.ProcessName -match '^(vodka|larp|darner|game_scarlett_master)'})){Stop-Here 'Close the game and the launcher first, then run this again.'}

$store=Join-Path $Vodka "car-backups\$($car.id)"; $list=Join-Path $store 'installed.json'
$otherHere=$car.other.folder -and (Test-Path (Join-Path $Vodka $car.other.folder))
$shared=@($car.other.shared)
function Test-Ours($f){$f -like 'cars/M2-F87-Cypher/*' -or $f -like 'mods/textures/M2-F87-Cypher/*'}   # only the two BMWs put files there, so there is never something older to bring back
function Read-Game($archive,$pieces){
  $ms=New-Object IO.MemoryStream; $f=[IO.File]::Open((Join-Path $Game $archive),'Open','Read','ReadWrite')
  try{ foreach($p in $pieces){
    $b=New-Object byte[] ([int]$p[1]); [void]$f.Seek([long]$p[0],'Begin'); $n=0; while($n -lt $b.Length){$r=$f.Read($b,$n,$b.Length-$n); if($r -le 0){break}; $n+=$r}
    if($p[2]){try{$z=New-Object IO.Compression.DeflateStream((New-Object IO.MemoryStream($b,2,($b.Length-2))),[IO.Compression.CompressionMode]::Decompress); $z.CopyTo($ms); $z.Dispose()}catch{$ms.SetLength(0);break}}else{$ms.Write($b,0,$b.Length)}
  }} finally{$f.Dispose()}
  ,$ms.ToArray()
}

$vt=Join-Path $Vodka 'plugins\vise-textures.asi'; $vtOld=Join-Path $Vodka 'car-backups\vise-textures\vise-textures.asi'
if($Remove){
  if(-not (Test-Path $list)){Stop-Here "$($car.name) was not installed with this installer here."}
  foreach($x in (Get-Content $list -Raw | ConvertFrom-Json)){
    $t=Join-Path $Vodka $x.file; $b=Join-Path $store "before\$($x.file)"
    if((Get-Sha $t) -ne $x.sha -and (Test-Path $t)){Write-Host "left alone, it was changed since: $($x.file)"; continue}
    if((Test-Ours $x.file) -and (Test-Path $b)){Remove-Item -LiteralPath $b}
    if($otherHere -and $shared -contains $x.file){continue}   # the other BMW still needs it
    if($x.file -like 'cars/*.bin' -and (Test-Path "$t.packed")){Remove-Item -LiteralPath "$t.packed"}   # made by the loader in Darner
    if(Test-Path $b){New-Item -ItemType Directory -Force (Split-Path $t) | Out-Null; Move-Item -LiteralPath $b $t -Force}
    elseif(Test-Path $t){Remove-Item -LiteralPath $t}
    $d=Split-Path $t; while($d.Length -gt $Vodka.Length+5 -and (Test-Path $d) -and -not (Get-ChildItem $d -Force)){Remove-Item $d; $d=Split-Path $d}
  }
  $log=Join-Path $Vodka 'mods\VODKA-CarPacks.log'; if((Test-Path $log) -and -not (Test-Path (Join-Path $Vodka 'mods\VODKA-CarPacks.dll'))){Remove-Item $log}
  if(-not $otherHere -and (Test-Path $vtOld)){   # VISE's own texture plugin back, unless a newer VISE has put its own there
    if((Get-Sha $vt) -eq $car.darner.sha){Move-Item -LiteralPath $vtOld $vt -Force}else{Remove-Item -LiteralPath $vtOld}
    $d=Split-Path $vtOld; while($d.Length -gt $Vodka.Length+5 -and -not (Get-ChildItem $d -Force)){Remove-Item $d; $d=Split-Path $d}
  }
  Remove-Item $list; Write-Host "$($car.name) is removed." -ForegroundColor Green
  if($otherHere){Write-Host "You still have the $($car.other.name): run its INSTALL.cmd once more, so the $($car.donor) gets its own rims and exhausts back." -ForegroundColor Yellow}
  exit 0
}

# 2. what has to be there
if(-not (Test-Path (Join-Path $Vodka 'vise_core.dll'))){Stop-Here 'VISE is not installed in that folder. Get it from https://github.com/letilav0/VISE and run this again.'}
$names=@($car.files | Where-Object {$_.file -like 'mods/stream/*'} | ForEach-Object {Split-Path $_.file -Leaf})+@($car.tables | Where-Object {$_.file -like 'mods/stream/*'} | ForEach-Object {Split-Path $_.file -Leaf})+@($car.parts | ForEach-Object {Split-Path $_.file -Leaf})
$own=(Join-Path $Vodka $car.folder)
$clash=@(Get-ChildItem (Join-Path $Vodka 'mods\stream') -Recurse -File -ErrorAction SilentlyContinue | Where-Object {$names -contains $_.Name -and -not $_.FullName.StartsWith($own+'\')})
if($clash){Stop-Here ("Another mod already replaces the same car. Take it out first:`n  "+(($clash | ForEach-Object {$_.FullName}) -join "`n  "))}

# 3. the game folder (only read)
$isGame={param($p) $p -and (Test-Path (Join-Path $p 'packs.rpf')) -and (Test-Path (Join-Path $p 'levels.rpf'))}
if($Game -and -not (& $isGame $Game)){$Game=Join-Path $Game 'game'}
if(-not $Game){
  $Game=@($darner)+$places | Where-Object {& $isGame $_} | Select-Object -First 1
  if(-not $Game){$Game=Select-Folder 'Choose your GTA VI game folder (the one with packs.rpf and levels.rpf in it)'; if($Game -and -not (& $isGame $Game)){$Game=Join-Path $Game 'game'}}
}
if(-not (& $isGame $Game)){Stop-Here 'The GTA VI folder with packs.rpf and levels.rpf in it was not found.'}
Write-Host "Game folder:  $Game (only read, nothing in it is changed)"

# 4. build the tables from the game
$tmp=Join-Path ([IO.Path]::GetTempPath()) ("car-"+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $tmp | Out-Null
try{
  $todo=@()
  foreach($x in $car.files){
    $p=Join-Path $files $x.file; if((Get-Sha $p) -ne $x.sha){Stop-Here "A file of this download is missing or damaged: $($x.file). Download it again."}
    $todo+=[pscustomobject]@{file=$x.file;from=$p;sha=$x.sha}
  }
  foreach($t in $car.tables){
    $d=Read-Game $t.archive $t.parts; $ok=$d.Length -eq $t.size; $want=if($otherHere -and $t.shaBoth){$t.shaBoth}else{$t.sha}; $all=@($t.changes)+@(if($otherHere -and $t.extra){$t.extra})
    # every place we change must still hold what the game put there
    if($ok){foreach($c in $all){$new=[Convert]::FromBase64String($c[2]); $old=New-Object byte[] $new.Length; [Array]::Copy($d,[int]$c[0],$old,0,$new.Length); if(-not (Get-BytesSha $old).StartsWith($c[1])){$ok=$false;break}; [Array]::Copy($new,0,$d,[int]$c[0],$new.Length)}}
    if($ok -and (@($want)+@($t.shaAlso)) -notcontains (Get-BytesSha $d)){$ok=$false}   # shaAlso: the same table in a game file the SF90 mod has changed
    if(-not $ok){if($t.needed){Stop-Here "Your game is another version than this mod was made for ($($car.gameVersion)). Nothing was changed."}; Write-Host "Note: $($t.without)" -ForegroundColor Yellow; continue}
    $p=Join-Path $tmp ([IO.Path]::GetRandomFileName()); [IO.File]::WriteAllBytes($p,$d); $todo+=[pscustomobject]@{file=$t.file;from=$p;sha=(Get-BytesSha $d)}
  }
  # shop parts: the game's own part, changed to fit this car
  if($car.parts){
    Write-Host "Building $($car.parts.Count) shop parts from your game..."
    if(-not ('CarParts' -as [type])){Add-Type -TypeDefinition 'using System;using System.IO;using System.IO.Compression;public static class CarParts{public static byte[] Build(byte[] s,byte[] b){if(b.Length<6||b[0]!=67||b[1]!=80||b[2]!=68||b[3]!=49)throw new Exception("damaged part");var m=new MemoryStream();using(var z=new DeflateStream(new MemoryStream(b,6,b.Length-6),CompressionMode.Decompress))z.CopyTo(m);var r=m.ToArray();int n=BitConverter.ToInt32(r,0),k=BitConverter.ToInt32(r,4);var o=new byte[n];for(int i=0;i<k;i++)Buffer.BlockCopy(s,BitConverter.ToInt32(r,12+12*i),o,BitConverter.ToInt32(r,8+12*i),BitConverter.ToInt32(r,16+12*i));int q=8+12*k;for(int i=0;i<n;i++)o[i]=(byte)(o[i]+r[q+i]);return o;}}'}
    foreach($x in $car.parts){
      $s=Read-Game $x.archive $x.parts; if(-not (Get-BytesSha $s).StartsWith($x.old)){Stop-Here "Your game is another version than this mod was made for ($($car.gameVersion)). Nothing was changed."}
      $q=Join-Path $here "parts\$($x.patch)"; if(-not (Test-Path -LiteralPath $q)){Stop-Here "A file of this download is missing: $($x.patch). Download it again."}
      $d=[CarParts]::Build($s,[IO.File]::ReadAllBytes($q)); if((Get-BytesSha $d) -ne $x.sha){Stop-Here "A file of this download is damaged: $($x.patch). Download it again."}
      $p=Join-Path $tmp ([IO.Path]::GetRandomFileName()); [IO.File]::WriteAllBytes($p,$d); $todo+=[pscustomobject]@{file=$x.file;from=$p;sha=$x.sha}
    }
  }
  # 5. copy, keeping whatever was there
  $done=@()
  foreach($x in $todo){
    $t=Join-Path $Vodka $x.file; $was=Get-Sha $t
    if($was -ne $x.sha){
      $b=Join-Path $store "before\$($x.file)"; if($was -and -not (Test-Ours $x.file) -and -not (Test-Path $list) -and -not (Test-Path $b)){New-Item -ItemType Directory -Force (Split-Path $b) | Out-Null; Copy-Item -LiteralPath $t $b}
      New-Item -ItemType Directory -Force (Split-Path $t) | Out-Null; Copy-Item -LiteralPath $x.from "$t.new" -Force; if((Get-Sha "$t.new") -ne $x.sha){Stop-Here "Copying failed: $($x.file)"}; Move-Item -LiteralPath "$t.new" $t -Force
    }
    $done+=[pscustomobject]@{file=$x.file;sha=$x.sha}
  }
  # files an older version of this mod had and this one does not
  if(Test-Path $list){foreach($x in (Get-Content $list -Raw | ConvertFrom-Json | ForEach-Object {$_})){
    if(@($done.file) -contains $x.file -or $shared -contains $x.file){continue}
    $t=Join-Path $Vodka $x.file; if((Get-Sha $t) -eq $x.sha){Remove-Item -LiteralPath $t; Write-Host "removed, no longer needed: $($x.file)"}
  }}
  # tables shared with the other BMW: its own list has to know the new ones
  $olist=if($otherHere -and $car.other.id){Join-Path $Vodka "car-backups\$($car.other.id)\installed.json"}
  if($olist -and (Test-Path $olist)){
    $o=@(Get-Content $olist -Raw | ConvertFrom-Json | ForEach-Object {$_}); foreach($x in $o){$n=$done | Where-Object {$_.file -eq $x.file} | Select-Object -First 1; if($n -and $shared -contains $x.file){$x.sha=$n.sha}}
    ConvertTo-Json @($o) | Set-Content $olist -Encoding ASCII
  }
  New-Item -ItemType Directory -Force $store | Out-Null; ConvertTo-Json @($done) | Set-Content $list -Encoding ASCII
} finally{Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue}

# Darner: VISE 1.2.0's texture plugin does not know it, so the logos and wheel caps stay away, and with 1.2.1's the game hangs on a black screen. Ours is 1.2.0's, made to work with both
if($darner -and (Test-Path $vt)){
  $was=Get-Sha $vt; $new=Join-Path $files $car.darner.file
  if($car.darner.for -contains $was){
    if((Get-Sha $new) -ne $car.darner.sha){Stop-Here "A file of this download is missing or damaged: $($car.darner.file). Download it again."}
    New-Item -ItemType Directory -Force (Split-Path $vtOld) | Out-Null; Copy-Item -LiteralPath $vt $vtOld -Force; Copy-Item -LiteralPath $new "$vt.new" -Force; Move-Item -LiteralPath "$vt.new" $vt -Force
    Write-Host "VISE's texture plugin replaced by one that works with Darner (UNINSTALL.cmd puts the original back)"
  } elseif($was -ne $car.darner.sha -and -not [Text.Encoding]::Unicode.GetString([IO.File]::ReadAllBytes($vt)).Contains('darner_native') -and -not [Text.Encoding]::Unicode.GetString([IO.File]::ReadAllBytes($vt),1,([IO.FileInfo]$vt).Length-1).Contains('darner_native')){
    Write-Host "Note: this download's fix for the logos in Darner is made for VISE 1.2.0 and 1.2.1, and you have another version. The car works, but logos and wheel caps may be missing." -ForegroundColor Yellow
  }
}

# 6. VODKA Continued must be told where the game is, or VISE leaves the logos and wheel caps out
$start=Join-Path $Vodka 'Start with mods.cmd'
if((Test-Path (Join-Path $Vodka 'vodka-continued-launcher.exe'))){
  if(-not (Test-Path $start)){"@echo off`r`nset `"VISE_GAME_DIR=$Game`"`r`ncd /d `"%~dp0`"`r`nstart `"`" `"%~dp0vodka-continued-launcher.exe`"" | Set-Content $start -Encoding Default}
  Write-Host ''; Write-Host "IMPORTANT: from now on start the game with `"Start with mods.cmd`" in $Vodka" -ForegroundColor Yellow
}
if($darner -and -not (Test-Path (Join-Path $darner 'game_scarlett_master.exe'))){   # Darner in a folder of its own: VISE needs the game's place too
  $start=Join-Path $darner 'Start Darner with mods.cmd'
  if(-not (Test-Path $start)){"@echo off`r`nset `"DARNER_GAME_DIR=$Game`"`r`nset `"VISE_GAME_DIR=$Game`"`r`ncd /d `"%~dp0`"`r`nstart `"`" `"%~dp0darner.exe`"" | Set-Content $start -Encoding Default}
  Write-Host ''; Write-Host "From now on, start the game with 'Start Darner with mods.cmd' in the Darner folder." -ForegroundColor Yellow
}
Write-Host ''; Write-Host "Done. The $($car.donor) in your game is now the $($car.name)." -ForegroundColor Green

# Puts the car into the folder of your launcher (VODKA, VODKA Continued, Tequila, Darner or any other one with VISE). Game files are only read, never changed.
# Tables and shop parts that belong to the game are not in this download: they are read from your own game and only our changes are added.
# What does not fit your game is left out with a note; the car itself goes in all the same.
param([Alias('Launcher')][string]$Vodka,[string]$Game,[switch]$Remove,[switch]$Quiet,[switch]$Test)
$ErrorActionPreference='Stop'
$here=$PSScriptRoot; $files=Join-Path (Split-Path $here) 'files'
$car=Get-Content (Join-Path $here 'car.json') -Raw | ConvertFrom-Json
# everything shown also goes into install-report.txt, without your Windows user name
$report=New-Object Collections.Generic.List[string]
function Note($t){$report.Add([string]$t)}
function Say($t,$c){Note $t; if($c){Write-Host $t -ForegroundColor $c}else{Write-Host $t}}
function Save-Report{
  $t=($report -join "`r`n"); foreach($p in @($env:USERPROFILE,$env:USERNAME)){if($p -and $p.Length -gt 2){$t=[regex]::Replace($t,[regex]::Escape($p),'~','IgnoreCase')}}
  try{$f=Join-Path (Split-Path $here) 'install-report.txt'; [IO.File]::WriteAllText($f,$t); Write-Host "(Report for questions: $f)"}catch{}
}
function Stop-Here($t){Say ''; Say "STOPPED: $t" Red; Save-Report; exit 1}
trap {Say ''; Say "STOPPED: $_" Red; Note $_.InvocationInfo.PositionMessage; Save-Report; exit 1}
Note "$($car.name) $($car.version), $(if($Remove){'remove'}else{'install'}), $(Get-Date -Format 'yyyy-MM-dd HH:mm'), Windows $([Environment]::OSVersion.Version), PowerShell $($PSVersionTable.PSVersion)"
function Get-Sha($p){if(Test-Path -LiteralPath $p -PathType Leaf){(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLower()}else{''}}
function Get-BytesSha([byte[]]$b){$s=[Security.Cryptography.SHA256]::Create(); ([BitConverter]::ToString($s.ComputeHash($b)) -replace '-','').ToLower()}
function Select-Folder($t){if($Quiet){return ''}; Add-Type -AssemblyName System.Windows.Forms; $d=New-Object Windows.Forms.FolderBrowserDialog; $d.Description=$t; if($d.ShowDialog() -eq 'OK'){$d.SelectedPath}else{''}}

# 1. the launcher's folder: the one VISE is in, whatever the launcher is called
$drives=@((Get-PSDrive -PSProvider FileSystem).Root | Where-Object {$_ -match '^[A-Z]:\\$'})
$places=@($env:VISE_GAME_DIR,$env:DARNER_GAME_DIR,$env:LARP_GAME_DIR); foreach($d in $drives){foreach($s in 'Games\Grand Theft Auto VI','Grand Theft Auto VI','XboxGames\Grand Theft Auto VI','GTA VI','Games\GTA VI','GTA6','Games\GTA6','Darner','Games\Darner'){$places+="$d$s\game";$places+="$d$s\Content";$places+="$d$s"}}
$places=@($places | Where-Object {$_} | Select-Object -Unique)
# what launchers wrote down themselves: where they are and where the game is
function Read-Config($f){
  try{$t=[IO.File]::ReadAllText($f)}catch{return}
  $g=[regex]::Match($t,'"gameDir"\s*:\s*("(?:[^"\\]|\\.)*")'); $e=[regex]::Match($t,'"\w*Exe"\s*:\s*("(?:[^"\\]|\\.)*")')
  $v=foreach($m in $g,$e){if($m.Success){[string](('['+$m.Groups[1].Value+']' | ConvertFrom-Json)[0])}else{''}}
  [pscustomobject]@{file=$f;game=$v[0];exe=$v[1];dir=$(if($v[1]){try{Split-Path $v[1]}catch{''}}else{''})}
}
function Get-Dirs($p){if($p -and (Test-Path -LiteralPath $p)){Get-ChildItem -LiteralPath $p -Directory -ErrorAction SilentlyContinue | ForEach-Object {$_.FullName}}}
$configs=@(); foreach($d in @(Get-Dirs $env:APPDATA)+@(Get-Dirs $env:LOCALAPPDATA)){$f=Join-Path $d 'launcher-config.json'; if(Test-Path -LiteralPath $f){$configs+=Read-Config $f}}
function Test-Vise($p){$p -and (Test-Path -LiteralPath (Join-Path $p 'vise_core.dll'))}
function Test-Darner($p){$p -and (Split-Path $p -Leaf) -ne 'native' -and (Test-Path -LiteralPath (Join-Path $p 'darner.exe'))}
function Test-Launcher($p){(Test-Vise $p) -or ($p -and (Split-Path $p -Leaf) -ne 'native' -and (Test-Vise (Join-Path $p 'native')))}
if(-not $Vodka){
  Write-Host 'Looking for your launcher...'
  $look=@($configs | ForEach-Object {$_.dir})+$places+@(Get-Dirs $env:LOCALAPPDATA)+@(Get-Dirs (Join-Path $env:LOCALAPPDATA 'Programs'))
  foreach($d in $drives){$look+=@(Get-Dirs $d); $look+=@(Get-Dirs "${d}Games")}
  foreach($d in 'Downloads','Desktop','Documents','Games'){$a=@(Get-Dirs (Join-Path $env:USERPROFILE $d)); $look+=$a; foreach($b in $a){$look+=@(Get-Dirs $b)}}
  $found=@($look | Where-Object {$_} | ForEach-Object {$_.TrimEnd('\')} | Sort-Object -Unique | Where-Object {(Test-Launcher $_) -and $_ -notmatch 'backup' -and (Get-ChildItem -LiteralPath $_ -Filter *.exe -ErrorAction SilentlyContinue)})
  # the one played last comes first
  $found=@($found | Sort-Object -Descending {$n=[datetime]::MinValue; foreach($l in 'vise.log','native\vise.log'){$q=Join-Path $_ $l; if(Test-Path -LiteralPath $q){$w=(Get-Item -LiteralPath $q).LastWriteTime; if($w -gt $n){$n=$w}}}; $n} | Select-Object -First 9)
  if($found.Count -eq 1){$Vodka=$found[0]}
  elseif($found.Count -gt 1 -and -not $Quiet){
    Write-Host 'Which one do you play with? (The first one was played last.)'; for($i=0;$i -lt $found.Count;$i++){Write-Host "  $($i+1). $($found[$i])"}
    $n=Read-Host 'Type the number, or only press Enter for 1. Type 0 to choose another folder'; if($n -eq ''){$n='1'}
    if($n -match '^\d$' -and [int]$n -ge 1 -and [int]$n -le $found.Count){$Vodka=$found[[int]$n-1]}elseif($n -eq '0'){$Vodka=Select-Folder 'Choose the folder your launcher is in'}
  } else {$Vodka=Select-Folder 'Choose the folder your launcher is in (VODKA, VODKA Continued, Tequila, Darner ...)'}
}
if(-not $Vodka -or -not (Test-Path -LiteralPath $Vodka -PathType Container)){Stop-Here 'No launcher folder was chosen. Run this again and choose the folder your launcher is in.'}
$Vodka=(Resolve-Path -LiteralPath $Vodka).Path.TrimEnd('\')
# VISE lies beside the launcher or in its folder "native" (that one wins where it is complete), and the car goes where VISE is
if((Split-Path $Vodka -Leaf) -eq 'native' -and (Get-ChildItem -LiteralPath (Split-Path $Vodka) -Filter *.exe)){$Vodka=Split-Path $Vodka}
$top=$Vodka; $darner=if(Test-Darner $top){$top}else{''}; $inside=Join-Path $top 'native'
$has=@($inside,$top | Where-Object {Test-Path -LiteralPath (Join-Path $_ "car-backups\$($car.id)\installed.json")})
if($Remove -and $has){$Vodka=$has[0]}
elseif((Test-Vise $inside) -and (Test-Path -LiteralPath (Join-Path $inside 'xinput1_4.dll'))){$Vodka=$inside}
Say "Mod folder:   $Vodka"
if(-not $Remove -and -not (Test-Vise $Vodka)){Stop-Here 'VISE is not installed in that folder. Get it from https://github.com/letilav0/VISE, install it for your launcher and run this again.'}
if(-not $Remove){New-Item -ItemType Directory -Force (Join-Path $Vodka 'mods') | Out-Null}
if(-not $Test -and (Get-Process | Where-Object {$_.ProcessName -match '^(vodka|larp|darner|tequila|hustler|game_scarlett_master)' -or ($_.Path -and $_.Path.StartsWith($top+'\','OrdinalIgnoreCase'))})){Stop-Here 'Close the game and the launcher first, then run this again.'}

$store=Join-Path $Vodka "car-backups\$($car.id)"; $list=Join-Path $store 'installed.json'
$otherHere=$car.other.folder -and (Test-Path (Join-Path $Vodka $car.other.folder))
$shared=@($car.other.shared)
function Test-Ours($f){$f -like 'cars/M2-F87-Cypher/*' -or $f -like 'mods/textures/M2-F87-Cypher/*'}   # only the two BMWs put files there, so there is never something older to bring back
Add-Type -TypeDefinition ([IO.File]::ReadAllText((Join-Path $here 'gamedata.cs')))
$moved=@{}   # pieces found at another place than usual
function Read-Game($x){   # the game's own file, unpacked; $null: it is not there as expected
  $b=[GameData]::Read((Join-Path $Game $x.archive),[long[]]@($x.parts | ForEach-Object {$_[0]}),[int[]]@($x.parts | ForEach-Object {$_[1]}),[int[]]$x.sizes)
  ,$b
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
$names=@($car.files | Where-Object {$_.file -like 'mods/stream/*'} | ForEach-Object {Split-Path $_.file -Leaf})+@($car.tables | Where-Object {$_.file -like 'mods/stream/*'} | ForEach-Object {Split-Path $_.file -Leaf})+@($car.parts | ForEach-Object {Split-Path $_.file -Leaf})
$own=(Join-Path $Vodka $car.folder)
$clash=@(Get-ChildItem (Join-Path $Vodka 'mods\stream') -Recurse -File -ErrorAction SilentlyContinue | Where-Object {$names -contains $_.Name -and -not $_.FullName.StartsWith($own+'\')})
if($clash){Stop-Here ("Another mod already replaces the same car. Take it out first:`n  "+(($clash | ForEach-Object {$_.FullName}) -join "`n  "))}

# 3. the game folder (only read)
$isGame={param($p) $p -and (Test-Path -LiteralPath (Join-Path $p 'packs.rpf')) -and (Test-Path -LiteralPath (Join-Path $p 'levels.rpf'))}
function Find-Game($p){foreach($q in $p,"$p\game","$p\Content"){if($p -and (& $isGame $q)){return $q}}; ''}
$told=$false   # VISE can find the game by itself
if($Game){$Game=Find-Game $Game}
if(-not $Game){
  $beside=Join-Path $top 'launcher-config.json'; $mine=@(if(Test-Path -LiteralPath $beside){Read-Config $beside})+@($configs | Where-Object {$_.dir -and $_.dir.TrimEnd('\') -eq $top})
  foreach($c in $mine){$Game=Find-Game $c.game; if($Game){$told=$c.file -eq $beside -or $c.file -match '\\app\.(tequila\.launcher|skuza\.vodka)\\'; break}}
  if(-not $Game){$Game=Find-Game $top; if($Game){$told=$true}}
  if(-not $Game){foreach($d in @(Get-Dirs $env:LOCALAPPDATA)+@(Get-Dirs $env:APPDATA)){$f=Join-Path $d 'game-dir.txt'; if(Test-Path -LiteralPath $f){$Game=Find-Game ([IO.File]::ReadAllText($f).Trim()); if($Game){break}}}}
  if(-not $Game){foreach($p in @($configs | ForEach-Object {$_.game})+$places){$Game=Find-Game $p; if($Game){break}}}
  if(-not $Game){$Game=Find-Game (Select-Folder 'Choose your GTA VI game folder (the one with packs.rpf and levels.rpf in it)')}
}
if(-not $Game){Stop-Here 'The GTA VI folder with packs.rpf and levels.rpf in it was not found.'}
Say "Game folder:  $Game (only read, nothing in it is changed)"
foreach($a in 'packs.rpf','levels.rpf'){Note "$a $((Get-Item -LiteralPath (Join-Path $Game $a)).Length) bytes"}
foreach($f in 'vise_core.dll','xinput1_4.dll','plugins\vise-textures.asi'){$p=Join-Path $Vodka $f; if(Test-Path -LiteralPath $p){Note "$f $((Get-Item -LiteralPath $p).VersionInfo.FileVersion) $((Get-Sha $p).Substring(0,16))"}}

# 4. build the tables from the game
$tmp=Join-Path ([IO.Path]::GetTempPath()) ("car-"+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $tmp | Out-Null
try{
  $todo=@()
  foreach($x in $car.files){
    $p=Join-Path $files $x.file; if((Get-Sha $p) -ne $x.sha){Stop-Here "A file of this download is missing or damaged: $($x.file). Download it again."}
    $todo+=[pscustomobject]@{file=$x.file;from=$p;sha=$x.sha}
  }
  # the game's own pieces: at their usual place, or else looked for by what is in them
  $want=@($car.tables)+@($car.parts); $skipped=@()
  # does a piece hold what our changes were made for?
  function Test-Piece($x,$d){
    if($null -eq $d){return $false}
    if($x.old){return (Get-BytesSha $d).StartsWith($x.old)}
    foreach($c in $x.changes){$n=[Convert]::FromBase64String($c[2]).Length; if([int]$c[0]+$n -gt $d.Length){return $false}; $o=New-Object byte[] $n; [Array]::Copy($d,[int]$c[0],$o,0,$n); if(-not (Get-BytesSha $o).StartsWith($c[1])){return $false}}
    $true
  }
  Say 'Reading your game files...'
  $good=@{}; $why=@{}
  foreach($a in ($want | ForEach-Object {$_.archive} | Select-Object -Unique)){
    $all=@($want | Where-Object {$_.archive -eq $a}); $miss=@()
    foreach($x in $all){$d=Read-Game $x; if(Test-Piece $x $d){$good[$x.file]=$d}else{$miss+=$x; $why[$x.file]=if($null -eq $d){'not at its usual place'}else{'changed'}}}
    Note "${a}: $($all.Count-$miss.Count) of $($all.Count) pieces at their usual place, $(@($miss | Where-Object {$why[$_.file] -eq 'changed'}).Count) changed"
    # a few that differ were changed by another mod; most of them: this copy of the game is packed in another way
    if($miss.Count*2 -le $all.Count){continue}
    $p=Join-Path $Game $a; $gb=[math]::Round((Get-Item -LiteralPath $p).Length/1GB)
    Say "Your $a is packed differently. Searching it for the car's data ($gb GB, from under a minute up to 15 minutes on a slow drive)..." Yellow
    $job=[GameData]::Start($p,[string[]]@($miss | ForEach-Object {$_.head} | Select-Object -Unique))
    while(-not $job.Wait(500)){Write-Progress -Activity "Searching $a" -Status "$([GameData]::Done*100/[math]::Max(1,[GameData]::Size) -as [int]) %" -PercentComplete ([math]::Min(100,[GameData]::Done*100/[math]::Max(1,[GameData]::Size)))}
    Write-Progress -Activity "Searching $a" -Completed
    $hits=$job.Result; $n=0
    foreach($x in $miss){
      foreach($at in $hits[$x.head]){
        $len=New-Object int[] $x.sizes.Count; $pos=New-Object long[] $x.sizes.Count
        $d=[GameData]::Follow($p,$at,[int[]]$x.sizes,$pos,$len)
        if(Test-Piece $x $d){$good[$x.file]=$d; $why.Remove($x.file); $x.parts=@(for($i=0;$i -lt $len.Length;$i++){,@($pos[$i],$len[$i],1)}); $n++; break}elseif($null -ne $d){$why[$x.file]='changed'}
      }
    }
    Say "  found $n of $($miss.Count)"
  }
  # tables: a set goes in as a whole or not at all
  foreach($s in ($car.tables | ForEach-Object {$_.set} | Select-Object -Unique)){
    $set=@($car.tables | Where-Object {$_.set -eq $s}); $made=@(); $lines=@("# $(if($s -eq 'rims'){'BMW M2 and M5'}else{$car.name}) $s, places in this PC's game files (written by the installer)"); $ok=$true
    foreach($t in $set){
      $d=$good[$t.file]; if($null -eq $d){$ok=$false; break}
      $all=@($t.changes)+@(if($otherHere -and $t.extra){$t.extra})
      foreach($c in $all){$new=[Convert]::FromBase64String($c[2]); $old=New-Object byte[] $new.Length; [Array]::Copy($d,[int]$c[0],$old,0,$new.Length); if(-not (Get-BytesSha $old).StartsWith($c[1]) -and @($t.changes) -contains $c){$ok=$false; break}; [Array]::Copy($new,0,$d,[int]$c[0],$new.Length)}
      if(-not $ok){break}
      $sha=Get-BytesSha $d; if(@($t.sha,$t.shaBoth)+@($t.shaAlso) -notcontains $sha){Note "$($t.file): another mod changed other places in it, those are kept"}
      $leaf=Split-Path $t.file -Leaf; $at='0x{0:x}' -f [long]$t.parts[0][0]
      $lines+="$($t.archive)`t$at`t$($d.Length)`tcar\$leaf"; $lines+="#room`t$($t.archive)`t$at`t$($t.parts[0][1])"
      $made+=,@($t.file,$d)
    }
    if(-not $ok){
      $skipped+=$s; $gone=($set | Where-Object {$why[$_.file]} | ForEach-Object {"$(Split-Path $_.file -Leaf): $($why[$_.file])"}) -join ', '; Note "left out: $s ($gone)"
      if($s -eq 'rims'){Say "Note: another mod or another game version changed the game's wheel list. The $($car.name) starts with the $($car.donor)'s own wheels and parts; you can change them in a mod shop." Yellow}
      else{Say "Note: the small light dots stay where the $($car.donor) had them, because your game's light table is a different one. The lamps themselves work." Yellow}
      continue
    }
    $folder=(Split-Path (Split-Path $set[0].file)).Replace('\','/'); $made+=,@("$folder/patches.txt",[Text.Encoding]::ASCII.GetBytes(($lines -join "`r`n")+"`r`n"))
    foreach($m in $made){$p=Join-Path $tmp ([IO.Path]::GetRandomFileName()); [IO.File]::WriteAllBytes($p,$m[1]); $todo+=[pscustomobject]@{file=$m[0];from=$p;sha=(Get-BytesSha $m[1])}}
  }
  # shop parts: the game's own part, changed to fit this car
  Write-Host "Building $($car.parts.Count) shop parts from your game..."; $left=0
  foreach($x in $car.parts){
    $s=$good[$x.file]; if($null -eq $s){$left++; Note "left out: $(Split-Path $x.file -Leaf) ($($why[$x.file]))"; continue}
    $q=Join-Path $here "parts\$($x.patch)"; if(-not (Test-Path -LiteralPath $q)){Stop-Here "A file of this download is missing: $($x.patch). Download it again."}
    $d=[GameData]::Build($s,[IO.File]::ReadAllBytes($q)); if((Get-BytesSha $d) -ne $x.sha){Stop-Here "A file of this download is damaged: $($x.patch). Download it again."}
    $p=Join-Path $tmp ([IO.Path]::GetRandomFileName()); [IO.File]::WriteAllBytes($p,$d); $todo+=[pscustomobject]@{file=$x.file;from=$p;sha=$x.sha}
  }
  if($left){$skipped+='parts'; Say "Note: $left of $($car.parts.Count) shop parts are different in your game, so they were left out. Those parts keep the $($car.donor)'s shape in the mod shops." Yellow}
  # another car pack that replaces the same tables?
  $mine=@($todo | Where-Object {$_.file -like 'cars/*/patches.txt'} | ForEach-Object {[IO.File]::ReadAllLines($_.from)} | Where-Object {$_ -and $_[0] -ne '#'} | ForEach-Object {($_ -split "`t")[0..1] -join ' '})
  foreach($f in @(Get-ChildItem (Join-Path $Vodka 'cars\*\patches.txt') -ErrorAction SilentlyContinue | Where-Object {$_.Directory.Name -notmatch '^([._-]|M2-F87-Cypher$|BMW-M[25]-lamps$)'})){
    if([IO.File]::ReadAllLines($f.FullName) | Where-Object {$_ -and $_[0] -ne '#' -and $mine -contains (($_ -split "`t")[0..1] -join ' ')}){Say "Note: the car pack '$($f.Directory.Name)' changes the same game table. Only one of the two can work, so wheels may look wrong on one of the cars." Yellow}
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
    Say "VISE's texture plugin replaced by one that works with Darner (UNINSTALL.cmd puts the original back)"
  } elseif($was -ne $car.darner.sha -and -not [Text.Encoding]::Unicode.GetString([IO.File]::ReadAllBytes($vt)).Contains('darner_native') -and -not [Text.Encoding]::Unicode.GetString([IO.File]::ReadAllBytes($vt),1,([IO.FileInfo]$vt).Length-1).Contains('darner_native')){
    Say "Note: this download's fix for the logos in Darner is made for VISE 1.2.0 and 1.2.1, and you have another version. The car works, but logos and wheel caps may be missing. The newest VISE does not need it." Yellow
  }
}

# 6. older VISE versions have to be told where the game is, or they leave the logos and wheel caps out
$text=if(Test-Path -LiteralPath $vt){$b=[IO.File]::ReadAllBytes($vt); [Text.Encoding]::Unicode.GetString($b)+[Text.Encoding]::Unicode.GetString($b,1,$b.Length-1)}else{''}
$finds=$text.Contains('launcher-config.json') -and $told
$inGame=(Test-Path -LiteralPath (Join-Path $top 'packs.rpf'))
if(-not $finds -and -not $inGame){
  $exe=@(Get-ChildItem -LiteralPath $top -Filter *launcher*.exe)+@(Get-ChildItem -LiteralPath $top -Filter darner.exe) | Select-Object -First 1
  $n=if($darner){'Start Darner with mods.cmd'}else{'Start with mods.cmd'}; $start=Join-Path $top $n
  if($exe){
    if(-not (Test-Path -LiteralPath $start)){"@echo off`r`nset `"DARNER_GAME_DIR=$Game`"`r`nset `"VISE_GAME_DIR=$Game`"`r`ncd /d `"%~dp0`"`r`nstart `"`" `"%~dp0$($exe.Name)`"" | Set-Content -LiteralPath $start -Encoding Default}
    Say ''; Say "IMPORTANT: from now on start the game with `"$n`" in $top, or the logos and wheel caps are missing. (With VISE 1.2.2 or newer most launchers do not need this: update VISE and run INSTALL.cmd again.)" Yellow
  } else {Say "Note: if logos or wheel caps are missing, update VISE to the newest version." Yellow}
}
Say ''; Say "Done. The $($car.donor) in your game is now the $($car.name)." Green
if($skipped){Say 'Some extras were left out, see the notes above. The car itself is in.' Yellow}
Save-Report

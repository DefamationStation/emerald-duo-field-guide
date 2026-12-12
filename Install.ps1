param(
 [string]$Rom,[switch]$BuildOnly,[string]$Serial,[string]$SdkRoot,
 [string]$JavaHome=$env:JAVA_HOME,[string]$NdkRoot,[string]$CmakeRoot,[string]$Adb,
 [string]$Python='python'
)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$build=Join-Path $PSScriptRoot 'build'
function Run([string]$exe,[Parameter(ValueFromRemainingArguments=$true)][string[]]$arguments) {
 & $exe @arguments
 if ($LASTEXITCODE -ne 0) { throw "$exe failed (exit $LASTEXITCODE)." }
}
function FileHash([string]$path,[string]$method='SHA256') {
 $alg=[Security.Cryptography.HashAlgorithm]::Create($method)
 $stream=[IO.File]::OpenRead($path)
 try { return [BitConverter]::ToString($alg.ComputeHash($stream)).Replace('-','').ToLowerInvariant() }
 finally { $stream.Dispose(); $alg.Dispose() }
}
function Need([string]$path) { if (!(Test-Path -LiteralPath $path)) { throw "Missing $path" }; return $path }
function ClonePinned($url,$pin,$destination) {
 if (!(Test-Path -LiteralPath (Join-Path $destination '.git'))) {
   Run git '-c' 'core.autocrlf=false' 'clone' '--filter=blob:none' '--no-checkout' $url $destination
   Run git '-C' $destination 'config' 'core.autocrlf' 'false'
 }
 $origin=(Run git '-C' $destination 'remote' 'get-url' 'origin' | Select-Object -Last 1).Trim()
 if ($origin -ne $url) { throw "Unexpected source at $destination. Use a fresh build directory." }
 $head=(& git '-C' $destination 'rev-parse' HEAD 2>$null)
 if ($LASTEXITCODE -ne 0 -or $head -ne $pin -or !(Test-Path (Join-Path $destination 'README.md'))) {
   Run git '-C' $destination 'fetch' '--depth=1' 'origin' $pin
   Run git '-C' $destination 'checkout' '--detach' $pin
 }
 $actual=(Run git '-C' $destination 'rev-parse' HEAD).Trim()
 if ($actual -ne $pin) { throw 'Unexpected checkout revision.' }
}
try {
 if (!$Rom) { $Rom=(Read-Host 'Path to your own supported Emerald .gba').Trim('"') }
 $Rom=(Resolve-Path -LiteralPath $Rom).Path
 if ((Get-Item -LiteralPath $Rom).Length -ne 16777216) { throw 'Expected a 16 MiB Emerald .gba dump.' }
 $sha=FileHash $Rom
 $sha1=FileHash $Rom SHA1
 if ($sha1 -ne 'f3ae088181bf583e55daf962a92bb46f4f1d07b7' -and $sha -ne 'a20a5a88ad0b1f6ad8b6ccba5b6341973facb2347bccd43f337a992822f92f64') {
  throw 'Unsupported or modified ROM revision. No ROM download or patching is performed.'
 }
 if (!$SdkRoot) { $SdkRoot=$env:ANDROID_HOME }
 if (!$SdkRoot) { $SdkRoot=$env:ANDROID_SDK_ROOT }
 if (!$SdkRoot) { $SdkRoot=Join-Path $env:LOCALAPPDATA 'Android\Sdk' }
 if (!$JavaHome) { $JavaHome=Join-Path $env:ProgramFiles 'Android\Android Studio\jbr' }
 $env:JAVA_HOME=$JavaHome
 if (!$NdkRoot) { $NdkRoot=Join-Path $SdkRoot 'ndk/27.3.13750724' }
 if (!$CmakeRoot) { $CmakeRoot=Join-Path $SdkRoot 'cmake/3.22.1' }
 if (!$Adb) { $Adb=Join-Path $SdkRoot 'platform-tools/adb.exe' }
 $androidJar=Join-Path $SdkRoot 'platforms/android-36/android.jar'
 $bt=Join-Path $SdkRoot 'build-tools/35.0.0'
 $cmake=Join-Path $CmakeRoot 'bin/cmake.exe'
 $ninja=Join-Path $CmakeRoot 'bin/ninja.exe'
 $manager=Join-Path $SdkRoot 'cmdline-tools/latest/bin/sdkmanager.bat'
 if (!(Test-Path $androidJar) -or !(Test-Path $bt) -or !(Test-Path $NdkRoot) -or !(Test-Path $cmake) -or (!$BuildOnly -and !(Test-Path $Adb))) {
  if (!(Test-Path $manager)) { throw 'Android SDK tools not found. Install Android Studio / SDK Command-line Tools (latest), or pass -SdkRoot. See INSTALL.md.' }
  Run $manager "--sdk_root=$SdkRoot" 'platform-tools' 'platforms;android-36' 'build-tools;35.0.0' 'ndk;27.3.13750724' 'cmake;3.22.1'
 }
 if (!(Test-Path $ninja)) {
  $ninja=(Get-Command ninja.exe -ErrorAction Stop).Source
 }
 $javac=Need (Join-Path $JavaHome 'bin/javac.exe')
 $jar=Need (Join-Path $JavaHome 'bin/jar.exe')
 $keytool=Need (Join-Path $JavaHome 'bin/keytool.exe')
 $strip=Need (Join-Path $NdkRoot 'toolchains/llvm/prebuilt/windows-x86_64/bin/llvm-strip.exe')
 New-Item -ItemType Directory -Force -Path $build | Out-Null
 $venv=Join-Path $build 'python/Scripts/python.exe'
 if (!(Test-Path $venv)) { Run $Python '-m' 'venv' (Join-Path $build 'python') }
 Run $venv '-m' 'pip' 'install' '--disable-pip-version-check' 'Pillow==11.3.0' 'numpy==2.2.6'
 $maps=Join-Path $build 'metadata'
 $core=Join-Path $build 'libretro-mgba'
 ClonePinned 'https://github.com/pret/pokeemerald.git' '6794a61d4d2d1efdc5a8002bd0fd05ac2a06f516' $maps
 ClonePinned 'https://github.com/libretro/mgba.git' '0756cfb071bf1031b60777cfa02efa360a015c32' $core
 $gen=Join-Path $build "local-$($sha.Substring(0,12))-$(Get-Date -Format yyyyMMddHHmmssfff)"
 $dir=Join-Path $gen 'android'
 Run $venv 'tools/generate.py' '--rom' $Rom '--metadata' $maps '--out' $gen
 New-Item -ItemType Directory -Force -Path $dir,(Join-Path $dir 'classes') | Out-Null
 Run $venv 'tools/generate_battle.py' '--rom' $Rom '--out' $gen
 Run $venv 'tools/assemble.py' 'prepare' '--rom' $Rom '--gen' $gen '--core' $core
 $obj=Join-Path $build 'objects'
 $toolchain=Join-Path $NdkRoot 'build/cmake/android.toolchain.cmake'
 $flags=@('-DANDROID_ABI=arm64-v8a','-DANDROID_PLATFORM=android-28','-DANDROID_SUPPORT_FLEXIBLE_PAGE_SIZES=ON',
 '-DCMAKE_BUILD_TYPE=Release','-DBUILD_LIBRETRO=ON','-DSKIP_LIBRARY=ON','-DBUILD_QT=OFF','-DBUILD_SDL=OFF',
 '-DBUILD_GL=OFF','-DBUILD_GLES2=OFF','-DBUILD_GLES3=OFF','-DUSE_FFMPEG=OFF','-DUSE_LIBZIP=OFF','-DUSE_MINIZIP=OFF',
 '-DUSE_PNG=OFF','-DUSE_SQLITE3=OFF','-DENABLE_SCRIPTING=OFF','-DBUILD_LTO=OFF','-DUSE_ELF=OFF',
 '-DUSE_LZMA=OFF','-DBUILD_SHARED=OFF','-DBUILD_STATIC=OFF','-DUSE_DISCORD_RPC=OFF')
 Run $cmake '-S' $core '-B' $obj '-G' 'Ninja' "-DCMAKE_MAKE_PROGRAM=$ninja" "-DCMAKE_TOOLCHAIN_FILE=$toolchain" @flags
 Run $cmake '--build' $obj '--target' 'mgba_libretro' '--parallel' '6'
 $so=Join-Path $dir "emerald_duo_1_2_2_$($sha.Substring(0,12))_libretro_android.so"
 Run $strip '--strip-unneeded' '-o' $so (Join-Path $obj 'mgba_libretro.so')
 Run $javac '-encoding' 'UTF-8' '-source' '8' '-target' '8' '-bootclasspath' $androidJar '-d' "$dir/classes" 'app/Play.java' 'app/Field.java' 'app/Wire.java'
 Run $jar 'cf' "$dir/classes.jar" '-C' "$dir/classes" 'org'
 Run "$bt/d8.bat" '--min-api' '28' '--lib' $androidJar '--output' $dir "$dir/classes.jar"
 Run "$bt/aapt2.exe" 'link' '-o' "$dir/raw.apk" '-I' $androidJar '--manifest' 'app/AndroidManifest.xml' '-A' "$gen/assets"
 Run $venv 'tools/assemble.py' 'pack' '--gen' $gen '--apkin' "$dir/raw.apk" '--apkout' "$dir/unsigned.apk" '--dex' "$dir/classes.dex"
 Run "$bt/zipalign.exe" '-f' '-P' '16' '4' "$dir/unsigned.apk" "$dir/aligned.apk"
 $ks=Join-Path $build 'local-only.keystore'
 if (!(Test-Path $ks)) {
  Run $keytool '-genkeypair' '-keystore' $ks '-storepass' 'localbuild' '-alias' 'emerald-duo' '-dname' 'CN=Local Emerald Duo Build' '-keyalg' 'RSA' '-keysize' '2048' '-validity' '10000'
 }
 $apk=Join-Path $dir 'EmeraldDuoGuide.apk'
 Run "$bt/apksigner.bat" 'sign' '--ks' $ks '--ks-pass' 'pass:localbuild' '--v4-signing-enabled' 'false' '--out' $apk "$dir/aligned.apk"
 Run "$bt/apksigner.bat" 'verify' $apk
 $apkHash=FileHash $apk
 $coreHash=FileHash $so
 Write-Host "$apkHash  $apk"
 Write-Host "$coreHash  $so"
 if ($BuildOnly -or (Read-Host 'Install local build on an explicitly selected Retroid? Type INSTALL to continue') -cne 'INSTALL') { return }
 Run $Adb 'devices' '-l'
 if (!$Serial) { $Serial=Read-Host 'Enter the Android device serial exactly' }
 if ($Serial -notmatch '^[A-Za-z0-9_.:-]+$') { throw 'Invalid Android serial.' }
 $state=(Run $Adb '-s' $Serial 'get-state').Trim()
 if ($state -ne 'device') { throw 'Selected device is not authorized.' }
 $model=(Run $Adb '-s' $Serial 'shell' 'getprop' 'ro.product.model').Trim()
 if ($model -notmatch 'Retroid.*Duo') { throw "Expected a Retroid Duo, not $model." }
 $abi=(Run $Adb '-s' $Serial 'shell' 'getprop' 'ro.product.cpu.abilist').Trim()
 if ($abi -notmatch 'arm64-v8a') { throw 'An arm64 Android device is required.' }
 $retro=(Run $Adb '-s' $Serial 'shell' 'pm' 'path' 'com.retroarch')
 if ($retro -notmatch '^package:') { throw 'Install the com.retroarch arm64 Android package first.' }
 $coreRemote="/sdcard/RetroArch/downloads/$(Split-Path $so -Leaf)"
 $romRemote="/sdcard/RetroArch/emerald-duo/Emerald-$($sha.Substring(0,12)).gba"
 Write-Host "This will install org.emeraldduo.fieldguide on $model ($Serial) and stage:"
 Write-Host $coreRemote
 Write-Host $romRemote
 if ((Read-Host 'Confirm by typing that serial again') -cne $Serial) { throw 'Cancelled; nothing installed.' }
 function Stage([string]$file,[string]$dest,[string]$expected) {
  $known=(Run $Adb '-s' $Serial 'shell' "if [ -f '$dest' ]; then sha256sum '$dest'; fi")
  if ($known) {
    if (($known -split '[ ]+')[0] -ne $expected) { throw "An unrelated file already exists at $dest. Nothing overwritten." }
    return
  }
  Run $Adb '-s' $Serial 'push' $file $dest
  $got=(Run $Adb '-s' $Serial 'shell' 'sha256sum' $dest)
  if (($got -split '[ ]+')[0] -ne $expected) { throw "Device hash does not match local file: $dest" }
 }
 Run $Adb '-s' $Serial 'shell' 'mkdir' '-p' '/sdcard/RetroArch/downloads' '/sdcard/RetroArch/emerald-duo'
 Stage $so $coreRemote $coreHash
 Stage $Rom $romRemote $sha
 Run $Adb '-s' $Serial 'install' '-r' $apk
 Write-Host '1. RetroArch > Load Core > Install or Restore a Core. Open the exact staged file above.'
 Write-Host "   Local core SHA-256: $coreHash. Keep verification enabled and approve only the exact file you built."
 Write-Host '2. Open Emerald Duo Guide once to put it on the lower screen.'
 Write-Host '3. In RetroArch, select the new core, then Load Content and choose the staged ROM above.'
} catch {
 Write-Error -ErrorAction Continue $_
 exit 1
}

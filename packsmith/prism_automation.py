"""Guarded Windows accessibility adapter for Prism's official downloader."""
import base64,json,os,re,subprocess,time
from pathlib import Path
from . import prism,bridge

# No coordinate clicks or injected keystrokes. Fail closed if UIA cannot identify
# the target, controls, search transition, version or exact review.
SCRIPT=r'''
$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class PacksmithOwner {
 [DllImport("user32.dll")] public static extern IntPtr GetWindow(IntPtr h, uint cmd);
}
"@
$cfg=ConvertFrom-Json $env:PACKSMITH_PRISM_JOB
$root=[System.Windows.Automation.AutomationElement]::RootElement
$desc=[System.Windows.Automation.TreeScope]::Descendants
$children=[System.Windows.Automation.TreeScope]::Children
$cond=[System.Windows.Automation.Condition]::TrueCondition
$deadline=[DateTime]::UtcNow.AddSeconds(100)
$step='Prism-Verbindung'
function Wait-Control($fn) {
 $end=[DateTime]::UtcNow.AddSeconds(20)
 while([DateTime]::UtcNow -lt $end -and [DateTime]::UtcNow -lt $deadline) {
  $r=& $fn
  if($null -ne $r){return $r}
  Start-Sleep -Milliseconds 250
 }
 throw 'Bedienelement oder Antwort nicht gefunden.'
}
function Find-One($parent,$id,$names,$type) {
 $matches=@($parent.FindAll($desc,$cond) | Where-Object {
  $c=$_.Current
  (-not $c.IsOffscreen) -and (@($type) -contains $c.ControlType.ProgrammaticName.Replace('ControlType.','')) -and
  (($id -ne '' -and ($c.AutomationId -eq $id -or $c.AutomationId.EndsWith('.'+$id))) -or ($names -ccontains $c.Name))
 })
 if($matches.Count -eq 1){return $matches[0]}
 return $null
}
function Pat($el,$pattern) {
 if($null -eq $el -or -not $el.Current.IsEnabled){throw 'Control disabled or absent.'}
 $obj=$null
 if(-not $el.TryGetCurrentPattern($pattern,[ref]$obj)){throw 'Accessibility pattern unavailable.'}
 return $obj
}
function Invoke-Control($el){(Pat $el ([System.Windows.Automation.InvokePattern]::Pattern)).Invoke()}
function Select-Control($el){(Pat $el ([System.Windows.Automation.SelectionItemPattern]::Pattern)).Select()}
function Windows {return @($root.FindAll($children,$cond) | Where-Object {$_.Current.ProcessId -eq $prismPid -and -not $_.Current.IsOffscreen})}
function Owned($el,$owner) {
 if($el.Current.ProcessId -ne $prismPid){return $false}
 $h=[IntPtr]$el.Current.NativeWindowHandle;$target=[IntPtr]$owner.Current.NativeWindowHandle
 if($h -eq [IntPtr]::Zero -or $target -eq [IntPtr]::Zero -or $h -eq $target){return $false}
 for($i=0;$i -lt 8;$i++){
  $h=[PacksmithOwner]::GetWindow($h,4)
  if($h -eq $target){return $true}
  if($h -eq [IntPtr]::Zero){break}
 }
 return $false
}
function Owned-Window($owner,$titles) {
 $w=@(Windows | Where-Object {(Owned $_ $owner) -and $titles -ccontains $_.Current.Name})
 if($w.Count -eq 1){return $w[0]}
 return $null
}
function Assert-Clean($owner) {
 if(@(Windows | Where-Object {Owned $_ $owner}).Count -ne 0){throw 'Unexpected dialog or warning; manual review required.'}
}
function Items($el,$kind) {
 if($null -eq $el){throw 'List inaccessible.'}
 return @($el.FindAll($children,$cond) | Where-Object {(@($kind) -contains $_.Current.ControlType.ProgrammaticName.Replace('ControlType.',''))})
}
function Combo($el) {
 $p=$null
 if($null -eq $el){throw 'Version control unavailable.'}
 if($el.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern,[ref]$p) -and -not [string]::IsNullOrWhiteSpace($p.Current.Value)){return $p.Current.Value}
 $p=$null
 if($el.TryGetCurrentPattern([System.Windows.Automation.SelectionPattern]::Pattern,[ref]$p)){
  $s=@($p.Current.GetSelection());if($s.Count -eq 1){return $s[0].Current.Name}
 }
 throw 'Selected version inaccessible.'
}
try {
 $process=Wait-Control {$processes=@(Get-Process | Where-Object {try {$_.Path -and [IO.Path]::GetFullPath($_.Path).Equals([IO.Path]::GetFullPath($cfg.executable),[StringComparison]::OrdinalIgnoreCase)}catch{$false}});if($processes.Count -gt 1){throw 'Mehrere verbundene Prism-Prozesse.'};if($processes.Count -eq 1){$processes[0]}}
 $prismPid=$process.Id
 $step='Zielinstanz finden'
 $target=Wait-Control {$w=@(Windows | Where-Object {$cfg.titles -ccontains $_.Current.Name});if($w.Count -eq 1){$w[0]}}
 Assert-Clean $target
 $step='Mods-Seite öffnen'
 $mods=Find-One $target '' @('Mods') @('ListItem','TreeItem','TabItem')
 if($null -ne $mods){Select-Control $mods}
 $step='Download-Button finden'
 $download=Wait-Control {Find-One $target 'actionDownloadItem' @('Download Mods','Mods herunterladen') 'Button'}
 Assert-Clean $target
 Invoke-Control $download
 $step='Download-Dialog öffnen'
 $dialog=Wait-Control {Owned-Window $target @('Download mods','Download Mods','Mods herunterladen')}
 $step='CurseForge auswählen'
 $provider=Wait-Control {Find-One $dialog '' @('CurseForge') @('ListItem','TreeItem','TabItem')}
 Select-Control $provider
 $step='CurseForge-Suchfeld finden'
 $search=Wait-Control {Find-One $dialog 'searchEdit' @() 'Edit'}
 $step='Suchergebnisliste finden'
 $list=Wait-Control {Find-One $dialog 'packView' @() @('List','Tree','DataGrid')}
 $step='Bestätigungsbutton finden'
 $review=Wait-Control {Find-One $dialog '' @('Review and confirm','Überprüfen und bestätigen','Prüfen und bestätigen') 'Button'}
 if($review.Current.IsEnabled){throw 'Existing selection in dialog.'}
 $selected=@()
 foreach($want in $cfg.wanted){
  $step='Projekt suchen (CurseForge-ID '+$want.id+')'
  Assert-Clean $dialog
  $before=@(Items $list @('ListItem','TreeItem','DataItem') | ForEach-Object {$_.Current.Name})
  if($before.Count -eq 1 -and $before[0] -ceq $want.name){throw 'Cannot distinguish new and stale result.'}
  $value=Pat $search ([System.Windows.Automation.ValuePattern]::Pattern)
  if($value.Current.IsReadOnly){throw 'Read-only search.'}
  $value.SetValue('#'+$want.id)
  # Qt may emit textChanged but not textEdited on UIA SetValue. The ordinary
  # sort-selection handler also triggers a search; use it only if exposed.
  $sort=Find-One $dialog 'sortByBox' @() 'ComboBox'
  if($null -ne $sort){
   $exp=$null
   if($sort.TryGetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern,[ref]$exp)){
    $old=Combo $sort;$exp.Expand()
    $options=@($sort.FindAll($desc,$cond) | Where-Object {$_.Current.ControlType.ProgrammaticName -eq 'ControlType.ListItem' -and $_.Current.Name -cne $old -and -not $_.Current.IsOffscreen})
    if($options.Count -gt 0){Select-Control $options[0]}else{$exp.Collapse()}
   }
  }
  $row=Wait-Control {$items=@(Items $list @('ListItem','TreeItem','DataItem'));if($items.Count -eq 1 -and $items[0].Current.Name -ceq $want.name -and $value.Current.Value -ceq ('#'+$want.id)){$items[0]}}
  $step='Passende Projektversion prüfen (CurseForge-ID '+$want.id+')'
  Select-Control $row
  $choose=Wait-Control {$x=Find-One $dialog 'resourceSelectionButton' @() 'Button';if($null -ne $x -and $x.Current.IsEnabled -and @('Select mod for download','Mod zum Download auswählen','Mod zum Herunterladen auswählen') -ccontains $x.Current.Name){$x}}
  $version=Wait-Control {$v=Find-One $dialog 'versionSelectionBox' @() 'ComboBox';if($null -ne $v){$t=Combo $v;if(-not [string]::IsNullOrWhiteSpace($t) -and $t -notmatch '(?i)invalid|no version|no valid|keine|loading|installed|installiert'){$t}}}
  if([string]::IsNullOrWhiteSpace($version) -or $version -match '(?i)invalid|no version|no valid|keine|loading|installed|installiert'){throw 'No valid version exposed.'}
  Assert-Clean $dialog
  if($value.Current.Value -cne ('#'+$want.id)){throw 'Search changed.'}
  Invoke-Control $choose
  $null=Wait-Control {$x=Find-One $dialog 'resourceSelectionButton' @() 'Button';if($null -ne $x -and @('Deselect mod for download','Mod vom Download abwählen','Mod zum Download abwählen') -ccontains $x.Current.Name){$x}}
  $selected+=$want.name
 }
 if($selected.Count -eq 0){throw 'No verified selection.'}
 $step='Download-Auswahl überprüfen'
 Assert-Clean $dialog
 Invoke-Control $review
 $confirm=Wait-Control {Owned-Window $dialog @('Confirm mods selection','Confirm mods to download','Modauswahl bestätigen','Mod-Auswahl bestätigen')}
 # The review must contain exactly the chosen projects and no additional
 # dependency tree or existing filenames. Anything else stays visible in Prism.
 $step='Dateinamen und Herkunft im Review prüfen'
 $tree=Wait-Control {Find-One $confirm 'modTreeWidget' @() 'Tree'}
 $roots=@(Items $tree 'TreeItem');if($roots.Count -ne 1){throw 'Review tree inaccessible.'}
 $items=@(Items $roots[0] 'TreeItem');if($items.Count -ne $selected.Count){throw 'Additional dependencies or unexpected selection; review manually.'}
 $names=@();$files=@()
 foreach($item in $items){
  $n=$item.Current.Name
  if($selected -cnotcontains $n -or $names -ccontains $n){throw 'Unexpected project.'}
  $names+=$n
  $toggle=Pat $item ([System.Windows.Automation.TogglePattern]::Pattern)
  if($toggle.Current.ToggleState -ne [System.Windows.Automation.ToggleState]::On){throw 'Unchecked project.'}
  $detail=@(Items $item 'TreeItem' | ForEach-Object {$_.Current.Name})
  $fn=@($detail | Where-Object {$_ -match '^(Filename|Dateiname): (.+\.jar)$'})
  if($fn.Count -ne 1){throw 'Filename not visible.'}
  $filename=$fn[0] -replace '^(Filename|Dateiname): ',''
  if($filename -notmatch '^[^/\\:<>"|?*\x00-\x1f]{1,240}\.jar$' -or $filename.StartsWith('.') -or $cfg.existing -contains $filename -or $files -contains $filename){throw 'Unsafe or existing filename.'}
  $files+=$filename
  if(-not ($detail -contains 'Provider: CurseForge' -or $detail -contains 'Anbieter: CurseForge')){throw 'Unexpected provider.'}
 }
 Assert-Clean $confirm
 $step='Geprüfte Auswahl in Prism bestätigen'
 Invoke-Control (Find-One $confirm '' @('OK') 'Button')
 @{state='submitted';message='Prism download approved; local verification pending.'} | ConvertTo-Json -Compress
}catch{
 @{state='manual';message=($step+': '+$_.Exception.Message)} | ConvertTo-Json -Compress
}
'''

def available():return os.name=='nt'
def encoded(script=SCRIPT):return base64.b64encode(script.encode('utf-16-le')).decode('ascii')

def job_payload(connection,instance,rows):
    current,obj,_=bridge.read_record(connection,instance)
    if not current.id.startswith('packsmith-'):raise ValueError('Automatik nur in einer Packsmith-Zielinstanz.')
    if len([i for i in prism.instances(connection) if i.name.casefold()==current.name.casefold()])!=1:raise ValueError('Instanzname ist nicht eindeutig.')
    if any(prism.ini_value(current.folder/'instance.cfg',k).lower()=='true' for k in ('OverrideModDownloadLoaders','OverrideModDownloadVersions')):raise ValueError('Benutzerdefinierte Downloadfilter; manuell prüfen.')
    exe=connection.command()[0]
    if Path(exe).name.casefold() not in ('prismlauncher.exe','prismlauncher'):raise ValueError('Prism-Programmdatei nicht eindeutig.')
    known={x['token']:x for x in obj['wanted']};wanted=[];names=set()
    for row in rows:
        token=row.get('token','')
        if row.get('ok') or token not in known or not re.fullmatch(r'cf:[0-9]{1,10}',token):continue
        name=prism.project_display_name(token,{token:known[token]['name']})
        if name.startswith('Unbekanntes ') or name.casefold() in names:continue
        names.add(name.casefold());wanted.append({'id':token[3:],'name':name})
    existing=[p.name for p in prism.safe_dir(current.game/'mods').iterdir() if p.suffix.lower()=='.jar']
    return current,dict(executable=exe,titles=['Console window for '+current.name,'Konsolenfenster für '+current.name],wanted=wanted,existing=existing)

def automate(connection,instance,rows,cancel,progress=lambda s:None):
    if not available():return 'Automatische Prism-Steuerung ist nur unter Windows verfügbar.'
    if cancel.is_set():return 'Automatik gestoppt.'
    current,payload=job_payload(connection,instance,rows)
    if not payload['wanted']:return 'Keine eindeutig benannten CurseForge-IDs. Bitte offene Mods in Prism prüfen.'
    progress('Prism-Oberfläche und passende Versionen prüfen…')
    powershell=Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
    if not powershell.is_file():return 'Windows-Bedienungsschnittstelle nicht verfügbar.'
    env=os.environ.copy();env['PACKSMITH_PRISM_JOB']=json.dumps(payload,ensure_ascii=True)
    proc=subprocess.Popen([str(powershell),'-NoLogo','-NoProfile','-NonInteractive','-EncodedCommand',encoded()],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),shell=False)
    deadline=time.monotonic()+115
    try:
        while True:
            if cancel.is_set() or time.monotonic()>=deadline:
                proc.kill();proc.communicate(timeout=5)
                return 'Automatik gestoppt oder Zeitlimit erreicht. Bereits in Prism bestätigte Downloads können weiterlaufen.'
            try:out,_=proc.communicate(timeout=.25);break
            except subprocess.TimeoutExpired:continue
    finally:
        if proc.poll() is None:proc.kill()
    try:result=json.loads(out.decode('utf-8-sig',errors='replace').strip().splitlines()[-1])
    except (ValueError,IndexError):return 'Prism-Oberfläche konnte nicht eindeutig geprüft werden. Manuelle Fortsetzung möglich.'
    if not isinstance(result,dict) or result.get('state')!='submitted':return 'Automatik angehalten: '+str(result.get('message','Unbekannter Dialog') if isinstance(result,dict) else 'Unbekannter Dialog')[:300]
    progress('Prism lädt; Dateien und Metadaten werden geprüft…')
    end=time.monotonic()+45
    gate=bridge.StableChanges(None);tokens={'cf:'+x['id'] for x in payload['wanted']}
    while not cancel.is_set() and time.monotonic()<end:
        stamp=bridge.download_stamp(connection,current)
        if gate.observe(stamp):
            _,checked,issues,_,_=bridge.review(connection,current)
            if bridge.download_stamp(connection,current)==stamp:
                gate.accept(stamp)
                if tokens.issubset({x['token'] for x in checked if x['ok']}) and not issues:return 'Automatische Downloads anhand lokaler Prism-Metadaten verifiziert.'
        cancel.wait(2)
    return 'Prism-Download ausgelöst; noch nicht vollständig lokal verifiziert. Erneut prüfen.'

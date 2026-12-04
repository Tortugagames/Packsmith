import os,subprocess,tempfile,threading,unittest
from pathlib import Path
from unittest.mock import patch
from packsmith import prism,prism_automation as auto

class AutomationTests(unittest.TestCase):
    def test_payload_and_manual_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve();(root/'instances').mkdir();(root/'prismlauncher.cfg').write_text('InstanceDir=instances\n')
            c=prism.Connection('',str(root),str(root/'instances'))
            wanted=[{'token':'cf:289412','name':'FTB Quests','ok':False},{'token':'cf:123','name':'Unbekanntes CurseForge-Projekt','ok':False},{'token':'another','name':'Another','ok':False}]
            plan=prism.Plan('Pack','1.21.1','neoforge','21.1.100',(),())
            i=prism.create(c,plan,bridge_missing=wanted)
            with patch.object(prism.Connection,'command',return_value=['C:/Prism/prismlauncher.exe']):
                _,payload=auto.job_payload(c,i,wanted)
                self.assertEqual(payload['wanted'],[{'id':'289412','name':'FTB Quests'}])
            with patch.object(auto,'available',return_value=False),patch.object(auto.subprocess,'Popen') as launch:
                self.assertIn('Windows',auto.automate(c,i,wanted,threading.Event()));launch.assert_not_called()
            with patch.object(auto,'available',return_value=True),patch.object(auto.subprocess,'Popen') as launch:
                stop=threading.Event();stop.set()
                self.assertIn('gestoppt',auto.automate(c,i,wanted,stop));launch.assert_not_called()
    @unittest.skipUnless(os.name=='nt','Windows PowerShell parser')
    def test_powershell_syntax(self):
        exe=Path(os.environ['SystemRoot'])/'System32'/'WindowsPowerShell'/'v1.0'/'powershell.exe'
        script="$s=[Text.Encoding]::Unicode.GetString([Convert]::FromBase64String($env:PACKSMITH_TEST_SCRIPT)); $tokens=$null; $errors=$null; [void][System.Management.Automation.Language.Parser]::ParseInput($s,[ref]$tokens,[ref]$errors); if($errors.Count){$errors | Out-String;exit 1}"
        env={**os.environ,'PACKSMITH_TEST_SCRIPT':auto.encoded()}
        result=subprocess.run([str(exe),'-NoProfile','-NonInteractive','-EncodedCommand',auto.encoded(script)],env=env,capture_output=True,timeout=20)
        self.assertEqual(result.returncode,0,result.stdout.decode(errors='replace')+result.stderr.decode(errors='replace'))

"""Exercise the shipped PowerShell/.NET installer without starting a game."""
import base64,gzip,json,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
from beta_bundle import digest
ROOT=Path(__file__).resolve().parents[1]
POWERSHELL=Path(os.environ.get('SystemRoot','C:/Windows'))/'System32/WindowsPowerShell/v1.0/powershell.exe'

@unittest.skipUnless(POWERSHELL.exists(),'Windows PowerShell 5.1 is required')
class WindowsInstaller(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.base=Path(self.temp.name)
  self.game=self.base/'unmodified re3';self.package=self.base/'Beta III Ω'
  for p in ('models/gta3.img','models/gta3.dir','data/gta3.dat','anim/ped.ifp','re3.exe'):
   target=self.game/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b'')
  (self.package/'setup').mkdir(parents=True)
  for name in ('AssetInstaller.cs','Setup.ps1'):shutil.copyfile(ROOT/'utils/windows-release'/name,self.package/'setup'/name)
  self.harness=self.base/'harness.ps1'
  self.harness.write_text('''param($Installer,$Root,$Game,$Action)
$ErrorActionPreference='Stop'
try {
 Add-Type -Path $Installer -ReferencedAssemblies System.Web.Extensions,System.IO.Compression
 if($Action -eq 'resolve') { [BetaAssetInstaller]::ResolveGameData($Game) }
 else { [BetaAssetInstaller]::Install($Root,$Game) }
} catch { Write-Output $_.Exception.ToString(); exit 1 }
''')
 def fixture(self,actual=b'KEEP-alt',operations=None,expected=b'KEEP-new'):
  (self.game/'source.dat').write_bytes(actual)
  bundle=self.package/'beta-assets';bundle.mkdir(exist_ok=True)
  operations=operations if operations is not None else [[0,4],base64.b64encode(b'-new').decode()]
  payload=gzip.compress(json.dumps({'operations':operations}).encode());(bundle/'patch.gz').write_bytes(payload)
  row=dict(path='data/result.dat',base='source.dat',base_sha256=digest(b'KEEP-original'),asset='patch.gz',size=len(expected),sha256=digest(expected))
  (bundle/'manifest.json').write_text(json.dumps(dict(version=2,files=[row],archives=[])))
 def call(self,action='install',game=None):
  return subprocess.run([str(POWERSHELL),'-NoProfile','-NonInteractive','-File',str(self.harness),'-Installer',str(self.package/'setup/AssetInstaller.cs'),'-Root',str(self.package),'-Game',str(game or self.game),'-Action',action],capture_output=True,text=True)
 def test_unmodified_re3_executable_subfolder_and_parent_are_resolved(self):
  for p in (self.game,self.game/'re3.exe',self.game/'models',self.base):
   result=self.call('resolve',p);self.assertEqual(result.returncode,0,result.stdout+result.stderr)
   self.assertIn(str(self.game),result.stdout)
  self.assertFalse((self.game/'gta3.exe').exists())
 def test_unused_source_differences_are_accepted_only_for_exact_output(self):
  self.fixture();before=(self.game/'source.dat').read_bytes();result=self.call()
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)
  self.assertEqual((self.package/'data/result.dat').read_bytes(),b'KEEP-new')
  self.assertEqual((self.game/'source.dat').read_bytes(),before)
  self.assertTrue((self.package/'.beta-assets-ready').exists())
 def test_incompatible_source_preserves_installed_files(self):
  self.fixture(b'FAIL-alt');(self.package/'data').mkdir();target=self.package/'data/result.dat';target.write_bytes(b'existing')
  result=self.call();self.assertNotEqual(result.returncode,0)
  self.assertIn('No installed assets were changed',result.stdout)
  self.assertEqual(target.read_bytes(),b'existing');self.assertFalse((self.package/'.beta-assets-ready').exists())
 def test_missing_source_ranges_fail_before_promotion(self):
  self.fixture(b'X');result=self.call();self.assertNotEqual(result.returncode,0)
  self.assertFalse((self.package/'data/result.dat').exists());self.assertIn('source ranges',result.stdout)
 def test_self_contained_patch_does_not_require_unused_base_file(self):
  self.fixture(operations=[base64.b64encode(b'KEEP-new').decode()]);(self.game/'source.dat').unlink()
  result=self.call();self.assertEqual(result.returncode,0,result.stdout+result.stderr)
 def test_prepare_only_updates_source_path_and_preserves_preferences(self):
  self.fixture();ini=self.package/'re3betamod.ini';ini.write_text('[BetaExperience]\nWeaponTextures=0\n[Game]\nDataPath=missing\nOther=kept\n')
  result=subprocess.run([str(POWERSHELL),'-NoProfile','-NonInteractive','-File',str(self.package/'setup/Setup.ps1'),'-GameData',str(self.game/'re3.exe'),'-PrepareOnly','-NonInteractive'],capture_output=True,text=True)
  self.assertEqual(result.returncode,0,result.stdout+result.stderr)
  text=ini.read_text(encoding='utf-16');self.assertIn('WeaponTextures=0',text);self.assertIn('Other=kept',text)
  self.assertIn('DataPath='+str(self.game),text)
 def test_overlapping_source_and_package_are_rejected(self):
  self.fixture();inside=self.package/'source';shutil.copytree(self.game,inside);result=self.call(game=inside)
  self.assertNotEqual(result.returncode,0);self.assertIn('outside one another',result.stdout)

if __name__=='__main__':unittest.main()

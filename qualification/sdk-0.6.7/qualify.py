#!/usr/bin/env python3
"""SDK 0.6.7 migration probe. Local checks never imply Shellnet qualification."""
import argparse,datetime,hashlib,json,os,shutil,subprocess,time,tarfile,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROJECTS=[
 ('bounty-escrow','avm-bounty-escrow','.', ['contracts/escrow','contracts/receiver'], True),
 ('revenue-hub','avm-revenue-hub','.', ['contracts/vault','contracts/receiver','contracts/audit'],True),
 ('vesting-streams','avm-vesting-streams','.', ['contracts/vesting','contracts/receiver'],True),
 ('procurement-council','avm-procurement-council','.', ['contracts/council','contracts/receiver'],True),
 ('subscription-hub','avm-subscription-hub','.', ['contracts/hub','contracts/receiver'],True),
 ('vault-amm','avm-vault-amm','examples/vault-amm',['contracts/amm','contracts/receiver'],False),
 ('multisig-treasury','avm-multisig-treasury','examples/multisig-treasury',['contracts/treasury','contracts/payee'],False),
 ('lending-market','avm-lending-market','examples/lending-market',['contracts/lending','contracts/payee'],False),
]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(cmd,log,cwd,env,timeout=360):
 start=time.monotonic()
 with log.open('w') as out:
  try:r=subprocess.run([str(s) for s in cmd],cwd=cwd,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=timeout);rc=r.returncode
  except subprocess.TimeoutExpired:out.write('\nprobe timeout\n');rc=124
 return {'command':[str(s) for s in cmd],'exit_code':rc,'elapsed_seconds':round(time.monotonic()-start,3),'log':log.name,'log_sha256':sha(log)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--sdk',type=Path,required=True);p.add_argument('--sources',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--projects',nargs='+',choices=[row[0] for row in PROJECTS]);p.add_argument('--adapt-std-runtime',action='store_true');p.add_argument('--explicit-resources',action='store_true',help='Probe with explicit unmeasured resources in disposable consumers');a=p.parse_args()
 sdk=a.sdk.resolve();sources=a.sources.resolve();work=a.work.resolve();out=a.output.resolve()
 manifest=json.loads((sdk/'BUILD-MANIFEST.json').read_text())
 if manifest.get('release_tag')!='avm-dev-9771f1638e96-sdk-6adc85f1ff37' or manifest.get('bundle_version')!='0.6.7':raise ValueError('SDK must be the pinned official 0.6.7 release')
 if sha(sdk/'profiles/wasmtime-release-profile.v1')!=manifest['wasmtime_profile_sha256']:raise ValueError('SDK profile digest mismatch')
 work.mkdir();out.mkdir(parents=True)
 env=os.environ.copy();env['PATH']=str(Path.home()/'.cargo/bin')+':'+env.get('PATH','');env['RUSTUP_TOOLCHAIN']='1.99.1'
 rows=[]
 for name,repo,rel,contracts,vendored in PROJECTS:
  if a.projects and name not in a.projects:continue
  original=sources/repo;source=original/rel;consumer=work/name;dest=consumer/'project'
  shutil.copytree(source,dest,ignore=shutil.ignore_patterns('.git','target','.tooling','__pycache__','registry.tar.xz'))
  archive=original/'vendor/registry.tar.xz'
  if archive.exists():
   with tarfile.open(archive) as packed:packed.extractall(dest,filter='data')
  revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=original,text=True).strip()
  if vendored:
   guest=dest/'vendor/avm-contract-sdk';shutil.rmtree(guest);shutil.copytree(sdk/'crates/avm-contract-sdk',guest)
   c=guest/'Cargo.toml';s=c.read_text().replace('edition.workspace = true','edition = "2021"').replace('rust-version.workspace = true','rust-version = "1.99.1"').replace('license-file.workspace = true','license-file = "LICENSE.md"');c.write_text(s)
  else:
   # The example's existing ../../../../crates path resolves here.
   nested=consumer/'examples'/name;nested.parent.mkdir(parents=True);dest.rename(nested);dest=nested
   shutil.copytree(sdk/'crates',consumer/'crates')
   for f in ['Cargo.toml','Cargo.lock','LICENSE.md','rust-toolchain.toml']:shutil.copy2(sdk/f,consumer/f)
   if name=='lending-market':
    shutil.copytree(sdk/'examples/wallet',consumer/'examples/wallet');shutil.copy2(dest/'scripts/sdk065-wallet-memory.json',consumer/'examples/wallet/avm-memory.json')
  if a.adapt_std_runtime and name in ['subscription-hub','vault-amm','multisig-treasury']:
   for package in contracts:
    code=dest/package/'src/lib.rs';text=code.read_text()
    text=text.replace('#![cfg_attr(target_arch = "wasm32", no_std)]\n','').replace(', no_std)]', ')]')
    text=re.sub(r'(?:#\[[^\n]+\]\n)+mod rt;\n','',text)
    text=re.sub(r'#\[cfg\([^\n]+\)\]\n#\[global_allocator\]\nstatic ALLOCATOR: [^\n]+;\n','',text)
    text=re.sub(r'#\[cfg\([^\n]+\)\]\n#\[panic_handler\]\nfn panic\([^\n]+\n    core::arch::wasm32::unreachable\(\)\n}\n','',text)
    code.write_text(text)
  # Consumer metadata is pinned; no original checkout or historical evidence is changed.
  (dest/'rust-toolchain.toml').write_text('[toolchain]\nchannel="1.99.1"\nprofile="minimal"\n')
  row={'project':name,'repository':'h2so4nackl-code/'+('avm-sdk' if not vendored else repo),'source_revision':revision,'source_path':rel,'sdk_tag':'avm-dev-9771f1638e96-sdk-6adc85f1ff37','consumer':str(dest),'shellnet':'not_attempted','checks':[]}
  native=run(['cargo','test','--locked','--workspace','--manifest-path',dest/'Cargo.toml'],out/(name+'-native.log'),dest,env);row['checks'].append(native)
  for contract in contracts:
   manifest=dest/contract/'Cargo.toml'
   if not manifest.exists():row['checks'].append({'contract':contract,'error':'configured manifest missing'});continue
   if a.explicit_resources and '[build]' not in (manifest.parent/'avm-contract.toml').read_text() and not (manifest.parent/'avm-memory.json').exists():
    with (manifest.parent/'avm-contract.toml').open('a') as configured:configured.write('\n[build]\nstack_bytes = 32768\narena_bytes = 262144\nmax_memory_bytes = 524288\n')
   record=run([sdk/'bin/avm-contract-build','build','--manifest-path',manifest],out/(name+'-'+Path(contract).name+'-build.log'),dest,env);record['contract']=contract;record['explicit_unmeasured_resource_probe']=a.explicit_resources
   if record['exit_code']==0:
    artifacts=manifest.parent/'target/avm';record['artifacts']={f:{'sha256':sha(artifacts/f),'bytes':(artifacts/f).stat().st_size} for f in ['contract.wasm','contract.acab','contract.descriptor']}
    record['deployment_marker_absent']=not (artifacts/'NOT-FOR-DEPLOYMENT').exists()
   row['checks'].append(record)
  row['local_status']='passed' if all(c.get('exit_code')==0 and c.get('deployment_marker_absent',True) for c in row['checks']) else 'needs_migration'
  rows.append(row);(out/'results.json').write_text(json.dumps({'format':'avm-sdk067-migration-probe/v1','recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sdk_profile_sha256':sha(sdk/'profiles/wasmtime-release-profile.v1'),'projects':rows},indent=2)+'\n')
  print(name,row['local_status'],flush=True)
 return 2 if any(row['local_status']!='passed' for row in rows) else 0
if __name__=='__main__':raise SystemExit(main())

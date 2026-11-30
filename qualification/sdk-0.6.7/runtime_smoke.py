#!/usr/bin/env python3
"""Local init/owner-admission smoke. No network and no claim of financial qualification."""
import argparse,importlib.util,json,subprocess,tempfile
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--sdk',type=Path,required=True);p.add_argument('--project',type=Path,required=True);p.add_argument('--kind',choices=['procurement-council','subscription-hub','vault-amm','multisig-treasury'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();sdk=a.sdk.resolve();project=a.project.resolve();records=[]
 spec=importlib.util.spec_from_file_location('journey',project/'scripts/e2e.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 with tempfile.TemporaryDirectory(prefix='avm067-init-') as temp:
  def run(action,**kwargs):
   cmd=[sdk/'bin/avm-local-stand',action,'--state',Path(temp)/'state','--wasmtime-profile',sdk/'profiles/wasmtime-release-profile.v1']
   for k,v in kwargs.items():
    cmd.append('--'+k.replace('_','-'))
    if v is not True:cmd.append(str(v))
   result=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
   try:reply=json.loads(result.stdout)
   except ValueError:reply={'stdout':result.stdout}
   records.append({'action':action,'options':{k:str(v) for k,v in kwargs.items()},'exit_code':result.returncode,'result':reply,'stderr':result.stderr})
   return reply,result.returncode
  init,rc=run('init',dapp_id='11'*32);assert rc==0,init;keys=init['identities'];owner=keys['developer'];group=[owner,keys['package_owner'],keys['user']]
  if a.kind=='procurement-council':data=m.configuration(group);contract='council';method='procurement.status'
  elif a.kind=='subscription-hub':data=m.config(owner,'11'*32+':'+'22'*32);contract='hub';method='subscriptions.status'
  elif a.kind=='vault-amm':data=m.config(owner);contract='amm';method='vault.amm.status'
  else:data=m.init_data(group);contract='treasury';method='treasury.freeze'
  artifact=project/'contracts'/contract/'target/avm'
  options=dict(wasm=artifact/'contract.wasm',acab=artifact/'contract.acab',descriptor=artifact/'contract.descriptor',salt_hex='ab',owner_id=owner,init_json=json.dumps('0x'+data.hex()),block_time=1800000000,created_at=1800000000,expire_at=1800003600,fuel_fee_shells=100000)
  quote,rc=run('deploy',quote_address=True,**options);assert rc==0,quote
  address=quote['address'];fund,rc=run('fund-user',address=address,shells=100000000);assert rc==0,fund
  deploy,rc=run('deploy',**options);init_passed=rc==0
  call=None;call_rc=None
  if init_passed:
   call,call_rc=run('call',address=address,method=method,args_json='null',identity='developer',block_time=1800000001,created_at=1800000001,expire_at=1800003601,fuel_fee_shells=100000)
  outcome={'format':'avm067-local-admission-probe/v1','project':a.kind,'init_passed':init_passed,'call_exit_code':call_rc,'owner_call_passed':call_rc==0,'records':records,'scope':'init and one admission probe only; no network or financial-flow qualification'}
  a.output.write_text(json.dumps(outcome,indent=2)+'\n');print(a.kind,'init',init_passed,'call_exit',call_rc)
  return 0 if init_passed and call_rc==0 else 2
if __name__=='__main__':raise SystemExit(main())

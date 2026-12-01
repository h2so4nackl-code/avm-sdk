"""Reconcile public account snapshots without sending, signing or retrying anything."""
import argparse,copy,hashlib,json,pathlib
BASE=pathlib.Path(__file__).resolve().parent
OUT=BASE/'evidence/funding-recheck-20261201-153507'
def integer(x):
 if isinstance(x,bool) or not isinstance(x,(int,str)):raise ValueError('Expected exact nonnegative ledger integer')
 if isinstance(x,str) and not x.isdecimal():raise ValueError('Expected decimal ledger integer')
 n=int(x)
 if n<0:raise ValueError('Negative ledger value')
 return n

def compare(before,after,requested,local_model_rate=1):
 if before.get('address')!=after.get('address') or not before.get('address'):raise ValueError('Full account addresses differ or are missing')
 a,c=before['account'],after['account']
 if a.get('account_id')!=c.get('account_id') or a.get('account_id')!=before['address'].split(':')[1]:raise ValueError('Account IDs differ')
 if a.get('state')!='active' or c.get('state')!='active':raise ValueError('This reconciliation requires decoded Active accounts')
 previous=integer(a['balances'].get('2','0'));current=integer(c['balances'].get('2','0'));gross=integer(requested)
 lt_advanced=integer(c['last_trans_lt'])>integer(a['last_trans_lt']);net=current-previous
 result={'address':before['address'],'currency_id':2,'units':'raw AVM ECC2 ledger units; no currency conversion','before':previous,'after':current,'requested_mint':gross,'net_balance_change':net,'account_lt_advanced':lt_advanced,'status':('NET_INCREASE_CONFIRMED' if net>0 else 'NO_NET_INCREASE_OBSERVED') if lt_advanced else 'NO_NEW_ACCOUNT_STATE_CONFIRMED','gross_delivery_verified':False,'automatic_retry_authorized':False,'caution':'A balance threshold below the requested gross amount is not proof of no delivery. Net balances include possible rent/fees and other flows.'}
 if lt_advanced and integer(a['storage_bytes'])==integer(c['storage_bytes']) and integer(c['storage_last_paid'])>=integer(a['storage_last_paid']):
  elapsed=integer(c['storage_last_paid'])-integer(a['storage_last_paid']);model=integer(a['storage_bytes'])*integer(local_model_rate)*elapsed
  result['conditional_rent_model']={'storage_bytes':integer(a['storage_bytes']),'elapsed_seconds':elapsed,'rate':local_model_rate,'price_provenance':'SDK 0.6.7 documented LOCAL STAND rate, not independently verified live configuration','model_rent':model,'requested_less_net_change':gross-net,'arithmetic_remainder':previous+gross-model-current,'exact_arithmetic_match':previous+gross-model==current,'authoritative_live_fee_breakdown':False}
 return result

def self_test():
 addr='11'*32+':'+'22'*32
 a={'address':addr,'account':{'state':'active','account_id':'22'*32,'balances':{'2':'10'},'last_trans_lt':1,'storage_bytes':2,'storage_last_paid':1}}
 z=copy.deepcopy(a);z['account'].update(balances={'2':'60'},last_trans_lt=2,storage_last_paid=26)
 r=compare(a,z,100);assert r['status']=='NET_INCREASE_CONFIRMED' and r['conditional_rent_model']['exact_arithmetic_match'] and not r['gross_delivery_verified'] and not r['automatic_retry_authorized']
 z['account']['balances']['2']='0';r=compare(a,z,100);assert r['status']=='NO_NET_INCREASE_OBSERVED' and not r['gross_delivery_verified']
 z['account']['last_trans_lt']=1;z['account']['balances']['2']='999';assert compare(a,z,100)['status']=='NO_NEW_ACCOUNT_STATE_CONFIRMED'
 z['address']='33'*32+':'+'22'*32
 try:compare(a,z,100)
 except ValueError:pass
 else:raise AssertionError('Cross-DApp account comparison accepted')
 try:integer(1.5)
 except ValueError:pass
 else:raise AssertionError('Float accepted')
 try:integer('-1')
 except ValueError:pass
 else:raise AssertionError('Negative amount accepted')
 print('PASS: 6 read-only reconciliation regression checks')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--self-test',action='store_true');p.add_argument('--workspace',type=pathlib.Path,default=BASE);args=p.parse_args();BASE=args.workspace.resolve();OUT=BASE/'evidence/funding-recheck-20261201-153507'
 if args.self_test:self_test()
 else:
  old=BASE/'evidence/shellnet-rent-reconciliation';before=json.loads((old/'co-wallet-before.json').read_text());after=json.loads((old/'co-wallet-credited-1.json').read_text());pending=json.loads((old/'co-wallet-one-free-test-mint-pending.json').read_text());argv=pending['command'];mint_args=json.loads(argv[argv.index('--args-json')+1]);assert mint_args['destination']==before['address']
  result=compare(before,after,mint_args['amount']);result['source_snapshots']={n:hashlib.sha256((old/n).read_bytes()).hexdigest() for n in ('co-wallet-before.json','co-wallet-credited-1.json','co-wallet-one-free-test-mint-pending.json')};result['source_times']={'before':before['at'],'after':after['at']};result['original_mint_message_hash']=json.loads((old/'co-wallet-one-free-test-mint.json').read_text())['result']['outcome']['message_hash'];result['correction']='The prior no-recipient-credit wording is incorrect: the saved after snapshot already proves a net increase. Gross delivery/fee classification needs independent transaction or live-config proof; do not mint again.'
  OUT.mkdir(exist_ok=True);(OUT/'co-wallet-credit-correction.json').write_bytes((json.dumps(result,indent=2)+'\n').encode());print(json.dumps(result,indent=2))

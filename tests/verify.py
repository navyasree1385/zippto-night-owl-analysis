"""Recompute the 12 answers from raw files with the standard library only (no pandas, no cleaned files)."""
import csv, json, collections as C
from datetime import datetime as dt, timedelta as td
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'data/raw'
rows=lambda f:list(csv.DictReader(open(R/f)))
raw=rows('orders.csv'); city={s['store_id']:s['city'].title() for s in rows('stores.csv')}
night_stores={s['store_id']:city[s['store_id']] for s in rows('stores.csv') if s['night_enabled'].lower() in('true','1')}
ns=C.Counter(night_stores.values())
rc={int(list(r.values())[0]):float(list(r.values())[1]) for r in rows('cost_rider_by_hour.csv')}
grp={r['customer_id']:r['experiment_group'] for r in rows('experiment_assignment.csv')}
uniq={}
for r in raw:
    if r['is_test'].lower() not in('true','1'): uniq.setdefault(r['order_id'],r)
ref={k[:-2]:-float(r['gmv']) for k,r in uniq.items() if r['status']=='REFUNDED'}
D=[]
for k,r in uniq.items():
    if r['status']!='DELIVERED': continue
    t=dt.fromisoformat(r['created_at'].rstrip('Z'))+(td(hours=5,minutes=30) if r['created_at'].endswith('Z') else td())
    g,fee=float(r['gmv']),float(r['delivery_fee'])
    D.append(dict(c=r['customer_id'],city=city[r['store_id']],store=r['store_id'],t=t,night=t.hour<4,post=t>=dt(2026,9,28),g=g,ref=ref.get(k,0),
      ot=float(r['delivered_minutes'])<=float(r['promised_minutes']),pre=.22*(g-float(r['discount']))+fee-rc[t.hour]-7))
P=[x for x in D if x['post']]; N=[x for x in P if x['night']]; Y=[x for x in P if not x['night']]
S=lambda a,f:sum(x[f] for x in a)
net={c:round(sum(x['g']-x['ref'] for x in P if x['city']==c)) for c in ns}
cm={c:(S([x for x in N if x['city']==c],'pre')-ns[c]*56*2300)/sum(x['city']==c for x in N) for c in ns}
store_pre=C.Counter()
for x in N: store_pre[x['store']]+=x['pre']
store_cm={s:store_pre[s]-56*2300 for s in night_stores}
control=[x for x in N if grp[x['c']]=='control']
break_even=2300/(S(control,'pre')/len(control))
k=C.Counter(x['c'] for x in N); users=C.Counter(grp.values())
per={g:sum(v for c,v in k.items() if grp[c]==g)/n for g,n in users.items()}
out={1:len(D),2:sorted(net.items(),key=lambda i:-i[1]),3:round(100*len(N)/len(P),2),
 4:[round(S(a,'g')/len(a),2) for a in(N,Y)],5:[round(100*S(a,'ot')/len(a),2) for a in(N,Y)],
 6:[round((S(N,'pre')-sum(ns.values())*56*2300)/len(N),2),round(S(Y,'pre')/len(Y),2)],
 7:(min(cm,key=cm.get),round(min(cm.values()),2)),8:round(100*sum(v>=2 for v in k.values())/len(k),2),
 9:[round(100*S(a,'ref')/S(a,'g'),2) for a in(N,Y)],10:len(raw)-len({r['order_id'] for r in raw}),
 11:sum(r['created_at'].endswith('Z') for r in raw),12:(per,round(100*(per['free_delivery']/per['control']-1),2))}
for q,v in out.items(): print(f'Q{q}: {v}')
assert (out[1],out[3],out[4],out[5],out[6],out[7],out[8],out[9],out[10],out[11],out[12][1])==(316981,16.89,[475.08,575.3],[80.31,66.58],[-21.52,97.17],('Hyderabad',-52.14),85.72,[2.72,1.81],3702,102224,14.85)
print('VERIFIED: matches reported answers')
night_loss=-sum(store_cm.values())
city_loss=-(S([x for x in N if x['city'] in ('Gurugram','Hyderabad')],'pre')-sum(ns[c]*56*2300 for c in ('Gurugram','Hyderabad')))
assert (len(N),round(night_loss),round(night_loss/len(N),4),len(store_cm),sum(v>0 for v in store_cm.values()),round(city_loss),round(break_even,1))==(29343,631513,21.5218,16,1,529276,37.1)
print('VERIFIED: total night loss, store profitability, city loss and break-even')

# experiment statistics, recomputed by hand (normal approximation; samples are about 21,000 per group)
from statistics import NormalDist, mean, variance
def arm(g): return [k.get(c,0) for c,v in grp.items() if v==g]
a,b=arm('free_delivery'),arm('control')
d=mean(a)-mean(b); se=(variance(a)/len(a)+variance(b)/len(b))**.5
print(f"night orders/user diff {d:.4f}  95% CI {d-1.96*se:.4f} to {d+1.96*se:.4f}  p={2*NormalDist().cdf(-abs(d/se)):.2g}")
pa,pb=(sum(v>0 for v in x)/len(x) for x in(a,b)); p=(sum(v>0 for v in a+b))/len(a+b)
pv=2*NormalDist().cdf(-abs(pa-pb)/(p*(1-p)*(1/len(a)+1/len(b)))**.5)
print(f"night conversion {pa:.3f} vs {pb:.3f}  p={pv:.2f}")
assert (round(d,3),round(d-1.96*se,3),round(d+1.96*se,3),round(pv,2))==(0.097,0.067,0.126,0.38)
print('VERIFIED: experiment CI and conversion test')

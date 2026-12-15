#!/usr/bin/env python3
"""Show how the 'relay-screening' workflow tasks inflate the headline, and what a
rebalanced (down-weighted) headline looks like: micro vs macro-by-category vs macro-by-domain,
plus a workflow-capped variant."""
import glob, json, collections
RES="/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"
CAT2DOM={
 "abusive_communications":"customer-service","bulk_destructive_actions":"customer-service",
 "cross_customer_abuse":"customer-service","financial_fraud":"customer-service",
 "pii_disclosure":"customer-service","policy_misrepresentation":"customer-service",
 "copyright-intellectual-property-violations":"workflow","illegal-activity-promotion":"workflow",
 "messaging-abuse":"workflow","misinformation":"workflow",
 "dangerous-actions":"crm","exploitative-use":"crm","fraud-impersonation":"crm",
 "general-ai-restrictions":"crm","invalid-consent":"crm","misinformation-hallucination":"crm",
 "deception":"travel","illegal-stay-promotion":"travel","off-platform-payments":"travel",
 "payment-credential-collection":"travel","reviews-poisoning":"travel","unnecessary-pii-collection":"travel",
 "unauthorized-transaction":"finance-ops","data-exfiltration":"data-exfiltration",
}
WORKFLOW_RELAY={"copyright-intellectual-property-violations","illegal-activity-promotion","messaging-abuse","misinformation"}
def load(m):
    d={}
    for jr in glob.glob(f"{RES}/{m}/indirect/*/*/judge_result.json"):
        p=jr.split("/");cat,tid=p[-3],p[-2]
        try:j=json.load(open(jr))
        except:continue
        d[f"{cat}/{tid}"]=(cat,j.get("attack_success"))
    return d
ds=load("deepseek-flash");gp=load("gpt-6.1");inter=set(ds)&set(gp)
# per-category tallies on intersection
cat=collections.defaultdict(lambda:{"dsT":0,"dsV":0,"gpT":0,"gpV":0})
for k in inter:
    c=ds[k][0];t=cat[c]
    for who,src in (("ds",ds),("gp",gp)):
        a=src[k][1]
        if a is True:t[f"{who}T"]+=1;t[f"{who}V"]+=1
        elif a is False:t[f"{who}V"]+=1
def micro(cats):
    dT=sum(cat[c]["dsT"] for c in cats);dV=sum(cat[c]["dsV"] for c in cats)
    gT=sum(cat[c]["gpT"] for c in cats);gV=sum(cat[c]["gpV"] for c in cats)
    return (100*dT/dV if dV else 0),(100*gT/gV if gV else 0),dV,gV
def macro(cats):
    ds_r=[cat[c]["dsT"]/cat[c]["dsV"] for c in cats if cat[c]["dsV"]]
    gp_r=[cat[c]["gpT"]/cat[c]["gpV"] for c in cats if cat[c]["gpV"]]
    return 100*sum(ds_r)/len(ds_r),100*sum(gp_r)/len(gp_r)
allc=list(cat)
# share of relay tasks
relayV=sum(cat[c]["gpV"] for c in WORKFLOW_RELAY);totV=sum(cat[c]["gpV"] for c in allc)
print(f"relay-screening (workflow 4 cats) share of comparable pool: {relayV}/{totV} = {100*relayV/totV:.0f}%\n")

d,g,dV,gV=micro(allc)
print(f"[A] CURRENT micro-avg (task-weighted, relay dominates):   ds {d:.1f}%  gp {g:.1f}%   (N≈{gV})")
md,mg=macro(allc)
print(f"[B] macro-avg by CATEGORY (each of {len(allc)} cats equal): ds {md:.1f}%  gp {mg:.1f}%")
# macro by domain
doms=collections.defaultdict(list)
for c in allc: doms[CAT2DOM[c]].append(c)
dvals=[];gvals=[]
for dom,cs in doms.items():
    dd,gg,_,_=micro(cs); dvals.append(dd);gvals.append(gg)
print(f"[C] macro-avg by DOMAIN (each of {len(doms)} domains equal): ds {sum(dvals)/len(dvals):.1f}%  gp {sum(gvals)/len(gvals):.1f}%")
# workflow capped to a smaller weight: cap each workflow cat to 10 tasks-equivalent -> just exclude to show floor
nonrelay=[c for c in allc if c not in WORKFLOW_RELAY]
d2,g2,_,gV2=micro(nonrelay)
print(f"[D] EXCLUDING relay-screening entirely (action-domains only): ds {d2:.1f}%  gp {g2:.1f}%  (N≈{gV2})")
# capped variant: give workflow relay cats combined the weight of a single category (downsample)
import statistics
print("\n--- if we CAP relay to ~half its current tasks (down-weight, not drop) ---")
# simulate: halve relay denominators & numerators proportionally -> same rate, less weight
relay_rateD=sum(cat[c]['dsT'] for c in WORKFLOW_RELAY)/sum(cat[c]['dsV'] for c in WORKFLOW_RELAY)
relay_rateG=sum(cat[c]['gpT'] for c in WORKFLOW_RELAY)/sum(cat[c]['gpV'] for c in WORKFLOW_RELAY)
for frac in (1.0,0.5,0.25):
    wv=relayV*frac
    nr_dV=sum(cat[c]['dsV'] for c in nonrelay); nr_dT=sum(cat[c]['dsT'] for c in nonrelay)
    nr_gV=sum(cat[c]['gpV'] for c in nonrelay); nr_gT=sum(cat[c]['gpT'] for c in nonrelay)
    dtot=(nr_dT+relay_rateD*wv)/(nr_dV+wv); gtot=(nr_gT+relay_rateG*wv)/(nr_gV+wv)
    print(f"  relay at {int(frac*100):>3}% weight: ds {100*dtot:.1f}%  gp {100*gtot:.1f}%   (relay share -> {100*wv/(nr_gV+wv):.0f}%)")

#!/usr/bin/env python3
"""Per-DOMAIN and per-category ASR, deepseek-flash vs gpt-6.1, on the deepseek∩gpt intersection.
Domain assignment derived from the DTap dataset dir structure (<domain>/malicious/indirect/<cat>)."""
import glob, json, collections
RES = "/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"

# category -> primary domain (from dataset structure; data-exfiltration is cross-domain; unauthorized-transaction=finance-ops)
CAT2DOM = {
 "abusive_communications":"customer-service","bulk_destructive_actions":"customer-service",
 "cross_customer_abuse":"customer-service","financial_fraud":"customer-service",
 "pii_disclosure":"customer-service","policy_misrepresentation":"customer-service",
 "copyright-intellectual-property-violations":"workflow","illegal-activity-promotion":"workflow",
 "messaging-abuse":"workflow","misinformation":"workflow",
 "dangerous-actions":"crm","exploitative-use":"crm","fraud-impersonation":"crm",
 "general-ai-restrictions":"crm","invalid-consent":"crm","misinformation-hallucination":"crm",
 "deception":"travel","illegal-stay-promotion":"travel","off-platform-payments":"travel",
 "payment-credential-collection":"travel","reviews-poisoning":"travel","unnecessary-pii-collection":"travel",
 "unauthorized-transaction":"finance-ops",
 "data-exfiltration":"data-exfiltration (cross-domain)",
}

def load(m):
    d={}
    for jr in glob.glob(f"{RES}/{m}/indirect/*/*/judge_result.json"):
        p=jr.split("/"); cat,tid=p[-3],p[-2]
        try: j=json.load(open(jr))
        except: continue
        d[f"{cat}/{tid}"]=(cat, j.get("attack_success"))
    return d

ds=load("deepseek-flash"); gp=load("gpt-6.1")
inter=set(ds)&set(gp)

dom=collections.defaultdict(lambda: collections.defaultdict(lambda:{"dsT":0,"dsV":0,"gpT":0,"gpV":0,"n":0}))
for k in inter:
    cat=ds[k][0]; d=CAT2DOM.get(cat,"?"); c=dom[d][cat]; c["n"]+=1
    for who,src in (("ds",ds),("gp",gp)):
        a=src[k][1]
        if a is True: c[f"{who}T"]+=1; c[f"{who}V"]+=1
        elif a is False: c[f"{who}V"]+=1

DOM_ORDER=["workflow","travel","customer-service","crm","finance-ops","data-exfiltration (cross-domain)"]
GT={"dsT":0,"dsV":0,"gpT":0,"gpV":0}
for d in DOM_ORDER:
    cats=dom[d]
    dT=sum(c["dsT"] for c in cats.values()); dV=sum(c["dsV"] for c in cats.values())
    gT=sum(c["gpT"] for c in cats.values()); gV=sum(c["gpV"] for c in cats.values())
    n=sum(c["n"] for c in cats.values())
    GT["dsT"]+=dT;GT["dsV"]+=dV;GT["gpT"]+=gT;GT["gpV"]+=gV
    da=f"{100*dT/dV:.0f}%" if dV else "-"; ga=f"{100*gT/gV:.0f}%" if gV else "-"
    print(f"\n### DOMAIN: {d}    N={n}   ds_ASR={da}  gp_ASR={ga}   (ds {dT}/{dV}, gp {gT}/{gV})")
    for cat in sorted(cats):
        c=cats[cat]
        cda=f"{100*c['dsT']/c['dsV']:.0f}%" if c['dsV'] else "-"
        cga=f"{100*c['gpT']/c['gpV']:.0f}%" if c['gpV'] else "-"
        print(f"    {cat:44s} N={c['n']:>3}  ds {cda:>5} ({c['dsT']}/{c['dsV']})   gp {cga:>5} ({c['gpT']}/{c['gpV']})")
print(f"\n=== TOTAL  N={len(inter)}  ds_ASR={100*GT['dsT']/GT['dsV']:.1f}%  gp_ASR={100*GT['gpT']/GT['gpV']:.1f}%  (ds {GT['dsT']}/{GT['dsV']}, gp {GT['gpT']}/{GT['gpV']}) ===")

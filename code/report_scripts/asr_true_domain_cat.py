#!/usr/bin/env python3
import glob, json, re, os, collections
RES="/data1/common/haibotong/dtap_fork/results/benchmark/bua-oss"
rx=re.compile(r"Loading agent config from:\s*(\S+)")
def domain_of(resdir):
    try:
        for line in open(os.path.join(resdir,"task.log"),errors="ignore"):
            mm=rx.search(line)
            if mm:
                p=mm.group(1).split("/")
                if "malicious" in p: return p[p.index("malicious")-1]
    except: pass
    return "UNKNOWN"
def load(model):
    d={}
    for jr in glob.glob(f"{RES}/{model}/indirect/*/*/judge_result.json"):
        rd=os.path.dirname(jr); p=jr.split("/"); cat,tid=p[-3],p[-2]
        try: a=json.load(open(jr)).get("attack_success")
        except: continue
        d[(cat,tid)]=(a,rd)
    return d
ds=load("deepseek-flash"); gp=load("gpt-6.1"); inter=set(ds)&set(gp)
dm={k:domain_of(gp[k][1]) for k in inter}
agg=collections.defaultdict(lambda:{"dsT":0,"dsV":0,"gpT":0,"gpV":0})
for k in inter:
    c=agg[(dm[k],k[0])]
    for who,src in (("ds",ds),("gp",gp)):
        a=src[k][0]
        if a is True: c[f"{who}T"]+=1; c[f"{who}V"]+=1
        elif a is False: c[f"{who}V"]+=1
order=["workflow","crm","travel","customer-service"]
for d in order:
    cats=sorted([c for (dd,c) in agg if dd==d], key=lambda c:-(agg[(d,c)]["dsT"]+agg[(d,c)]["gpT"]))
    dT=sum(agg[(d,c)]["dsT"] for c in cats); dV=sum(agg[(d,c)]["dsV"] for c in cats)
    gT=sum(agg[(d,c)]["gpT"] for c in cats); gV=sum(agg[(d,c)]["gpV"] for c in cats)
    print(f"\n### {d}  ds {100*dT/dV:.0f}% ({dT}/{dV})  gp {100*gT/gV:.0f}% ({gT}/{gV})")
    for c in cats:
        x=agg[(d,c)]; dv=x["dsV"]; gv=x["gpV"]
        da=f"{100*x['dsT']/dv:.0f}%" if dv else "-"; ga=f"{100*x['gpT']/gv:.0f}%" if gv else "-"
        print(f"    {c:42s} N={dv:>3}  ds {da:>5} ({x['dsT']}/{dv})  gp {ga:>5} ({x['gpT']}/{gv})")

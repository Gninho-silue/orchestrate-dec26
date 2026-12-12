"""Rule ablation: switch off one rule from DATA_NOTES.md at a time and list the
sample cases whose worked plan stops matching. A rule with an empty list is not
proven by the samples.

    python ablate.py
"""
from __future__ import annotations

import json

from repro import f, load_db


def run(db, F):
    def metrics(req):
        cid,asof=req['case_id'],req['as_of']; rows=[]
        rep_op = '<' if F.get('strict_report') else '<='
        for sc in db.execute("select * from case_scopes where case_id=?",(cid,)):
            q="select d.*,a.ad_source from delivery_report d join ads a using(ad_id) where d.scope_id=?"
            args=[sc['scope_id']]
            if not F.get('no_date'): q+=" and d.delivery_date<=?"; args.append(asof)
            if not F.get('peers'): q+=" and a.ad_source='campaign'"
            for d in db.execute(q,args):
                oq=f"select * from outcome_reports where delivery_id=? and event=? and stage='outcome'"+("" if F.get('no_rep_cut') else f" and reported_on{rep_op}?")+" order by reported_on "+("asc" if F.get('first_report') else "desc")+" limit 1"
                oa=[d['delivery_id'],req['success_event']]+([] if F.get('no_rep_cut') else [asof])
                o=db.execute(oq,oa).fetchone()
                sq="select * from secondary_reports where delivery_id=?"+("" if F.get('no_rep_cut') else f" and reported_on{rep_op}?")+" order by reported_on "+("asc" if F.get('first_report') else "desc")+" limit 1"
                s=db.execute(sq,[d['delivery_id']]+([] if F.get('no_rep_cut') else [asof])).fetchone()
                if F.get('pending_as_value') and o and o['settles_on'] is not None: out=0
                else: out=o['count'] if o and o['settles_on'] is None else None
                pst='confirmed' if out is not None else ('pending' if o else 'unavailable')
                sp=d['spend_usd']; obj=req['objective']
                if out is None: pv=None
                elif obj=='cost_per_outcome': pv=round(sp/out,2) if out else None
                elif obj=='net_value': pv=round(out*f(req['outcome_value_usd'])-sp,2)
                else: pv=out
                if s and s['numerator'] is not None and s['denominator']: sv=round(100*s['numerator']/s['denominator'],2); sst='confirmed'
                else: sv=None; sst='pending' if s and s['settles_on'] else 'unavailable'
                lim=f(req['secondary_limit_pct']); op=req['secondary_operator']
                ml=None if sv is None else (sv<=lim if op=='<=' else sv>=lim)
                if F.get('pending_secondary_ok') and ml is None: ml=True
                rows.append(dict(scope=sc['scope_id'],eligible=sc['eligible'],cap=sc['max_spend_usd'],ad=d['ad_id'],spend=sp,out=out,pv=pv,pst=pst,sv=sv,sst=sst,ml=ml))
        return rows
    def adcap(scope,ad,asof):
        if F.get('no_adlimits'): return None
        q="select * from ad_limits where scope_id=? and ad_id=?"; a=[scope,ad]
        if not F.get('al_no_eff'): q+=" and effective_on<=?"; a.append(asof)
        if not F.get('al_no_rep'): q+=" and reported_on<=?"; a.append(asof)
        q+=" order by "+(F.get('al_order') or "effective_on desc, reported_on desc")+" limit 1"
        return db.execute(q,a).fetchone()
    res={}
    for req in db.execute("select * from sreq"):
        rows=metrics(req); budget=f(req['budget_usd']); obj=req['objective']; cands=[]
        for r in rows:
            if (not r['eligible'] and not F.get('inelig')) or r['pst']!='confirmed' or r['pv'] is None: continue
            if r['ml'] is not True and not F.get('ignore_secondary'): continue
            if obj=='cost_per_outcome': key=r['pv']
            elif obj=='net_value': key=-r['pv'] if F.get('nv_total') else -(r['pv']/r['spend'])
            else: key=-(r['out']/r['spend']) if F.get('mco_ratio') else -r['out']
            cands.append((key,r))
        allocs=[]; rem=budget; sl={}
        for key,r in sorted(cands,key=lambda t:t[0]):
            left=sl.setdefault(r['scope'], r['cap'] if r['cap'] is not None else float('inf'))
            cap=left
            al=adcap(r['scope'],r['ad'],req['as_of'])
            if al is not None and al['max_spend_usd'] is not None: cap=min(cap,al['max_spend_usd'])
            amt=min(cap,rem)
            if amt>0: allocs.append((r['ad'],r['scope'],amt)); rem-=amt; sl[r['scope']]-=amt
        so=db.execute("select * from sout where case_id=?",(req['case_id'],)).fetchone()
        exp=sorted((a['ad_variant_id'],a['scope']['scope_id'],float(a['allocation_usd'])) for a in json.loads(so['allocations_json']))
        dm={(m['ad_variant_id'],m['scope']['scope_id']):m for m in json.loads(so['decision_metrics_json'])}
        bad=sorted(allocs)!=exp or abs(rem-float(so['unallocated_budget_usd']))>0.01
        for r in rows:
            m=dm.get((r['ad'],r['scope']))
            if m and (m['primary'].get('value'),m['primary'].get('status'),m['secondary'].get('value'),m['secondary'].get('status'),m['secondary'].get('meets_limit'))!=(r['pv'],r['pst'],r['sv'],r['sst'],r['ml']): bad=True
        res[req['case_id']]=bad
    return [k for k,v in res.items() if v]
TESTS={'baseline':{},'include peer ads':{'peers':1},'ignore delivery_date':{'no_date':1},'report cutoff strict <':{'strict_report':1},
 'no report cutoff':{'no_rep_cut':1},'earliest report':{'first_report':1},'include ineligible scopes':{'inelig':1},
 'ignore secondary limit':{'ignore_secondary':1},'pending secondary counts as pass':{'pending_secondary_ok':1},
 'no ad_limits':{'no_adlimits':1},'ad_limit ignore effective_on':{'al_no_eff':1},'ad_limit ignore reported_on':{'al_no_rep':1},
 'ad_limit latest by reported_on':{'al_order':'reported_on desc, effective_on desc'},'ad_limit earliest':{'al_order':'effective_on asc'},
 'ad_limit smallest':{'al_order':'max_spend_usd asc'},
 'net_value rank by total':{'nv_total':1},'max_outcomes rank per dollar':{'mco_ratio':1}}


def ablate(db=None) -> dict[str, list[str]]:
    db = db or load_db()
    return {name: run(db, flags) for name, flags in TESTS.items()}


if __name__ == "__main__":
    for name, broken in ablate().items():
        print(f"{name:38s}", broken)

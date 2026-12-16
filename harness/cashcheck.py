import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(amount,deliver_min,legal,amt,bad_cur):
    if amount==deliver_min: return "temMALFORMED"
    if not legal or amt<=0: return "temBAD_AMOUNT"
    if bad_cur: return "temBAD_CURRENCY"
    return "tesSUCCESS"
case("both-amount-fields",preflight(True,True,True,100,False),"temMALFORMED")
case("neither-amount-field",preflight(False,False,True,100,False),"temMALFORMED")
case("amount-only",preflight(True,False,True,100,False),"tesSUCCESS")
case("delivermin-only",preflight(False,True,True,100,False),"tesSUCCESS")
case("bad-amount-zero",preflight(True,False,True,0,False),"temBAD_AMOUNT")
case("bad-currency",preflight(True,False,True,100,True),"temBAD_CURRENCY")
def preclaim(exists,is_dst,src_eq_dst,src_exists,need_tag,has_tag,expired,cur_match,iss_match,value,sendmax,funds,native,inc,has_line,makes_line,issuer_exists,require_auth,authorized,frozen_dst):
    if not exists: return "tecNO_ENTRY"
    if not is_dst: return "tecNO_PERMISSION"
    if src_eq_dst: return "tecINTERNAL"
    if not src_exists: return "tecNO_ENTRY"
    if need_tag and not has_tag: return "tecDST_TAG_NEEDED"
    if expired: return "tecEXPIRED"
    if not cur_match or not iss_match: return "temMALFORMED"
    if value>sendmax: return "tecPATH_PARTIAL"
    avail=funds+(inc if native else 0)
    if value>avail: return "tecPATH_PARTIAL"
    if not native:
        if not has_line and not makes_line: return "tecNO_LINE"
        if not issuer_exists: return "tecNO_ISSUER"
        if require_auth and not authorized: return "tecNO_AUTH"
        if frozen_dst: return "tecFROZEN"
    return "tesSUCCESS"
base=dict(exists=True,is_dst=True,src_eq_dst=False,src_exists=True,need_tag=False,has_tag=False,expired=False,cur_match=True,iss_match=True,value=100,sendmax=100,funds=100,native=True,inc=2000,has_line=True,makes_line=False,issuer_exists=True,require_auth=False,authorized=True,frozen_dst=False)
def pc(**kw):
    d=dict(base); d.update(kw); return preclaim(**d)
case("check-missing",pc(exists=False),"tecNO_ENTRY")
case("wrong-destination",pc(is_dst=False),"tecNO_PERMISSION")
case("self-check-internal",pc(src_eq_dst=True),"tecINTERNAL")
case("account-deletion-src-gone",pc(src_exists=False),"tecNO_ENTRY")
case("dst-tag-needed",pc(need_tag=True),"tecDST_TAG_NEEDED")
case("expired",pc(expired=True),"tecEXPIRED")
case("currency-mismatch",pc(cur_match=False),"temMALFORMED")
case("issuer-mismatch",pc(iss_match=False),"temMALFORMED")
case("over-sendmax",pc(value=101),"tecPATH_PARTIAL")
case("underfunded-iou",pc(native=False,funds=50),"tecPATH_PARTIAL")
case("xrp-reserve-increment-helps",pc(value=100,funds=0,inc=2000),"tesSUCCESS")
case("xrp-still-underfunded",pc(value=3000,funds=0,inc=2000,sendmax=3000),"tecPATH_PARTIAL")
case("no-trustline-pre-amendment",pc(native=False,has_line=False),"tecNO_LINE")
case("no-trustline-makes-line",pc(native=False,has_line=False,makes_line=True),"tesSUCCESS")
case("issuer-gone",pc(native=False,issuer_exists=False),"tecNO_ISSUER")
case("require-auth-unauthorized",pc(native=False,require_auth=True,authorized=False),"tecNO_AUTH")
case("frozen-dst-line",pc(native=False,frozen_dst=True),"tecFROZEN")
case("cash-ok",pc(),"tesSUCCESS")
def cashes_affordable(balance,fee,n):
    return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-cashes",cashes_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",cashes_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")

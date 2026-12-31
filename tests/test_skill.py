import json,sys,subprocess; from pathlib import Path; from collections import Counter
K=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(K/"scripts")); import find_claims as f, vobject
R=json.loads((K/"assets/claim-rules.json").read_text()); ALL={"hsa","dcfsa","medical","dental","vision"}
def run(tmp,text,have=ALL,start="2027-01-01",seen=None,sign="auto"):
    p=tmp/"x.csv"; p.write_text(text); rows,n,note=f.read(p,sign); return f.find(rows,R,have,start,{} if seen is None else seen,n),n
def test_start_date_and_enrollment_limit_the_hits(tmp_path):
    t="Date,Merchant,Amount\n2026-12-31,Smith Dental,-50\n2027-01-02,Smith Dental,-60\n2027-01-03,Employer Pay,900\n"
    g,n=run(tmp_path,t); assert [x["total"] for x in g]==[60] and g[0]["claim_from"]==["dental insurance","HSA"]
    assert n["money in"]==1 and n["before the start date"]==1
    assert run(tmp_path,t,have={"dcfsa"})[0]==[]
def test_card_export_with_positive_spend_and_debit_column(tmp_path):
    assert run(tmp_path,"Trans Date,Description,Amount\n01/05/2027,CVS/PHARMACY #1,12.50\n01/06/2027,PAYMENT,-80\n01/07/2027,Gas,30\n")[0][0]["total"]==12.5
    assert run(tmp_path,"Account: x\n\nDate,Description,Debit,Credit\n01/05/2027,City Hospital,\"1,200.00\",\n01/06/2027,City Hospital,,50\n")[0][0]["total"]==1200
def test_unreadable_rows_are_counted(tmp_path):
    assert run(tmp_path,"Date,Merchant,Amount\nsoon,Smith Dental,-5\n2027-01-02,Smith Dental,-6\n")[1]["could not read"]==1
def test_seen_reports_once_but_equal_charges_both_count(tmp_path):
    t="Date,Merchant,Amount\n2027-01-02,Smith Dental,-60\n2027-01-02,Smith Dental,-60\n"; s={}
    assert run(tmp_path,t,seen=s)[0][0]["total"]==120; assert run(tmp_path,t,seen=s)[0]==[]
    assert run(tmp_path,t+"2027-01-02,Smith Dental,-60\n",seen=s)[0][0]["total"]==60
def test_gym_and_supplements_never(tmp_path):
    assert run(tmp_path,"Date,Merchant,Amount,Category\n2027-01-02,Planet Fitness,-10,Medical\n2027-01-02,Supplement Store,-10,Medical\n")[0]==[]
def test_vcard(tmp_path):
    j=tmp_path/"c.json"; o=tmp_path/"c.vcf"
    ex=json.loads((K/"scripts/make_vcard.py").read_text().split("\n\n")[2]); ex.append({"name":"Ann Lee","org":"Acme; Inc","role":"HR"}); j.write_text(json.dumps(ex))
    subprocess.run([sys.executable,K/"scripts/make_vcard.py",j,o],check=True); v=list(vobject.readComponents(o.read_text()))
    assert v[0].tel.value=="+18005550100,109" and v[0].adr.value.street=="1 Main St, Suite 2" and v[1].n.value.family=="Lee" and v[1].org.value==["Acme; Inc"]
    ex[0]["phones"][0]["number"]="555-0100"; j.write_text(json.dumps(ex)); o.unlink()
    assert subprocess.run([sys.executable,K/"scripts/make_vcard.py",j,o],capture_output=True).returncode and not o.exists()
def test_cli(tmp_path):
    p=tmp_path/"x.csv"; p.write_text("Date,Merchant,Amount\n2027-01-02,Smith Dental,-60\n")
    r=subprocess.run([sys.executable,K/"scripts/find_claims.py",p,"--start","2027-01-01","--have","hsa"],capture_output=True,text=True); assert "$60.00  Smith Dental" in r.stdout,r


def test_memory_is_never_committed_and_keeps_its_privacy_rules():
    """People share this folder. A memory file saved here by mistake must stay out of git, and must not hold IDs."""
    import subprocess
    root = Path(__file__).resolve().parents[1]
    for f in ("benefits-memory.md", "benefits-profile.md", "time-saved.json"):
        assert subprocess.run(["git", "check-ignore", "-q", f], cwd=root).returncode == 0, f
    memory = (root / "assets/memory-template.md").read_text(encoding="utf-8")
    assert "No passwords, Social Security numbers" in memory
    for part in ("Next up", "Files", "Decisions", "Claims", "Calls"):
        assert "## " + part in memory

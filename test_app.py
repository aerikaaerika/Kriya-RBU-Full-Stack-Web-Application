"""Automated end-to-end API and persistence tests; run python -m unittest -v."""
import os,tempfile,unittest,re
tmp=tempfile.TemporaryDirectory()
os.environ["KRIYA_DB"]=tmp.name+"/test.sqlite3"
os.environ["KRIYA_STAFF_PASSWORD"]="test-only-password"
from app import app
from engine import answer
class Tests(unittest.TestCase):
    def setUp(self):
        self.c=app.test_client()
        self.csrf=self.c.get("/api/state").json["csrf"]
    def post(self,url,data,client=None,csrf=None):
        return (client or self.c).post(url,json=data,headers={"X-CSRF-Token":csrf or self.csrf})
    def test_page_and_assets(self):
        self.assertEqual(self.c.get("/").status_code,200)
        self.assertEqual(self.c.get("/engine.js").status_code,200)
    def test_language_context(self):
        a=self.post("/api/chat",{"question":"Hii Kriya"}).json
        self.assertEqual(a["context"]["lang"],"hinglish")
        a=self.post("/api/chat",{"question":"BCA fees kitni hai","context":a["context"]}).json
        self.assertIn("95,000",a["text"])
        a=self.post("/api/chat",{"question":"aur duration?","context":a["context"]}).json
        self.assertIn("3 saal",a["text"])
        self.assertIn("₹47,500",answer("BCA फीस")["text"])
    def test_unknown_compare(self):
        self.assertFalse(answer("what is the capital of mars")["matched"])
        r=answer("BCA vs BBA");self.assertIn("95,000",r["text"]);self.assertIn("1,00,000",r["text"])
    def test_exact_variants(self):
        self.assertIn("1,05,000",answer("BCA full stack fees")["text"])
        self.assertIn("1,15,000",answer("MCA fee")["text"])
    def test_csrf(self):
        self.assertEqual(self.c.post("/api/chat",json={"question":"hi"}).status_code,403)
        self.assertEqual(self.post("/api/chat",{"question":""}).status_code,400)
    def test_persistence_and_isolation(self):
        sample={"name":"Test Applicant","email":"test@example.com","phone":"0000000000","course":"BCA","id":"RBU-TEST","created":"2026-12-21","qualification":"Class 12","year":"2026","marks":"80"}
        self.assertEqual(self.post("/api/state",{"key":"applications","value":[sample]}).status_code,200)
        self.assertEqual(self.c.get("/api/state").json["data"]["applications"][0]["id"],"RBU-TEST")
        self.assertNotIn("applications",app.test_client().get("/api/state").json["data"])
        sample["marks"]="101";self.assertEqual(self.post("/api/state",{"key":"applications","value":[sample]}).status_code,400)
    def test_staff_chat(self):
        self.assertEqual(self.c.get("/api/staff").status_code,403)
        s=self.post("/api/support",{"message":"Hello, I need help"}).json
        staff=app.test_client();csrf=staff.get("/api/state").json["csrf"]
        r=staff.post("/staff",data={"csrf":csrf,"password":"test-only-password"});self.assertEqual(r.status_code,200)
        self.assertEqual(self.post("/api/staff",{"ticket":s["ticket"],"message":"Hello, how can we help?"},staff,csrf).status_code,200)
        self.assertEqual(self.c.get("/api/support").json["messages"][-1]["role"],"staff")
if __name__=="__main__":unittest.main()

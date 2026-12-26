from contextlib import closing
import json, sqlite3, tempfile, threading, unittest, urllib.request, urllib.error
from pathlib import Path
import server
class EnquiryTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory(); cls.original=server.DB; server.DB=Path(cls.temp.name)/"test.sqlite3"; server.initialize()
  cls.http=server.ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
  cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True);cls.thread.start()
  cls.url="http://127.0.0.1:"+str(cls.http.server_port)
 @classmethod
 def tearDownClass(cls):
  cls.http.shutdown();cls.http.server_close();server.DB=cls.original;cls.temp.cleanup()
 def post(self,data,origin=None):
  headers={"Content-Type":"application/json"}
  if origin:headers["Origin"]=origin
  req=urllib.request.Request(self.url+"/api/enquiries",json.dumps(data).encode(),headers)
  try:
   with urllib.request.urlopen(req) as response:return response.status,json.load(response)
  except urllib.error.HTTPError as e:return e.code,json.load(e)
 def payload(self):return dict(name="Test Customer",phone="+919876543210",email="test@example.com",product="Malai Paneer",customer_type="Retailer",message="Please quote for a bulk order.")
 def test_valid_insert_and_persistence(self):
  status,data=self.post(self.payload());self.assertEqual(status,201);self.assertTrue(data["reference"].startswith("MM-"))
  server.initialize()
  with closing(sqlite3.connect(server.DB)) as db, db:self.assertEqual(db.execute("SELECT name FROM enquiries ORDER BY id DESC LIMIT 1").fetchone()[0],"Test Customer")
 def test_invalid_fields(self):
  for key,value in [("name",""),("message","short"),("product","unknown"),("email","bad")]:
   data=self.payload();data[key]=value;self.assertEqual(self.post(data)[0],400)
 def test_honeypot(self):
  data=self.payload();data["website"]="spam";self.assertEqual(self.post(data)[0],400)
 def test_cross_origin(self):self.assertEqual(self.post(self.payload(),"https://evil.example")[0],403)
 def test_oversized(self):self.assertEqual(self.post({"message":"x"*13000})[0],413)
 def test_static_and_no_database_access(self):
  with urllib.request.urlopen(self.url) as response:self.assertIn(b"MADAN MOHAN",response.read())
  with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(self.url+"/data/dairy.sqlite3")

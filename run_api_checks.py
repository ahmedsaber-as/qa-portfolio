"""Run reproducible QA checks against a fresh local fixture and write an evidence CSV."""
from api_demo import Handler, BOOKINGS, TOKEN
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from pathlib import Path
import csv,json

srv=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=srv.serve_forever,daemon=True).start()
BASE='http://127.0.0.1:'+str(srv.server_port)
AUTH={'Authorization':'Bearer '+TOKEN}; rows=[]
valid={'firstName':'QA','lastName':'Sample','checkIn':'2027-01-10','checkOut':'2027-01-12','guests':2,'totalPrice':500,'depositPaid':False}
def req(method,path,body=None,headers=None):
    h={'Content-Type':'application/json','Accept':'application/json'}; h.update(headers or {})
    r=Request(BASE+path,method=method,data=json.dumps(body).encode() if body is not None else None,headers=h)
    try:
        with urlopen(r,timeout=5) as x: raw=x.read(); return x.status,json.loads(raw) if raw else None
    except HTTPError as x:
        raw=x.read();return x.code,json.loads(raw) if raw else None

def check(id,title,method,path,expected,body=None,headers=None,predicate=lambda d:True,assertion=''):
    code,data=req(method,path,body,headers)
    try: content_ok=bool(predicate(data))
    except (KeyError,TypeError,AttributeError): content_ok=False
    status='PASS' if code==expected and content_ok else 'FAIL'
    detail=json.dumps(data,ensure_ascii=False) if data is not None else '(empty body)'
    rows.append([id,title,method,path,expected,assertion,code,detail,status]);return code,data
try:
    check('API-01','Health check','GET','/health',200,predicate=lambda d:d['status']=='ok',assertion='status=ok')
    code,rec=check('API-02','Create valid booking','POST','/bookings',201,valid,predicate=lambda d:type(d['id']) is int and all(d[k]==v for k,v in valid.items()),assertion='ID + all payload fields round-trip')
    i=rec['id']; path='/bookings/'+str(i)
    check('API-03','Retrieve created booking','GET',path,200,predicate=lambda d:d['id']==i and d['guests']==2,assertion='matching ID and guests')
    check('API-04','Update without authorization','PATCH',path,401,{'depositPaid':True},predicate=lambda d:d['error']=='Unauthorized',assertion='Unauthorized error')
    check('API-05','Update deposit with authorization','PATCH',path,200,{'depositPaid':True},AUTH,lambda d:d['depositPaid'] is True,'depositPaid=true')
    check('API-06','Reject zero guests','POST','/bookings',400,{**valid,'guests':0},predicate=lambda d:'guests' in d['error'],assertion='guest validation error')
    check('API-07','Reject absent first name','POST','/bookings',400,{**valid,'firstName':''},predicate=lambda d:'firstName' in d['error'],assertion='first name validation error')
    status,bad=check('API-08','Reject checkout earlier than checkin','POST','/bookings',400,{**valid,'checkOut':'2027-01-09'},assertion='date-order validation; must not create record')
    if status==201: check('API-09','Clean up invalid test record','DELETE','/bookings/'+str(bad['id']),204,headers=AUTH,predicate=lambda d:d is None,assertion='empty body')
    check('API-10','Delete original booking','DELETE',path,204,headers=AUTH,predicate=lambda d:d is None,assertion='empty body')
    check('API-11','Deleted booking is absent','GET',path,404,predicate=lambda d:d['error']=='Booking not found',assertion='not found error')
    check('API-12','List empty after cleanup','GET','/bookings',200,predicate=lambda d:d['bookings']==[],assertion='no remaining records')
finally:
    srv.shutdown();srv.server_close()
p=Path(__file__).with_name('execution-results.csv')
with p.open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['ID','Scenario','Method','Path','Expected HTTP','Expected assertions','Actual HTTP','Actual response','Result']);w.writerows(rows)
print(f'{len(rows)} checks; {sum(r[-1]=="PASS" for r in rows)} pass; {sum(r[-1]=="FAIL" for r in rows)} fail')
for r in rows: print(r[0],r[-1],r[6])
assert not BOOKINGS, 'Test data was not fully cleaned up'

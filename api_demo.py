"""Local Booking API practice fixture. No production data or external services.
One deliberately seeded validation flaw: checkout before/equal to checkin is accepted.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import date
from urllib.parse import urlparse
import json
import threading

BOOKINGS = {}; NEXT_ID = 1; LOCK = threading.Lock()
TOKEN = 'training-demo-token'  # Public local training value, not a real credential.

def validate(data):
    if not isinstance(data, dict): return 'JSON object required'
    for k in ('firstName','lastName'):
        if not isinstance(data.get(k), str) or not data[k].strip(): return k + ' is required'
    try:
        for k in ('checkIn','checkOut'):
            value = data[k]
            if not isinstance(value,str) or len(value)!=10: raise ValueError()
            date.fromisoformat(value)
    except (ValueError, KeyError, TypeError): return 'Valid ISO dates required'
    # DELIBERATE PRACTICE DEFECT: checkOut must be later than checkIn; comparison omitted.
    guests=data.get('guests')
    if type(guests) is not int or not 1<=guests<=4: return 'guests must be 1-4'
    price=data.get('totalPrice')
    if type(price) not in (int,float) or not 0 < price <= 1000000: return 'totalPrice must be positive'
    if type(data.get('depositPaid')) is not bool: return 'depositPaid must be Boolean'
    return None

class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, data=None):
        raw=json.dumps(data, ensure_ascii=False).encode() if data is not None else b''
        self.send_response(code)
        if data is not None: self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(raw))); self.end_headers()
        if raw: self.wfile.write(raw)
    def body(self):
        n=int(self.headers.get('Content-Length','0'))
        if n>65536: raise ValueError('Body too large')
        return json.loads(self.rfile.read(n))
    def auth(self):
        if self.headers.get('Authorization') != 'Bearer '+TOKEN:
            self.send_json(401,{'error':'Unauthorized'}); return False
        return True
    def booking_id(self):
        path=urlparse(self.path).path
        if path.startswith('/bookings/') and path[10:].isdigit(): return int(path[10:])
        return None
    def do_GET(self):
        p=urlparse(self.path).path
        if p=='/health': return self.send_json(200,{'status':'ok'})
        if p=='/bookings':
            with LOCK: return self.send_json(200,{'bookings':list(BOOKINGS.values())})
        i=self.booking_id()
        with LOCK:
            if i in BOOKINGS: return self.send_json(200,BOOKINGS[i])
        return self.send_json(404,{'error':'Booking not found'})
    def do_POST(self):
        global NEXT_ID
        if urlparse(self.path).path!='/bookings': return self.send_json(404,{'error':'Not found'})
        try: data=self.body()
        except (ValueError,TypeError): return self.send_json(400,{'error':'Invalid JSON'})
        error=validate(data)
        if error: return self.send_json(400,{'error':error})
        with LOCK:
            i=NEXT_ID; NEXT_ID+=1
            record={'id':i,**{k:data[k] for k in ('firstName','lastName','checkIn','checkOut','guests','totalPrice','depositPaid')}}
            BOOKINGS[i]=record
        return self.send_json(201,record)
    def do_PATCH(self):
        if not self.auth(): return
        i=self.booking_id()
        try: data=self.body()
        except (ValueError,TypeError): return self.send_json(400,{'error':'Invalid JSON'})
        if not isinstance(data,dict) or set(data)!={'depositPaid'} or type(data['depositPaid']) is not bool:
            return self.send_json(400,{'error':'depositPaid must be Boolean'})
        with LOCK:
            if i not in BOOKINGS: return self.send_json(404,{'error':'Booking not found'})
            BOOKINGS[i]['depositPaid']=data['depositPaid']; return self.send_json(200,BOOKINGS[i])
    def do_DELETE(self):
        if not self.auth(): return
        i=self.booking_id()
        with LOCK:
            if i not in BOOKINGS: return self.send_json(404,{'error':'Booking not found'})
            del BOOKINGS[i]
        return self.send_json(204)
    def log_message(self,*args): pass

if __name__ == '__main__':
    print('Local Booking API running at http://127.0.0.1:8000 (Ctrl+C to stop)')
    ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()

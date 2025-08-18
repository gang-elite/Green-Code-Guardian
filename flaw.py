import os, sys, time, random, threading, sqlite3
from datetime import datetime

USERNAME="admin"; PASSWORD="123456"; DB_PATH="test.db"
log=[]; list=[1,2,3]; dict={"a":1}  # shadow builtins, weak creds

def connect(db=DB_PATH, timeout=1):
    return sqlite3.connect(db, timeout=timeout)

def unsafe_init_db():
    conn=connect(); c=conn.cursor()
    c.execute("CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT, password TEXT)")
    conn.commit(); conn.close()

def add_user(name, password):
    conn=connect(); c=conn.cursor()
    q=f"INSERT INTO users(name, password) VALUES('{name}', '{password}')"
    c.execute(q); conn.commit()  # SQL injection, no close

def get_user(name):
    conn=connect(); c=conn.cursor()
    q="SELECT * FROM users WHERE name = '"+name+"'"  # injection
    try:
        for row in c.execute(q): return row
    except: pass  # swallows errors

def append_log(msg, store=log):  # mutable default shared state
    store.append(str(datetime.now())+" "+msg); return store

def insecure_eval():
    code=input("Enter python expression: "); return eval(code)

class FileWriter:
    def __init__(self, path):
        self.path=path; self.f=open(path,"w")  # no context manager
    def write(self, text):
        self.f.write(text)  # no flush, no exceptions handled
    def __del__(self):
        try: self.f.close()
        except: pass  # relying on __del__ for cleanup

def background_task(stop=[False]):
    while not stop[0]:
        time.sleep(0.1)  # busy loop
        append_log("tick")
        if len(log)>1000: break

def risky_math(x):
    # silly function with logic bugs
    if x==None: x=0  # should use "is None"
    total=0
    for i in range(x): total+=i
    for i in range(x+1): total+=1/(i)  # ZeroDivisionError at i=0
    return total

def broken_file_read(path):
    f=open(path,"r")  # leak if exception
    data=f.read(10**8)  # read huge chunk into memory
    return data  # never closes file

def make_token(n=16):
    random.seed(int(time.time()))  # predictable token
    t="".join(chr(97+random.randint(0,25)) for _ in range(n))
    return t

def dangerous_system():
    msg=input("say: ")
    os.system("echo You said: "+msg)  # command injection

def main():
    if len(sys.argv)==0: print("No args")  # unreachable
    cmd=sys.argv[1] if len(sys.argv)>1 else "init"
    if cmd=="init":
        try: unsafe_init_db()
        except Exception as e: print("ignored error",e)
    elif cmd=="add":
        name=input("name: "); pwd=input("password: "); add_user(name,pwd)
    elif cmd=="get":
        name=input("name: "); print(get_user(name))
    elif cmd=="run":
        t=threading.Thread(target=background_task); t.start()  # not joined
        fw=FileWriter("output.txt")
        for i in range(10):
            try: fw.write(str(list[i])+"\n")  # off-by-one risk
            except Exception as e: pass
        path=wrong_path_join("/tmp","file.txt")
        dangerous_system()
        print("token:", make_token())
        try: print("math:", risky_math(5))
        except Exception as e: print("math failed")
        print("Eval result:", insecure_eval())
    elif cmd=="read":
        p=input("file: "); print(len(broken_file_read(p)))
    else:
        print("Unknown command",cmd)

if __name__=="__main__":
    main()

import os, sqlite3, requests
from flask import Flask, request, jsonify, render_template_string, redirect
app=Flask(__name__); NAME=os.getenv('APP_NAME','Tughanbulut Marketplace'); PARTNER=os.getenv('PARTNER_API_URL','http://localhost:5001').rstrip('/'); DB=os.path.join(os.path.dirname(__file__),'products.db')
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute('CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,description TEXT,price REAL,stock INTEGER)'); c.commit(); return c
def p(x): return {**dict(x),'source':NAME}
PAGE='''<style>*{box-sizing:border-box}body{font-family:Arial,sans-serif;max-width:760px;margin:36px auto;padding:0 18px;background:#fff;color:#222}h1{font-size:28px;font-weight:600;margin-bottom:32px}h2{font-size:18px;font-weight:600;margin:0 0 16px}section{padding:0 0 28px;margin-bottom:30px;border-bottom:1px solid #ddd}.add{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:18px}input{padding:10px;border:1px solid #bbb;font-size:14px}button{padding:10px 14px;background:#222;color:#fff;border:0;font-size:14px}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:10px 6px;border-bottom:1px solid #e5e5e5;text-align:left}th{font-weight:600}.external{border-bottom:0}@media(max-width:600px){.add{grid-template-columns:1fr}h1{font-size:24px}}</style><h1>{{name}}</h1><section class=local><h2>Our products</h2><form class=add method=post action=/products><input name=name placeholder=Name required><input name=description placeholder=Description><input name=price type=number step=.01 placeholder=Price required><input name=stock type=number placeholder=Stock required><button>Add product</button></form><table><tr><th>Name</th><th>Description</th><th>Price</th><th>Stock</th><th></th></tr>{%for x in local%}<tr><td>{{x.name}}</td><td>{{x.description}}</td><td>{{x.price}}</td><td>{{x.stock}}</td><td><form method=post action=/products/{{x.id}}/delete><button>Delete</button></form></td></tr>{%endfor%}</table></section><section class=external><h2>Partner products</h2>{%if error%}<p>Partner API unavailable. Local products still work.</p>{%else%}<table><tr><th>Name</th><th>Description</th><th>Price</th><th>Stock</th></tr>{%for x in ext%}<tr><td>{{x.name}}</td><td>{{x.description}}</td><td>{{x.price}}</td><td>{{x.stock}}</td></tr>{%endfor%}</table>{%endif%}</section>'''
@app.get('/')
def home():
 local=[p(x) for x in db().execute('select * from products order by id desc')]
 try: ext=requests.get(PARTNER+'/api/products',timeout=3).json()['products']; err=None
 except Exception as e: ext=[]; err=str(e)
 return render_template_string(PAGE,name=NAME,local=local,ext=ext,error=err)
@app.post('/products')
def add():
 c=db(); c.execute('insert into products(name,description,price,stock) values(?,?,?,?)',(request.form['name'],request.form.get('description',''),float(request.form['price']),int(request.form['stock']))); c.commit(); return redirect('/')
@app.post('/products/<int:i>/delete')
def remove(i): db().execute('delete from products where id=?',(i,)); db().commit(); return redirect('/')
@app.get('/api/products')
def listing(): return jsonify(source=NAME,products=[p(x) for x in db().execute('select * from products')])
@app.post('/api/products')
def create():
 d=request.get_json(); c=db(); q=c.execute('insert into products(name,description,price,stock) values(?,?,?,?)',(d['name'],d.get('description',''),float(d['price']),int(d['stock']))); c.commit(); return jsonify(p(c.execute('select * from products where id=?',(q.lastrowid,)).fetchone())),201
@app.route('/api/products/<int:i>',methods=['GET','PUT','DELETE'])
def item(i):
 c=db()
 if request.method=='DELETE': c.execute('delete from products where id=?',(i,)); c.commit(); return ('',204)
 if request.method=='PUT':
  d=request.get_json(); c.execute('update products set name=?,description=?,price=?,stock=? where id=?',(d['name'],d.get('description',''),float(d['price']),int(d['stock']),i)); c.commit()
 r=c.execute('select * from products where id=?',(i,)).fetchone(); return jsonify(p(r)) if r else ('Not found',404)
if __name__=='__main__': app.run(host='0.0.0.0',port=int(os.getenv('PORT','5000')),debug=True)

import os
from flask import Flask, render_template, request
import sqlite3
import random
import math

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scibench.db')

FACTS = [
    "Fact: FP64 (Double Precision) is critical for weather simulations; tiny rounding errors can cascade into massive inaccuracies.",
    "Fact: L3 Cache is ultra-fast on-die memory. It speeds up DNA sequencing by preventing the CPU from waiting on system RAM.",
    "Fact: CUDA cores execute thousands of threads simultaneously, making them perfect for molecular dynamics.",
    "Fact: Amdahl's Law proves upgrading a GPU won't help if your CPU is too slow to feed it data.",
    "Fact: 1 Watt of electrical power generates approximately 3.412 BTUs of heat for Datacenters to cool.",
    "Fact: The fastest supercomputers are measured in ExaFLOPS (a quintillion calculations per second).",
    "Fact: Green AI focuses on Performance-Per-Watt (PPW) to reduce the carbon footprint of training LLMs.",
    "Fact: A bottleneck occurs when the throughput of one component eclipses the bandwidth of another.",
    "Fact: Thermal Design Power (TDP) represents the maximum heat a component generates under full load.",
    "Fact: IPC (Instructions Per Clock) and core counts matter more than raw GHz for scientific tasks.",
    "Fact: Tensor Cores in modern GPUs accelerate matrix multiplication for Deep Learning.",
    "Fact: Memory bandwidth is often the limiting factor in massive physics simulations.",
    "Fact: Datacenters measure efficiency using PUE (Power Usage Effectiveness). A perfect PUE is 1.0.",
    "Fact: Quantum computers use Qubits, excelling at probability simulations over traditional silicon.",
    "Fact: ARM processors are increasingly used in servers due to superior performance-per-watt ratios."
]

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.executescript('''
        DROP TABLE IF EXISTS benchmarks;
        DROP TABLE IF EXISTS hardware;
        CREATE TABLE hardware (id INTEGER PRIMARY KEY, name TEXT, type TEXT, price INTEGER, tdp INTEGER);
        CREATE TABLE benchmarks (id INTEGER, cli INTEGER, gen INTEGER, phy INTEGER, FOREIGN KEY(id) REFERENCES hardware(id));
    ''')
    
    real_cpus = [
        ('Intel Core Ultra 9 285K', 58000, 125, 96), ('Intel Core Ultra 7 265K', 40000, 125, 87),
        ('Intel Core i9-14900KS', 68000, 253, 98), ('Intel Core i9-14900K', 55000, 253, 95),
        ('Intel Core i7-14700K', 38000, 253, 88), ('Intel Core i5-14600K', 29000, 125, 78),
        ('Intel Core i5-14400F', 20000, 65, 65), ('Intel Core i9-13900K', 48000, 253, 92), 
        ('Intel Core i7-13700K', 34000, 253, 84), ('Intel Core i5-13600K', 25000, 125, 75), 
        ('Intel Core i9-12900K', 35000, 241, 82), ('Intel Core i7-12700K', 26000, 190, 75),
        ('Intel Core i9-11900K', 28000, 125, 68), ('AMD Ryzen 9 9950X', 62000, 170, 97), 
        ('AMD Ryzen 9 9900X', 48000, 120, 90), ('AMD Ryzen 7 9700X', 36000, 65, 82), 
        ('AMD Ryzen 9 7950X3D', 58000, 120, 95), ('AMD Ryzen 9 7950X', 52000, 170, 92), 
        ('AMD Ryzen 7 7800X3D', 35000, 120, 85), ('AMD Ryzen 7 7700X', 29000, 105, 78), 
        ('AMD Ryzen 5 7600X', 21000, 105, 70), ('AMD Ryzen 9 5950X', 38000, 105, 78), 
        ('AMD Ryzen 7 5800X3D', 26000, 105, 74), ('AMD Ryzen 5 5600X', 14000, 65, 54), 
        ('AMD Threadripper PRO 7995WX', 850000, 350, 180), ('AMD EPYC 9654 Genoa', 1050000, 360, 190), 
        ('Intel Xeon w9-3495X', 550000, 350, 175)
    ]

    real_gpus = [
        ('NVIDIA RTX 5090 32GB', 195000, 500, 145), ('NVIDIA RTX 5080 16GB', 115000, 400, 120),
        ('NVIDIA RTX 4090 24GB', 165000, 450, 128), ('NVIDIA RTX 4080 Super 16GB', 99000, 320, 105),
        ('NVIDIA RTX 4070 Ti Super 16GB', 82000, 285, 96), ('NVIDIA RTX 4070 Super 12GB', 62000, 220, 85),
        ('NVIDIA RTX 4060 Ti 16GB', 45000, 165, 70), ('NVIDIA RTX 4060 8GB', 30000, 115, 58),
        ('NVIDIA RTX 3090 Ti 24GB', 120000, 450, 95), ('NVIDIA RTX 3080 Ti 12GB', 85000, 350, 88),
        ('NVIDIA RTX 3070 8GB', 40000, 220, 68), ('NVIDIA RTX 3060 12GB', 26000, 170, 52),
        ('NVIDIA RTX 2080 Ti 11GB', 45000, 250, 75), ('NVIDIA GTX 1080 Ti 11GB', 25000, 250, 60),
        ('AMD Radeon RX 8900 XTX 24GB', 98000, 355, 110), ('AMD Radeon RX 7900 XTX 24GB', 95000, 355, 108), 
        ('AMD Radeon RX 7900 XT 20GB', 75000, 315, 96), ('AMD Radeon RX 7800 XT 16GB', 52000, 263, 82),
        ('AMD Radeon RX 7600 XT 16GB', 32000, 190, 62), ('AMD Radeon RX 6950 XT 16GB', 60000, 335, 86), 
        ('AMD Radeon RX 6700 XT 12GB', 30000, 230, 62), ('NVIDIA H100 80GB Hopper', 2800000, 700, 260), 
        ('NVIDIA A100 80GB Ampere', 1200000, 300, 190), ('AMD Instinct MI300X 192GB', 2500000, 750, 265),
        ('NVIDIA RTX 6000 Ada Gen 48GB', 650000, 300, 150)
    ]

    for name, price, tdp, tier in real_cpus:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO hardware (name, type, price, tdp) VALUES (?, 'CPU', ?, ?)", (name, price, tdp))
        cli, gen, phy = int(tier * random.uniform(400, 500)), int(tier * random.uniform(500, 600)), int(tier * random.uniform(150, 250))
        conn.execute("INSERT INTO benchmarks VALUES (?,?,?,?)", (cursor.lastrowid, cli, gen, phy))

    for name, price, tdp, tier in real_gpus:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO hardware (name, type, price, tdp) VALUES (?, 'GPU', ?, ?)", (name, price, tdp))
        cli, gen, phy = int(tier * random.uniform(250, 350)), int(tier * random.uniform(150, 200)), int(tier * random.uniform(800, 1000))
        conn.execute("INSERT INTO benchmarks VALUES (?,?,?,?)", (cursor.lastrowid, cli, gen, phy))
    
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index(): 
    return render_template('index.html')

@app.route('/leaderboard')
def leaderboard():
    page = request.args.get('page', 1, type=int)
    cat = request.args.get('cat', 'ALL')
    offset = (page - 1) * 15
    conn = get_db_connection()
    query = "SELECT h.*, b.cli, b.gen, b.phy, (b.cli+b.gen+b.phy) as score FROM hardware h JOIN benchmarks b ON h.id=b.id"
    if cat != 'ALL': query += f" WHERE h.type='{cat}'"
    query += " ORDER BY score DESC LIMIT 15 OFFSET ?"
    items = conn.execute(query, (offset,)).fetchall()
    total = conn.execute("SELECT COUNT(*) FROM hardware" + (f" WHERE type='{cat}'" if cat != 'ALL' else "")).fetchone()[0]
    conn.close()
    return render_template('leaderboard.html', items=items, page=page, total_pages=math.ceil(total/15), cat=cat, fact=random.choice(FACTS))

@app.route('/budget', methods=['GET', 'POST'])
def budget():
    res, error = [], None
    if request.method == 'POST':
        try:
            b_int = int(request.form.get('budget', 0))
            conn = get_db_connection()
            query = """SELECT c.name as cn, g.name as gn, bc.cli as cc, bc.gen as cg, bc.phy as cp,
                       bg.cli as gc, bg.gen as gg, bg.phy as gp, (c.price + g.price) as tp,
                       (bc.cli+bc.gen+bc.phy+bg.cli+bg.gen+bg.phy) as ts
                       FROM hardware c JOIN benchmarks bc ON c.id=bc.id CROSS JOIN hardware g ON g.type='GPU'
                       JOIN benchmarks bg ON g.id=bg.id WHERE c.type='CPU' AND (c.price + g.price) <= ?
                       ORDER BY ts DESC LIMIT 8"""
            res = [dict(r) for r in conn.execute(query, (b_int,)).fetchall()]
            if not res: error = "Budget is too low to afford any CPU + GPU combination."
            conn.close()
        except ValueError: error = "Invalid number."
    return render_template('budget.html', res=res, budget=request.form.get('budget', ''), error=error, fact=random.choice(FACTS))

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    conn = get_db_connection()
    parts = conn.execute("SELECT * FROM hardware ORDER BY name").fetchall()
    d1, d2 = None, None
    if request.method == 'POST':
        p1, p2 = request.form.get('p1'), request.form.get('p2')
        q = "SELECT h.name, h.price, b.cli, b.gen, b.phy, (b.cli+b.gen+b.phy) as total FROM hardware h JOIN benchmarks b ON h.id=b.id WHERE h.name=?"
        r1, r2 = conn.execute(q, (p1,)).fetchone(), conn.execute(q, (p2,)).fetchone()
        if r1 and r2: d1, d2 = dict(r1), dict(r2)
    conn.close()
    return render_template('compare.html', parts=parts, d1=d1, d2=d2, fact=random.choice(FACTS))

@app.route('/bottleneck', methods=['GET', 'POST'])
def bottleneck():
    conn = get_db_connection()
    cpus = conn.execute("SELECT * FROM hardware WHERE type='CPU' ORDER BY name").fetchall()
    gpus = conn.execute("SELECT * FROM hardware WHERE type='GPU' ORDER BY name").fetchall()
    recs, analysis, sc, sg = [], None, None, None
    
    if request.method == 'POST':
        c_name, g_name = request.form.get('cpu'), request.form.get('gpu')
        sc = dict(conn.execute("SELECT h.name, h.price, b.cli, b.gen, b.phy, (b.cli+b.gen+b.phy) as total FROM hardware h JOIN benchmarks b ON h.id=b.id WHERE h.name=?", (c_name,)).fetchone() or {})
        sg = dict(conn.execute("SELECT h.name, h.price, b.cli, b.gen, b.phy, (b.cli+b.gen+b.phy) as total FROM hardware h JOIN benchmarks b ON h.id=b.id WHERE h.name=?", (g_name,)).fetchone() or {})
        
        if sc and sg:
            if sg['total'] > (sc['total'] * 1.5):
                analysis = f"CPU Bottleneck: Your {sg['name']} is starved for data. Upgrade your CPU."
                recs = [dict(r) for r in conn.execute("SELECT h.name, h.price FROM hardware h JOIN benchmarks b ON h.id=b.id WHERE h.type='CPU' AND (b.cli+b.gen+b.phy) > ? ORDER BY ABS(h.price - ?) ASC LIMIT 10", (sc['total'], sc['price'])).fetchall()]
            elif sc['total'] > (sg['total'] * 2.5):
                analysis = f"GPU Bottleneck: Your {sc['name']} is waiting on your GPU. Upgrade your GPU."
                recs = [dict(r) for r in conn.execute("SELECT h.name, h.price FROM hardware h JOIN benchmarks b ON h.id=b.id WHERE h.type='GPU' AND (b.cli+b.gen+b.phy) > ? ORDER BY ABS(h.price - ?) ASC LIMIT 10", (sg['total'], sg['price'])).fetchall()]
            else:
                analysis = "Balanced System: Your CPU and GPU are architecturally aligned."
    conn.close()
    return render_template('bottleneck.html', cpus=cpus, gpus=gpus, recs=recs, analysis=analysis, sc=sc, sg=sg, fact=random.choice(FACTS))

@app.route('/estimator', methods=['GET', 'POST'])
def estimator():
    conn = get_db_connection()
    cpus = conn.execute("SELECT * FROM hardware WHERE type='CPU' ORDER BY name").fetchall()
    gpus = conn.execute("SELECT * FROM hardware WHERE type='GPU' ORDER BY name").fetchall()
    data = None
    if request.method == 'POST':
        c_name, g_name, w = request.form.get('cpu'), request.form.get('gpu'), int(request.form.get('workload'))
        scores = conn.execute("SELECT (cli+gen+phy) as total FROM benchmarks WHERE id=(SELECT id FROM hardware WHERE name=?) OR id=(SELECT id FROM hardware WHERE name=?)", (c_name, g_name)).fetchall()
        h = round((w / sum(s['total'] for s in scores)) * 2.5, 1) if scores else 0
        data = {'hours': h, 'days': round(h/24, 1)}
    conn.close()
    return render_template('estimator.html', cpus=cpus, gpus=gpus, data=data, fact=random.choice(FACTS))

@app.route('/wizard', methods=['GET', 'POST'])
def wizard():
    task = request.args.get('task') or request.form.get('task', 'climate')
    col = 'cli' if task == 'climate' else 'gen' if task == 'genome' else 'phy'
    conn = get_db_connection()
    res = [dict(r) for r in conn.execute(f"SELECT h.name, h.price, b.{col} as score FROM hardware h JOIN benchmarks b ON h.id=b.id ORDER BY score DESC LIMIT 15").fetchall()]
    conn.close()
    return render_template('wizard.html', res=res, task=task, fact=random.choice(FACTS))

@app.route('/green', methods=['GET', 'POST'])
def green():
    conn = get_db_connection()
    cpus = conn.execute("SELECT * FROM hardware WHERE type='CPU' ORDER BY name").fetchall()
    gpus = conn.execute("SELECT * FROM hardware WHERE type='GPU' ORDER BY name").fetchall()
    data = None
    if request.method == 'POST':
        c_name, g_name = request.form.get('cpu'), request.form.get('gpu')
        row = conn.execute("""SELECT c.name as cn, g.name as gn, c.tdp as c_watts, g.tdp as g_watts, (c.tdp+g.tdp) as watts, 
                              (bc.cli+bc.gen+bc.phy) as c_total, (bg.cli+bg.gen+bg.phy) as g_total, (bc.cli+bc.gen+bc.phy+bg.cli+bg.gen+bg.phy) as total 
                              FROM hardware c JOIN benchmarks bc ON c.id=bc.id CROSS JOIN hardware g JOIN benchmarks bg ON g.id=bg.id 
                              WHERE c.name=? AND g.name=?""", (c_name, g_name)).fetchone()
        if row:
            data = dict(row)
            data['eff'], data['c_eff'], data['g_eff'] = round(data['total']/data['watts'], 2), round(data['c_total']/data['c_watts'], 2), round(data['g_total']/data['g_watts'], 2)
    conn.close()
    return render_template('green.html', cpus=cpus, gpus=gpus, data=data, fact=random.choice(FACTS))

@app.route('/thermal', methods=['GET', 'POST'])
def thermal():
    conn = get_db_connection()
    cpus = conn.execute("SELECT * FROM hardware WHERE type='CPU' ORDER BY name").fetchall()
    gpus = conn.execute("SELECT * FROM hardware WHERE type='GPU' ORDER BY name").fetchall()
    data = None
    if request.method == 'POST':
        c_name, g_name, n = request.form.get('cpu'), request.form.get('gpu'), int(request.form.get('nodes', 1))
        row = conn.execute("SELECT (c.tdp+g.tdp) as watts, c.name as cn, g.name as gn FROM hardware c CROSS JOIN hardware g WHERE c.name=? AND g.name=?", (c_name, g_name)).fetchone()
        if row:
            tw = (row['watts'] + 100) * n
            btu = tw * 3.412
            data = {'cn': row['cn'], 'gn': row['gn'], 'nodes': n, 'watts': tw, 'btu': round(btu), 'ac': round(btu/12000, 2), 'cost': round(((tw*1.4)*24*30/1000)*8)}
    conn.close()
    return render_template('thermal.html', cpus=cpus, gpus=gpus, data=data, fact=random.choice(FACTS))

@app.route('/builder', methods=['GET', 'POST'])
def builder():
    conn = get_db_connection()
    cpus = conn.execute("SELECT * FROM hardware WHERE type='CPU' ORDER BY name").fetchall()
    gpus = conn.execute("SELECT * FROM hardware WHERE type='GPU' ORDER BY name").fetchall()
    data = None
    if request.method == 'POST':
        c_name, g_name = request.form.get('cpu'), request.form.get('gpu')
        row = conn.execute("""SELECT c.name as cn, g.name as gn, (bc.cli+bg.cli) as cli, (bc.gen+bg.gen) as gen, (bc.phy+bg.phy) as phy, 
                              (bc.cli+bc.gen+bc.phy+bg.cli+bg.gen+bg.phy) as total, (c.price+g.price) as price
                              FROM hardware c JOIN benchmarks bc ON c.id=bc.id CROSS JOIN hardware g JOIN benchmarks bg ON g.id=bg.id 
                              WHERE c.name=? AND g.name=?""", (c_name, g_name)).fetchone()
        if row: data = dict(row)
    conn.close()
    return render_template('builder.html', cpus=cpus, gpus=gpus, data=data, fact=random.choice(FACTS))

if __name__ == '__main__': 
    app.run(debug=True)
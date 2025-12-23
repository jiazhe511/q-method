from flask import Flask, render_template, request, jsonify, redirect, url_for, send_file
import json
import sqlite3
from datetime import datetime
import pandas as pd
import seaborn as sns
import matplotlib
import numpy as np
import os
import io
import base64
from factor_analyzer import FactorAnalyzer

# ===== Matplotlib 設定（Render / Linux 安全）=====
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = [
    'Noto Sans CJK TC',
    'Noto Sans CJK JP',
    'SimHei',
    'DejaVu Sans'
]
plt.rcParams['axes.unicode_minus'] = False

# ===== Flask App =====
app = Flask(__name__)

# ===== SQLite 設定 =====
DB_PATH = os.path.join(os.getcwd(), 'qstudy.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS studies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        grid_config TEXT,
        created_at TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        study_id INTEGER,
        participant_name TEXT,
        sort_data TEXT,
        interview_data TEXT,
        timestamp TEXT
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS statements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        study_id INTEGER,
        text TEXT
    )''')

    c.execute('SELECT COUNT(*) FROM studies')
    if c.fetchone()[0] == 0:
        default_grid = '{"-2":1,"-1":2,"0":1,"1":2,"2":1}'
        c.execute(
            "INSERT INTO studies (title, grid_config, created_at) VALUES (?, ?, ?)",
            ("範例研究：咖啡 vs 茶", default_grid, datetime.now())
        )
        study_id = c.lastrowid

        default_statements = ["環境保護", "經濟發展", "科技創新", "文化保存", "社會正義"]
        for s in default_statements:
            c.execute(
                "INSERT INTO statements (study_id, text) VALUES (?, ?)",
                (study_id, s)
            )

    conn.commit()
    conn.close()

init_db()

# ======================================
# 後台 Lobby
# ======================================
@app.route('/admin')
def admin_dashboard():
    conn = get_db_connection()
    studies = conn.execute('SELECT * FROM studies').fetchall()
    stats = {
        s['id']: conn.execute(
            'SELECT COUNT(*) FROM results WHERE study_id = ?', (s['id'],)
        ).fetchone()[0]
        for s in studies
    }
    conn.close()
    return render_template('admin_lobby.html', studies=studies, stats=stats)

@app.route('/admin/create_study', methods=['POST'])
def create_study():
    title = request.form['title']
    default_grid = '{"-1":2,"0":1,"1":2}'
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO studies (title, grid_config, created_at) VALUES (?, ?, ?)',
        (title, default_grid, datetime.now())
    )
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_study/<int:study_id>')
def delete_study(study_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM studies WHERE id = ?', (study_id,))
    conn.execute('DELETE FROM statements WHERE study_id = ?', (study_id,))
    conn.execute('DELETE FROM results WHERE study_id = ?', (study_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

# ======================================
# 單一研究後台
# ======================================
@app.route('/admin/study/<int:study_id>')
def admin_study(study_id):
    conn = get_db_connection()
    study = conn.execute('SELECT * FROM studies WHERE id = ?', (study_id,)).fetchone()
    statements = conn.execute(
        'SELECT * FROM statements WHERE study_id = ?', (study_id,)
    ).fetchall()
    count = conn.execute(
        'SELECT COUNT(*) FROM results WHERE study_id = ?', (study_id,)
    ).fetchone()[0]
    conn.close()

    if not study:
        return "研究不存在", 404

    return render_template(
        'admin_study.html',
        study=study,
        statements=statements,
        result_count=count
    )

@app.route('/admin/study/<int:study_id>/update_settings', methods=['POST'])
def update_study_settings(study_id):
    conn = get_db_connection()
    conn.execute(
        'UPDATE studies SET title=?, grid_config=? WHERE id=?',
        (request.form['title'], request.form['grid_config'], study_id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for('admin_study', study_id=study_id))

@app.route('/admin/study/<int:study_id>/add_statement', methods=['POST'])
def add_statement(study_id):
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO statements (study_id, text) VALUES (?, ?)',
        (study_id, request.form['text'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('admin_study', study_id=study_id))

@app.route('/admin/study/<int:study_id>/reset_results')
def reset_results(study_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM results WHERE study_id = ?', (study_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_study', study_id=study_id))

# ======================================
# 前台
# ======================================
@app.route('/')
def home():
    return redirect(url_for('admin_dashboard'))

@app.route('/study/<int:study_id>')
def study_index(study_id):
    conn = get_db_connection()
    study = conn.execute('SELECT * FROM studies WHERE id = ?', (study_id,)).fetchone()
    statements = conn.execute(
        'SELECT * FROM statements WHERE study_id = ?', (study_id,)
    ).fetchall()
    conn.close()

    if not study:
        return "研究不存在", 404

    grid_config = json.loads(study['grid_config'])
    grid = [{'score': int(k), 'limit': v} for k, v in sorted(grid_config.items())]

    return render_template(
        'sort.html',
        study=study,
        statements=[{'id': s['id'], 'text': s['text']} for s in statements],
        grid=grid
    )

@app.route('/study/<int:study_id>/submit', methods=['POST'])
def submit_study(study_id):
    data = request.json
    conn = get_db_connection()
    conn.execute(
        '''INSERT INTO results
           (study_id, participant_name, sort_data, interview_data, timestamp)
           VALUES (?, ?, ?, ?, ?)''',
        (
            study_id,
            data.get('name'),
            json.dumps(data.get('sort')),
            json.dumps(data.get('interview')),
            datetime.now()
        )
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

# ======================================
# Dashboard
# ======================================
@app.route('/study/<int:study_id>/dashboard')
def dashboard(study_id):
    conn = get_db_connection()
    study = conn.execute('SELECT * FROM studies WHERE id = ?', (study_id,)).fetchone()
    df_raw = pd.read_sql_query(
        'SELECT * FROM results WHERE study_id = ?', conn, params=(study_id,)
    )
    stmts = conn.execute(
        'SELECT id, text FROM statements WHERE study_id = ?', (study_id,)
    ).fetchall()
    conn.close()

    if df_raw.empty:
        return render_template('dashboard.html', study=study, plot_url=None)

    stmt_map = {str(s['id']): s['text'] for s in stmts}
    data = {}

    for _, row in df_raw.iterrows():
        scores = {}
        for score, cards in json.loads(row['sort_data']).items():
            for cid in cards:
                scores[f'Card_{cid}'] = int(score)
        data[row['participant_name']] = scores

    df = pd.DataFrame(data).fillna(0)
    if df.shape[1] < 2:
        return render_template('dashboard.html', study=study, plot_url=None)

    corr = df.corr()
    plt.figure(figsize=(8, 6))
    sns.heatmap(corr, annot=True, cmap='coolwarm', vmin=-1, vmax=1)
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close()
    plot_url = base64.b64encode(buf.getvalue()).decode()

    return render_template(
        'dashboard.html',
        study=study,
        plot_url=plot_url
    )

# ======================================
# Render 啟動點
# ======================================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

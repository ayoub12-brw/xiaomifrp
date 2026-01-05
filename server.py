
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import jwt
import datetime
DB = 'users.db'

# مفتاح التشفير لجلسات JWT
SECRET_KEY = 'your_secret_key_here'

from flask import send_file, Flask, request, jsonify, render_template_string, redirect, url_for
from functools import wraps
import os
from functools import wraps



app = Flask(__name__)

# --- ROUTE: HOME PAGE ---
@app.route('/')
def home():
    return render_template_string(home_html)

# --- ADMIN PAGE HTML TEMPLATE (مؤقت) ---
admin_html = '''
<html dir="rtl">
<head>
<title>لوحة الإدارة</title>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<style>
body { font-family: 'Cairo', Tahoma, Arial, sans-serif; background: #22232a; color: #e0e0e0; margin:0; }
.admin-header { background: linear-gradient(90deg, #00e6e6 0%, #0099ff 100%); color: #23242a; padding: 28px 0 18px 0; border-radius: 0 0 24px 24px; box-shadow: 0 4px 24px #00e6e655; text-align: center; }
.admin-header h1 { font-size: 2.2em; margin-bottom: 8px; letter-spacing: 1px; }
.admin-header p { font-size: 1.15em; }
.divider { border-bottom: 2px solid #00e6e6; margin: 32px auto 18px auto; max-width: 700px; opacity: 0.18; }
.stats-cards { display: flex; gap: 24px; justify-content: center; margin: 32px 0 18px 0; }
.stat-card { background: linear-gradient(135deg, #23242a 60%, #00e6e6 100%); color: #00e6e6; border-radius: 18px; box-shadow: 0 2px 16px #00e6e633; padding: 24px 32px; min-width: 180px; text-align: center; font-size: 1.18em; font-weight: bold; transition: transform 0.2s; }
.stat-card span { display: block; color: #fff; font-size: 2.1em; margin-bottom: 6px; font-weight: bold; }
.stat-card:hover { transform: scale(1.04); box-shadow: 0 6px 32px #00e6e655; }
.notif, .logs, .users-table { background: #18191d; border-radius: 14px; box-shadow: 0 2px 12px #0007; margin: 18px 0; padding: 18px; }
.notif h2, .logs h2, .users-table h2 { color: #00e6e6; margin-bottom: 12px; }
.users-table table { width: 100%; border-collapse: collapse; font-size: 1.08em; }
.users-table th, .users-table td { border: 1px solid #333; padding: 14px 10px; text-align: center; transition: background 0.2s; }
.users-table th { background: #00e6e6; color: #23242a; font-size: 1.1em; }
.users-table tr:nth-child(even) { background: #23242a; }
.users-table tr:nth-child(odd) { background: #22232a; }
.users-table tr:hover { background: #2a2d38; }
.users-table input[type="text"] { padding: 7px; border-radius: 6px; border: 1.5px solid #00e6e6; background: #23242a; color: #fff; font-size: 1em; width: 120px; }
.users-table select { padding: 6px; border-radius: 6px; border: 1.5px solid #00e6e6; background: #23242a; color: #fff; font-size: 1em; }
.users-table button { padding: 7px 18px; border-radius: 6px; border: none; cursor: pointer; font-weight: bold; font-size: 1em; margin: 0 2px; transition: background 0.2s, color 0.2s; }
.users-table .edit { background: linear-gradient(90deg, #0099ff 0%, #00e6e6 100%); color: #fff; }
.users-table .delete { background: linear-gradient(90deg, #ff4444 0%, #ff8888 100%); color: #fff; }
.users-table .edit:hover { background: linear-gradient(90deg, #007acc 0%, #00b3b3 100%); color: #fff; }
.users-table .delete:hover { background: linear-gradient(90deg, #cc0000 0%, #ff4444 100%); color: #fff; }
.search-box { margin-bottom: 12px; }
.search-box input { padding: 9px; border-radius: 6px; border: 1.5px solid #00e6e6; width: 230px; font-size: 1em; }
.search-box button { padding: 9px 20px; border-radius: 6px; border: none; background: #00e6e6; color: #23242a; font-weight: bold; margin-right: 8px; font-size: 1em; transition: background 0.2s, color 0.2s; }
.search-box button:hover { background: #0099ff; color: #fff; }
.msg { text-align: center; margin: 14px 0 0 0; font-size: 1.08em; z-index: 1; position: relative; padding: 10px 0; border-radius: 8px; transition: opacity 0.5s; }
.msg.error { color: #fff; background: #ff6666cc; border: 1.5px solid #ff4444; }
.msg.success { color: #fff; background: #00e676cc; border: 1.5px solid #00e676; }
.msg.info { color: #23242a; background: #00e6e6cc; border: 1.5px solid #00e6e6; }
footer { background: #18191d; color: #00e6e6; text-align: center; padding: 18px 0 10px 0; border-radius: 18px 18px 0 0; margin-top: 32px; font-size: 1.08em; box-shadow: 0 -2px 12px #0007; letter-spacing: 1px; }
@media (max-width: 900px) { .stats-cards { flex-direction: column; gap: 12px; align-items: center; } .stat-card { min-width: 120px; padding: 16px 8px; font-size: 1em; } }
@media (max-width: 700px) {
    .notif, .logs, .users-table, .admin-header, footer { padding: 8px !important; }
    .stat-card { padding: 10px 2px; font-size: 0.95em; }
    .users-table th, .users-table td { padding: 7px 2px; font-size: 0.95em; }
}
</style>
<script>
function searchUsers() {
    var input = document.getElementById('searchInput').value.toLowerCase();
    var rows = document.querySelectorAll('.users-table tbody tr');
    rows.forEach(function(row) {
        var email = row.querySelector('.user-email').textContent.toLowerCase();
        var username = row.querySelector('.user-username').textContent.toLowerCase();
        if (email.includes(input) || username.includes(input)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}
</script>
</head>
<body>
<div class="admin-header">
    <h1>لوحة الإدارة</h1>
    <p>مرحباً <b>{{ username }}</b> (<span style="color:#007acc">{{ email }}</span>)</p>
</div>
<div class="divider"></div>
<div class="stats-cards">
    <div class="stat-card">
        <span>{{ stats['users'] }}</span>
        مستخدم
    </div>
    <div class="stat-card">
        <span>{{ stats['logs'] }}</span>
        عملية
    </div>
    <div class="stat-card">
        <span>{{ stats['total_credits'] }}</span>
        إجمالي الرصيد
    </div>
</div>
<div style="max-width: 480px; margin: 0 auto 24px auto; background: #18191d; border-radius: 14px; box-shadow: 0 2px 12px #0007; padding: 18px;">
    <canvas id="statsChart" height="120"></canvas>
</div>
<div class="divider"></div>
<script>
const ctx = document.getElementById('statsChart').getContext('2d');
new Chart(ctx, {
    type: 'bar',
    data: {
        labels: ['المستخدمون', 'العمليات', 'إجمالي الرصيد'],
        datasets: [{
            label: 'إحصائيات عامة',
            data: [{{ stats['users'] }}, {{ stats['logs'] }}, {{ stats['total_credits'] }}],
            backgroundColor: [
                'rgba(0,230,230,0.7)',
                'rgba(0,153,255,0.7)',
                'rgba(0,230,102,0.7)'
            ],
            borderColor: [
                'rgba(0,230,230,1)',
                'rgba(0,153,255,1)',
                'rgba(0,230,102,1)'
            ],
            borderWidth: 2
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: { display: false },
            title: { display: true, text: 'إحصائيات النظام', color: '#00e6e6', font: { size: 18 } }
        },
        scales: {
            y: { beginAtZero: true, ticks: { color: '#fff', font: { size: 14 } }, grid: { color: '#333' } },
            x: { ticks: { color: '#fff', font: { size: 14 } }, grid: { color: '#333' } }
        }
    }
});
</script>
<div class="notif">
    <h2>الإشعارات</h2>
    <ul>{% for n in notifications %}<li>{{ n }}</li>{% endfor %}</ul>
</div>
<div class="users-table">
    <h2>المستخدمون</h2>
    <div class="search-box">
        <input id="searchInput" type="text" placeholder="بحث عن مستخدم..." onkeyup="searchUsers()">
        <button onclick="searchUsers()">بحث</button>
    </div>
    <table>
        <thead>
            <tr><th>الاسم</th><th>البريد</th><th>الرصيد</th><th>الدور</th><th>تعديل</th><th>حذف</th></tr>
        </thead>
        <tbody>
            {% for u in users %}
                        <tr>
                                <td class="user-username">
                                    <img src="https://ui-avatars.com/api/?name={{ u[1]|urlencode }}&background=00e6e6&color=23242a&rounded=true&size=32" alt="avatar" style="vertical-align:middle;border-radius:50%;margin-left:6px;width:32px;height:32px;box-shadow:0 1px 4px #00e6e655;">
                                    {{ u[1] }}
                                </td>
                                <td class="user-email">{{ u[2] }}</td>
                                <td>
                                    {{ u[4] }}
                                    <form method="post" action="/admin/add_credit" style="display:inline; margin-right:8px;">
                                        <input type="hidden" name="id" value="{{ u[0] }}">
                                        <input type="number" name="amount" min="1" max="100000" placeholder="+رصيد" style="width:60px; padding:3px 6px; border-radius:6px; border:1px solid #00e6e6; background:#23242a; color:#fff; font-size:0.95em;">
                                        <button type="submit" style="background:#00e676; color:#23242a; font-weight:bold; border:none; border-radius:6px; padding:4px 10px; margin-right:2px; cursor:pointer;">إضافة</button>
                                    </form>
                                </td>
                                <td>{{ u[5] }}</td>
                                <td>
                                    <form method="post" action="/admin/edit_user" style="display:inline;">
                                        <input type="hidden" name="id" value="{{ u[0] }}">
                                        <input type="text" name="username" value="{{ u[1] }}" style="width:90px;">
                                        <select name="role">
                                            <option value="user" {% if u[5]=='user' %}selected{% endif %}>user</option>
                                            <option value="admin" {% if u[5]=='admin' %}selected{% endif %}>admin</option>
                                        </select>
                                        <button class="edit" type="submit">حفظ</button>
                                    </form>
                                </td>
                                <td>
                                    <form method="post" action="/admin/delete_user" style="display:inline;" onsubmit="return confirm('هل أنت متأكد من حذف المستخدم؟');">
                                        <input type="hidden" name="id" value="{{ u[0] }}">
                                        <button class="delete" type="submit">حذف</button>
                                    </form>
                                </td>
<!-- إشعار فوري عند التعديل أو الحذف تم حذفه بناءً على طلبك -->
            # إضافة رصيد للمستخدم
            @app.route('/admin/add_credit', methods=['POST'])
            def admin_add_credit():
                user_id = request.form.get('id')
                amount = request.form.get('amount')
                try:
                    amount = int(amount)
                    if amount < 1:
                        raise ValueError
                except Exception:
                    return redirect(url_for('admin_panel', msg='قيمة الرصيد غير صحيحة', msg_type='error'))
                conn = sqlite3.connect(DB)
                c = conn.cursor()
                c.execute('UPDATE users SET credits = credits + ? WHERE id=?', (amount, user_id))
                c.execute('SELECT email FROM users WHERE id=?', (user_id,))
                user = c.fetchone()
                if user:
                    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (user[0], f'admin_add_credit(+{amount})'))
                    conn.commit()
                    msg = f'تمت إضافة {amount} رصيد بنجاح'
                    msg_type = 'success'
                else:
                    msg = 'حدث خطأ أثناء إضافة الرصيد'
                    msg_type = 'error'
                conn.close()
                return redirect(url_for('admin_panel', msg=msg, msg_type=msg_type))
            </tr>
            {% endfor %}
        </tbody>
    </table>
</div>
<div class="logs">
    <h2>سجل العمليات</h2>
    <ul>{% for l in logs %}<li>{{ l }}</li>{% endfor %}</ul>
</div>
</div>
<footer>
        &copy; {{ year|default(2026) }} <span style="color:#0099ff">Hanover Tool</span> | جميع الحقوق محفوظة
</footer>
<script>
// إخفاء الإشعار تلقائياً بعد 3 ثواني
window.onload = function() {
    var msg = document.getElementById('msgBox');
    if (msg) {
        setTimeout(function() {
            msg.style.opacity = 0;
            setTimeout(function(){ msg.style.display = 'none'; }, 500);
        }, 3000);
    }
}
</script>
</body></html>
'''

# --- REGISTRATION PAGE HTML TEMPLATE ---
register_html = '''
<html dir="rtl">
<head>
<title>تسجيل مستخدم جديد</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { background: linear-gradient(135deg, #18191d 0%, #23242a 100%); color: #e0e0e0; font-family: 'Cairo', Tahoma, Arial, sans-serif; margin:0; }
.navbar { background: rgba(35,36,42,0.98); color: #00e6e6; padding: 0; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 2px 8px #0003; position: sticky; top: 0; z-index: 10; }
.navbar .nav-links { display: flex; gap: 18px; margin-right: 18px; }
.navbar a { color: #00e6e6; text-decoration: none; font-weight: bold; padding: 18px 16px; transition: background 0.2s, color 0.2s; border-radius: 0 0 12px 12px; font-size: 18px; }
.navbar a:hover { background: #00e6e6; color: #23242a; }
.navbar .logo { font-size: 26px; font-weight: bold; margin-right: 18px; letter-spacing: 1px; }
.center-box { max-width: 420px; margin: 48px auto 24px auto; background: rgba(35,36,42,0.98); border-radius: 18px; box-shadow: 0 4px 32px #0007; padding: 36px 28px 28px 28px; position: relative; overflow: hidden; text-align: center; }
.center-title { color: #00e6e6; font-size: 2em; font-weight: bold; margin-bottom: 18px; letter-spacing: 1px; z-index: 1; position: relative; }
form label { display: block; margin-bottom: 7px; color: #00e6e6; font-weight: bold; font-size: 1.08em; text-align: right; }
input[type=text], input[type=email], input[type=password] { width: 100%; padding: 12px 12px; margin-bottom: 18px; border: 1.5px solid #00e6e6; border-radius: 8px; background: #18191d; color: #fff; font-size: 1.08em; outline: none; transition: border 0.2s; }
input[type=text]:focus, input[type=email]:focus, input[type=password]:focus { border: 1.5px solid #0099ff; }
button { width: 100%; background: linear-gradient(90deg, #00e6e6 0%, #0099ff 100%); color: #23242a; font-weight: bold; border: none; border-radius: 10px; padding: 14px 0; font-size: 1.15em; cursor: pointer; transition: background 0.2s, color 0.2s, box-shadow 0.2s; margin-top: 8px; box-shadow: 0 2px 12px #00e6e655; }
button:hover { background: linear-gradient(90deg, #00b3b3 0%, #007acc 100%); color: #fff; box-shadow: 0 4px 24px #00e6e655; }
.msg { text-align: center; margin: 14px 0 0 0; font-size: 1.08em; z-index: 1; position: relative; }
.msg.error { color: #ff6666; }
.msg.success { color: #00e676; }
.link { display: block; text-align: center; margin-top: 22px; color: #00e6e6; text-decoration: none; font-size: 1.08em; z-index: 1; position: relative; }
.link:hover { text-decoration: underline; color: #0099ff; }
@media (max-width: 500px) { .center-box { padding: 18px 6px; } .navbar .nav-links { gap: 8px; } .center-title { font-size: 1.3em; } }
</style>
</head>
<body>
<div class="navbar">
    <span class="logo">🔒 Hanover Tool</span>
    <div class="nav-links">
        <a href="/">الرئيسية</a>
        <a href="/register_page">تسجيل</a>
        <a href="/login_page">دخول</a>
    </div>
</div>
<div class="center-box">
<div class="center-title">تسجيل مستخدم جديد</div>
{% if error %}<div class="msg error">{{ error }}</div>{% endif %}
<form method="post" autocomplete="off">
    <label>اسم المستخدم</label>
    <input name="username" type="text" required>
    <label>البريد الإلكتروني</label>
    <input name="email" type="email" required>
    <label>كلمة المرور</label>
    <input name="password" type="password" required>
    <button type="submit">تسجيل</button>
</form>
<a class="link" href="/login_page">لديك حساب؟ سجل الدخول</a>
</div>
</body></html>
'''

# --- HTML TEMPLATES ---
contact_admin_html = '''
<html dir="rtl">
<head>
<title>مراسلة الإدارة</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { background: linear-gradient(135deg, #18191d 0%, #23242a 100%); color: #e0e0e0; font-family: 'Cairo', Tahoma, Arial, sans-serif; margin:0; }
.navbar { background: rgba(35,36,42,0.98); color: #00e6e6; padding: 0; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 2px 8px #0003; position: sticky; top: 0; z-index: 10; }
.navbar .nav-links { display: flex; gap: 18px; margin-right: 18px; }
.navbar a { color: #00e6e6; text-decoration: none; font-weight: bold; padding: 18px 16px; transition: background 0.2s, color 0.2s; border-radius: 0 0 12px 12px; font-size: 18px; }
.navbar a:hover { background: #00e6e6; color: #23242a; }
.navbar .logo { font-size: 26px; font-weight: bold; margin-right: 18px; letter-spacing: 1px; }
.profile-box { max-width: 420px; margin: 48px auto 24px auto; background: rgba(35,36,42,0.98); border-radius: 18px; box-shadow: 0 4px 32px #0007; padding: 36px 28px 28px 28px; position: relative; overflow: hidden; text-align: center; }
.profile-title { color: #00e6e6; font-size: 2em; font-weight: bold; margin-bottom: 8px; letter-spacing: 1px; z-index: 1; }
.profile-info { font-size: 1.12em; margin-bottom: 18px; z-index: 1; position: relative; }
.profile-info span { display: block; margin-bottom: 7px; }
.profile-credits { color: #00e676; font-size: 1.18em; font-weight: bold; margin-bottom: 18px; }
.profile-actions { margin-bottom: 18px; }
.profile-actions a { background: linear-gradient(90deg, #00e6e6 0%, #0099ff 100%); color: #23242a; font-weight: bold; border: none; border-radius: 10px; padding: 10px 24px; font-size: 1.08em; margin: 0 8px 8px 8px; text-decoration: none; transition: background 0.2s, color 0.2s, box-shadow 0.2s; box-shadow: 0 2px 12px #00e6e655; display: inline-block; }
.profile-actions a:hover { background: linear-gradient(90deg, #00b3b3 0%, #007acc 100%); color: #fff; box-shadow: 0 4px 24px #00e6e655; }
.logs-box { max-width: 600px; margin: 0 auto 32px auto; background: rgba(24,25,29,0.98); border-radius: 14px; box-shadow: 0 2px 12px #0003; padding: 24px 18px 18px 18px; position: relative; overflow-x: auto; }
.logs-title { color: #00e6e6; font-size: 1.2em; font-weight: bold; margin-bottom: 12px; }
table.logs-table { width: 100%; border-collapse: collapse; margin-bottom: 0; }
table.logs-table th, table.logs-table td { border: 1px solid #444; padding: 7px 5px; text-align: center; font-size: 1em; }
table.logs-table th { background: #222; color: #00e6e6; }
table.logs-table tr:nth-child(even) { background: #222; }
@media (max-width: 600px) { .profile-box, .logs-box { padding: 10px 2px; } .navbar .nav-links { gap: 8px; } .profile-title { font-size: 1.3em; } }
</style>
</head>
<body>

    </div>
</div>
<div class="logs-box">
    <div class="logs-title">سجل العمليات الأخيرة</div>
    <table class="logs-table">
        <tr><th>العملية</th><th>الوقت</th></tr>
        {% for log in logs %}
        <tr><td>{{ log[0] }}</td><td>{{ log[1] }}</td></tr>
        {% endfor %}
    </table>
</div>
</body></html>
'''

# ...existing code...


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            parts = auth_header.split()
            if len(parts) == 2 and parts[0] == 'Bearer':
                token = parts[1]
        if not token:
            return jsonify({'error': 'Token is missing!'}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            current_user_email = data['email']
        except Exception:
            return jsonify({'error': 'Token is invalid or expired!'}), 401
        return f(current_user_email, *args, **kwargs)
    return decorated



# --- HOME PAGE HTML TEMPLATE ---
home_html = '''
<html dir="rtl">
<head>
<title>Hanover Tool - الرئيسية</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { background: linear-gradient(135deg, #18191d 0%, #23242a 100%); color: #e0e0e0; font-family: 'Cairo', Tahoma, Arial, sans-serif; margin:0; }
.navbar { background: rgba(35,36,42,0.98); color: #00e6e6; padding: 0; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 2px 8px #0003; position: sticky; top: 0; z-index: 10; }
.navbar .nav-links { display: flex; gap: 18px; margin-right: 18px; }
.navbar a { color: #00e6e6; text-decoration: none; font-weight: bold; padding: 18px 16px; transition: background 0.2s, color 0.2s; border-radius: 0 0 12px 12px; font-size: 18px; }
.navbar a:hover { background: #00e6e6; color: #23242a; }
.navbar .logo { font-size: 26px; font-weight: bold; margin-right: 18px; letter-spacing: 1px; }
.hero { max-width: 700px; margin: 48px auto 24px auto; background: rgba(35,36,42,0.98); border-radius: 18px; box-shadow: 0 4px 32px #0007; padding: 36px 28px 28px 28px; position: relative; overflow: hidden; text-align: center; }
.hero:before { content: ''; position: absolute; top: -60px; left: -60px; width: 180px; height: 180px; background: radial-gradient(circle, #00e6e6 0%, transparent 70%); opacity: 0.10; z-index: 0; }
.hero h1 { color: #00e6e6; font-size: 2em; font-weight: bold; margin-bottom: 18px; letter-spacing: 1px; z-index: 1; position: relative; }
.hero p { color: #e0e0e0; font-size: 1.08em; margin-bottom: 24px; z-index: 1; position: relative; }
.hero .cta-btn { background: linear-gradient(90deg, #00e6e6 0%, #0099ff 100%); color: #23242a; font-weight: bold; border: none; border-radius: 12px; padding: 18px 48px; font-size: 22px; cursor: pointer; transition: background 0.2s, color 0.2s, box-shadow 0.2s; margin: 0 12px 24px 12px; box-shadow: 0 2px 12px #00e6e655; }
.hero .cta-btn:hover { background: linear-gradient(90deg, #00b3b3 0%, #007acc 100%); color: #fff; box-shadow: 0 4px 24px #00e6e655; }
.features { display: flex; flex-wrap: wrap; justify-content: center; gap: 32px; margin-top: 48px; z-index: 1; position: relative; }
.feature { background: rgba(24,25,29,0.98); border-radius: 16px; box-shadow: 0 2px 12px #0003; padding: 32px 22px; min-width: 220px; max-width: 270px; text-align: center; border: 1.5px solid #00e6e633; transition: transform 0.18s, box-shadow 0.18s; }
.feature:hover { transform: translateY(-6px) scale(1.04); box-shadow: 0 8px 32px #00e6e655; }
.feature h3 { color: #00e6e6; margin-bottom: 12px; font-size: 1.25em; }
.feature p { color: #e0e0e0; font-size: 1.08em; }
@media (max-width: 900px) { .hero { padding: 18px 6px; } .features { flex-direction: column; align-items: center; } }
</style>
</head>
<body>
<div class="navbar">
    <span class="logo">🔒 Hanover Tool</span>
    <div class="nav-links">
        <a href="/">الرئيسية</a>
        <a href="/register_page">تسجيل</a>
        <a href="/login_page">دخول</a>
    </div>
</div>
<div class="hero">
    <h1>مرحبا بك في سيرفر الخدمات الاحترافي</h1>
    <p>منصة موحدة لإدارة المستخدمين، شحن الرصيد، تنفيذ العمليات التقنية، تقارير مفصلة، دعم الوضع الليلي، وواجهة عربية بالكامل.</p>
    <a href="/register_page"><button class="cta-btn">ابدأ الآن</button></a>
    <a href="/login_page"><button class="cta-btn">تسجيل الدخول</button></a>
    <div class="features">
        <div class="feature">
            <h3>إدارة المستخدمين</h3>
            <p>تسجيل، دخول، تعديل، حذف، وتغيير كلمة المرور بسهولة وأمان.</p>
        </div>
        <div class="feature">
            <h3>شحن الرصيد</h3>
            <p>نظام رصيد متكامل مع سجل عمليات لكل مستخدم.</p>
        </div>
        <div class="feature">
            <h3>لوحة إدارة متقدمة</h3>
            <p>إحصائيات، إشعارات، إدارة شاملة للمستخدمين والعمليات.</p>
        </div>
        <div class="feature">
            <h3>دعم الوضع الليلي</h3>
            <p>واجهة عصرية متجاوبة تدعم الوضع الليلي والنهاري.</p>
        </div>
    </div>
</div>
</body></html>
'''
@app.route('/register_page', methods=['GET', 'POST'])
def register_page():
    error = msg = ''
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        if not username or not email or not password:
            error = 'يرجى إدخال جميع الحقول'
        else:
            try:
                conn = sqlite3.connect(DB)
                c = conn.cursor()
                c.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                          (username, email, generate_password_hash(password)))
                conn.commit()
                msg = 'تم التسجيل بنجاح!'
            except sqlite3.IntegrityError:
                error = 'البريد الإلكتروني مسجل بالفعل'
            finally:
                try:
                    conn.close()
                except:
                    pass
    return render_template_string(register_html, error=error, msg=msg)

@app.route('/login_page', methods=['GET', 'POST'])
def login_page():
    error = msg = ''
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute('SELECT password_hash, username, role FROM users WHERE email=?', (email,))
        row = c.fetchone()
        conn.close()
        if row and check_password_hash(row[0], password):
            # Generate JWT token
            token = jwt.encode({
                'email': email,
                'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=12)
            }, SECRET_KEY, algorithm="HS256")
            if row[2] == 'admin':
                resp = redirect(url_for('admin_panel', email=email))
            else:
                resp = redirect(url_for('profile'))
            # تعيين الكوكيز بشكل صحيح
            resp.set_cookie('token', token, httponly=True, samesite='None', secure=False, path='/')
            return resp
        else:
            error = 'بيانات الدخول غير صحيحة!'
    # إذا كان الطلب GET أو فشل الدخول، أظهر صفحة HTML مع جافاسكريبت لتخزين التوكن
    login_html_js = '''
<html dir="rtl">
<head>
<title>تسجيل الدخول</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body { background: linear-gradient(135deg, #18191d 0%, #23242a 100%); color: #e0e0e0; font-family: 'Cairo', Tahoma, Arial, sans-serif; margin:0; }
.navbar { background: rgba(35,36,42,0.98); color: #00e6e6; padding: 0 0 0 0; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 2px 8px #0003; position: sticky; top: 0; z-index: 10; }
.navbar .nav-links { display: flex; gap: 18px; margin-right: 18px; }
.navbar a { color: #00e6e6; text-decoration: none; font-weight: bold; padding: 18px 16px; transition: background 0.2s, color 0.2s; border-radius: 0 0 12px 12px; font-size: 18px; }
.navbar a:hover { background: #00e6e6; color: #23242a; }
.navbar .logo { font-size: 26px; font-weight: bold; margin-right: 18px; letter-spacing: 1px; }
.center-box { max-width: 420px; margin: 48px auto 24px auto; background: rgba(35,36,42,0.98); border-radius: 18px; box-shadow: 0 4px 32px #0007; padding: 36px 28px 28px 28px; position: relative; overflow: hidden; text-align: center; }
.center-box:before { content: ''; position: absolute; top: -60px; left: -60px; width: 180px; height: 180px; background: radial-gradient(circle, #00e6e6 0%, transparent 70%); opacity: 0.10; z-index: 0; }
.center-title { color: #00e6e6; font-size: 2em; font-weight: bold; margin-bottom: 18px; letter-spacing: 1px; z-index: 1; position: relative; }
form label { display: block; margin-bottom: 7px; color: #00e6e6; font-weight: bold; font-size: 1.08em; text-align: right; }
input[type=email], input[type=password] { width: 100%; padding: 12px 12px; margin-bottom: 18px; border: 1.5px solid #00e6e6; border-radius: 8px; background: #18191d; color: #fff; font-size: 1.08em; outline: none; transition: border 0.2s; }
input[type=email]:focus, input[type=password]:focus { border: 1.5px solid #0099ff; }
button { width: 100%; background: linear-gradient(90deg, #00e6e6 0%, #0099ff 100%); color: #23242a; font-weight: bold; border: none; border-radius: 10px; padding: 14px 0; font-size: 1.15em; cursor: pointer; transition: background 0.2s, color 0.2s, box-shadow 0.2s; margin-top: 8px; box-shadow: 0 2px 12px #00e6e655; }
button:hover { background: linear-gradient(90deg, #00b3b3 0%, #007acc 100%); color: #fff; box-shadow: 0 4px 24px #00e6e655; }
.msg { text-align: center; margin: 14px 0 0 0; font-size: 1.08em; z-index: 1; position: relative; }
.msg.error { color: #ff6666; }
.msg.success { color: #00e676; }
.link { display: block; text-align: center; margin-top: 22px; color: #00e6e6; text-decoration: none; font-size: 1.08em; z-index: 1; position: relative; }
.link:hover { text-decoration: underline; color: #0099ff; }
@media (max-width: 500px) { .center-box { padding: 18px 6px; } .navbar .nav-links { gap: 8px; } .center-title { font-size: 1.3em; } }
</style>
</head>
<body>
<div class="navbar">
    <span class="logo">🔒 Hanover Tool</span>
    <div class="nav-links">
        <a href="/">الرئيسية</a>
        <a href="/register_page">تسجيل</a>
        <a href="/login_page">دخول</a>
    </div>
</div>
<div class="center-box">
<div class="center-title">تسجيل الدخول</div>
<form id="loginForm" method="post" autocomplete="off">
    <label>البريد الإلكتروني</label>
    <input name="email" type="email" required>
    <label>كلمة المرور</label>
    <input name="password" type="password" required>
    <button type="submit">دخول</button>
</form>
<div id="loginMsg"></div>
<a class="link" href="/register_page">مستخدم جديد؟ سجل الآن</a>
</div>
<script>
document.getElementById('loginForm').onsubmit = async function(e) {
    e.preventDefault();
    const form = e.target;
    const email = form.email.value;
    const password = form.password.value;
    const msgDiv = document.getElementById('loginMsg');
    msgDiv.textContent = '';
    try {
        const res = await fetch('/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });
        const data = await res.json();
        if (res.ok && data.token) {
            localStorage.setItem('token', data.token);
            msgDiv.innerHTML = '<span style="color:green">تم تسجيل الدخول بنجاح! سيتم تحويلك للملف الشخصي...</span>';
            setTimeout(() => { window.location = '/profile'; }, 1000);
        } else {
            msgDiv.innerHTML = '<span style="color:red">' + (data.error || 'فشل تسجيل الدخول!') + '</span>';
        }
    } catch (err) {
        msgDiv.innerHTML = '<span style="color:red">خطأ في الاتصال بالسيرفر</span>';
    }
};
</script>
</body></html>
'''
    return render_template_string(login_html_js, error=error, msg=msg)


# --- لوحة الإدارة المطورة ---
@app.route('/admin', methods=['GET'])
def admin_panel():
    email = request.args.get('email')
    # إذا لم يوجد بريد في الرابط أو التوكن، استخدم بريد الأدمن الافتراضي
    if not email:
        token = None
        token = request.cookies.get('token')
        if not token and 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            parts = auth_header.split()
            if len(parts) == 2 and parts[0] == 'Bearer':
                token = parts[1]
        if token:
            try:
                data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
                email = data['email']
            except Exception:
                pass
    if not email or email.strip() == '':
        # بريد الأدمن الافتراضي
        email = 'alatria199@gmail.com'
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT username, role FROM users WHERE email=?', (email,))
    user = c.fetchone()
    # إذا كان البريد هو بريد الأدمن المطلوب، اجبر الدور على 'admin' في قاعدة البيانات
    if user and email == 'alatria199@gmail.com' and user[1] != 'admin':
        c.execute("UPDATE users SET role='admin' WHERE email=?", (email,))
        conn.commit()
        c.execute('SELECT username, role FROM users WHERE email=?', (email,))
        user = c.fetchone()
    if not user:
        conn.close()
        return 'غير مصرح: المستخدم غير موجود'
    if user[1] != 'admin':
        conn.close()
        return 'غير مصرح: هذا الحساب ليس أدمن'
    # إحصائيات
    c.execute('SELECT COUNT(*) FROM users')
    users_count = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM logs')
    logs_count = c.fetchone()[0]
    c.execute('SELECT SUM(credits) FROM users')
    total_credits = c.fetchone()[0] or 0
    # إشعارات عشوائية (مثال)
    notifications = []
    c.execute('SELECT user_email, action, timestamp FROM logs ORDER BY timestamp DESC LIMIT 3')
    for l in c.fetchall():
        notifications.append(f"{l[1]} بواسطة {l[0]} في {l[2]}")
    # المستخدمون
    c.execute('SELECT * FROM users ORDER BY id DESC')
    users = c.fetchall()
    # سجل العمليات
    c.execute('SELECT * FROM logs ORDER BY timestamp DESC LIMIT 50')
    logs = c.fetchall()
    conn.close()
    stats = {'users': users_count, 'logs': logs_count, 'total_credits': total_credits}
    # التقاط رسالة إشعار من الرابط إذا وجدت
    msg = request.args.get('msg', '')
    msg_type = request.args.get('msg_type', 'success')
    return render_template_string(admin_html, username=user[0], email=email, logs=logs, users=users, stats=stats, notifications=notifications, msg=msg, msg_type=msg_type)



# --- صفحة الملف الشخصي عبر جافاسكريبت ---
@app.route('/profile', methods=['GET'])
def profile():
    profile_html = '''
<html dir="rtl">
<head>
<title>ملفي الشخصي</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@700&display=swap" rel="stylesheet">
<style>
body { background: linear-gradient(135deg, #18191d 0%, #23242a 100%); color: #e0e0e0; font-family: 'Cairo', Tahoma, Arial, sans-serif; margin:0; }
.navbar { background: rgba(35,36,42,0.98); color: #00e6e6; padding: 0; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 2px 8px #0003; position: sticky; top: 0; z-index: 10; }
.navbar .nav-links { display: flex; gap: 18px; margin-right: 18px; }
.navbar a { color: #00e6e6; text-decoration: none; font-weight: bold; padding: 18px 16px; transition: background 0.2s, color 0.2s; border-radius: 0 0 12px 12px; font-size: 18px; }
.navbar a:hover { background: #00e6e6; color: #23242a; }
.navbar .logo { font-size: 26px; font-weight: bold; margin-right: 18px; letter-spacing: 1px; }
.profile-box { max-width: 420px; margin: 48px auto 24px auto; background: rgba(35,36,42,0.98); border-radius: 18px; box-shadow: 0 4px 32px #0007; padding: 36px 28px 28px 28px; position: relative; overflow: hidden; text-align: center; }
.profile-box:before { content: ''; position: absolute; top: -60px; left: -60px; width: 180px; height: 180px; background: radial-gradient(circle, #00e6e6 0%, transparent 70%); opacity: 0.10; z-index: 0; }
.profile-avatar { width: 96px; height: 96px; border-radius: 50%; border: 3px solid #00e6e6; margin-bottom: 18px; box-shadow: 0 2px 12px #00e6e655; background: #fff; }
.profile-title { color: #00e6e6; font-size: 2em; font-weight: bold; margin-bottom: 8px; letter-spacing: 1px; z-index: 1; position: relative; }
.profile-info { font-size: 1.12em; margin-bottom: 18px; z-index: 1; position: relative; }
.profile-info span { display: block; margin-bottom: 7px; }
.profile-credits { color: #00e676; font-size: 1.18em; font-weight: bold; margin-bottom: 18px; }
.profile-actions { margin-bottom: 18px; }
.profile-actions a { background: linear-gradient(90deg, #00e6e6 0%, #0099ff 100%); color: #23242a; font-weight: bold; border: none; border-radius: 10px; padding: 10px 24px; font-size: 1.08em; margin: 0 8px 8px 8px; text-decoration: none; transition: background 0.2s, color 0.2s, box-shadow 0.2s; box-shadow: 0 2px 12px #00e6e655; display: inline-block; }
.profile-actions a:hover { background: linear-gradient(90deg, #00b3b3 0%, #007acc 100%); color: #fff; box-shadow: 0 4px 24px #00e6e655; }
.logs-box { max-width: 600px; margin: 0 auto 32px auto; background: rgba(24,25,29,0.98); border-radius: 14px; box-shadow: 0 2px 12px #0003; padding: 24px 18px 18px 18px; position: relative; overflow-x: auto; }
.logs-title { color: #00e6e6; font-size: 1.2em; font-weight: bold; margin-bottom: 12px; }
table.logs-table { width: 100%; border-collapse: collapse; margin-bottom: 0; }
table.logs-table th, table.logs-table td { border: 1px solid #444; padding: 7px 5px; text-align: center; font-size: 1em; }
table.logs-table th { background: #222; color: #00e6e6; }
table.logs-table tr:nth-child(even) { background: #222; }
@media (max-width: 600px) { .profile-box, .logs-box { padding: 10px 2px; } .navbar .nav-links { gap: 8px; } .profile-title { font-size: 1.3em; } }
</style>
</head>
<body>
<!-- تم حذف إشعار الرسائل بناءً على طلبك -->
<div class="navbar">
    <span class="logo">🔒 سيرفر الخدمات</span>
    <div class="nav-links" id="navLinks">
        <a href="/">الرئيسية</a>
        <a href="/profile">ملفي</a>
        <a href="/change_password">تغيير كلمة المرور</a>
        <a href="/logout" onclick="localStorage.removeItem('token');window.location='/login_page';return false;">تسجيل الخروج</a>
    </div>
</div>
<div class="profile-box" id="profileBox">
    <div style="color:#00e6e6;font-size:1.2em;">جاري تحميل بياناتك...</div>
</div>
<div class="logs-box" id="logsBox" style="display:none;"></div>
<script>
// إذا لم يوجد توكن، أعد التوجيه لتسجيل الدخول
const token = localStorage.getItem('token');
if (!token) {
    window.location = '/login_page';
}
// جلب بيانات الملف الشخصي
fetch('/api/profile', {
    headers: { 'Authorization': 'Bearer ' + token }
}).then(async res => {
    if (!res.ok) {
        localStorage.removeItem('token');
        window.location = '/login_page';
        return;
    }
    const data = await res.json();
    // زر لوحة الإدارة للأدمن فقط
    if (data.role && data.role === 'admin') {
        const navLinks = document.getElementById('navLinks');
        if (navLinks && !document.getElementById('adminLink')) {
            const adminA = document.createElement('a');
            adminA.href = '/admin';
            adminA.id = 'adminLink';
            adminA.textContent = 'لوحة الإدارة';
            navLinks.insertBefore(adminA, navLinks.children[1]);
        }
    }
    // بناء الصفحة ديناميكياً
    const avatar_url = `https://ui-avatars.com/api/?name=${encodeURIComponent(data.username)}&background=00e6e6&color=23242a&rounded=true&size=128`;
    let html = `<img class='profile-avatar' src='${avatar_url}' alt='avatar'>`;
    html += `<div class='profile-title'>👤 ${data.username}</div>`;
    html += `<div class='profile-info'>`;
    html += `<span>البريد الإلكتروني: <b>${data.email}</b></span>`;
    html += `<span>الدور: <b>${data.role}</b></span>`;
    html += `<span>آخر دخول: <b>${data.last_login || 'غير متوفر'}</b></span>`;
    html += `</div>`;
    html += `<div class='profile-credits'>الرصيد الحالي: ${data.credits} كريديت</div>`;
    if (data.low_credit) html += `<div style='color:#ff6666; font-weight:bold; margin-bottom:12px;'>⚠️ تنبيه: رصيدك منخفض جداً، يرجى الشحن قريباً!</div>`;
    html += `<div class='profile-actions'>`;
    html += `<a href='/edit_profile'>تعديل بياناتي</a>`;
    html += `<a href='/change_password'>تغيير كلمة المرور</a>`;
    html += `<a href='/contact_admin'>مراسلة الإدارة</a>`;
    html += `<a href='/'>العودة للرئيسية</a>`;
    html += `</div>`;
    document.getElementById('profileBox').innerHTML = html;
    // سجل العمليات
    let logsHtml = `<div class='logs-title'>سجل العمليات الأخيرة</div><table class='logs-table'><tr><th>العملية</th><th>الوقت</th></tr>`;
    for (const l of data.logs) {
        logsHtml += `<tr><td>${l[0]}</td><td>${l[1]}</td></tr>`;
    }
    logsHtml += `</table>`;
    const logsBox = document.getElementById('logsBox');
    logsBox.innerHTML = logsHtml;
    logsBox.style.display = '';
}).catch(() => {
    localStorage.removeItem('token');
    window.location = '/login_page';
});
</script>
</body></html>
'''
    return profile_html

# API endpoint لبيانات الملف الشخصي
@app.route('/api/profile', methods=['GET'])
@token_required
def api_profile(current_user_email):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT username, email, credits, role FROM users WHERE email=?', (current_user_email,))
    user = c.fetchone()
    if not user:
        conn.close()
        return {'error': 'المستخدم غير موجود'}, 404
    username, email, credits, role = user
    c.execute('SELECT MAX(timestamp) FROM logs WHERE user_email=? AND action="login"', (current_user_email,))
    last_login = c.fetchone()[0]
    c.execute('SELECT action, timestamp FROM logs WHERE user_email=? ORDER BY timestamp DESC LIMIT 10', (current_user_email,))
    logs = c.fetchall()
    conn.close()
    low_credit = credits <= 2
    return {
        'username': username,
        'email': email,
        'credits': credits,
        'role': role,
        'last_login': last_login,
        'logs': logs,
        'low_credit': low_credit
    }

# شحن رصيد
@app.route('/admin/add_credit', methods=['POST'])
def admin_add_credit():
    email = request.form.get('email')
    amount = int(request.form.get('amount', 0))
    if not email or amount <= 0:
        return 'بيانات غير صحيحة'
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('UPDATE users SET credits = credits + ? WHERE email=?', (amount, email))
    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (email, f'admin_add_credit {amount}'))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel', email=request.args.get('admin_email', email)))

# تعديل مستخدم
@app.route('/admin/edit_user', methods=['POST'])
def admin_edit_user():
    user_id = request.form.get('id')
    username = request.form.get('username')
    role = request.form.get('role')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('UPDATE users SET username=?, role=? WHERE id=?', (username, role, user_id))
    # سجل العملية باسم المستخدم
    c.execute('SELECT email FROM users WHERE id=?', (user_id,))
    user = c.fetchone()
    if user:
        c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (user[0], 'admin_edit_user'))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_panel', msg='تم حفظ التعديلات بنجاح', msg_type='success'))

# حذف مستخدم
@app.route('/admin/delete_user', methods=['POST'])
def admin_delete_user():
    user_id = request.form.get('id')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT email FROM users WHERE id=?', (user_id,))
    user = c.fetchone()
    if user and user[0] == 'alatria199@gmail.com':
        msg = 'لا يمكن حذف الأدمن الرئيسي من النظام!'
        msg_type = 'error'
    elif user:
        c.execute('DELETE FROM users WHERE id=?', (user_id,))
        c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (user[0], 'admin_delete_user'))
        conn.commit()
        msg = 'تم حذف المستخدم بنجاح'
        msg_type = 'success'
    else:
        msg = 'حدث خطأ أثناء الحذف'
        msg_type = 'error'
    conn.close()
    return redirect(url_for('admin_panel', msg=msg, msg_type=msg_type))

# سجل عمليات مفصل لكل مستخدم
@app.route('/user_logs', methods=['GET'])
@token_required
def user_logs(current_user_email):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT action, timestamp FROM logs WHERE user_email=? ORDER BY timestamp DESC LIMIT 30', (current_user_email,))
    logs = c.fetchall()
    conn.close()
    return jsonify({'logs': logs})

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not email or not password:
        return jsonify({'error': 'يرجى إدخال اسم المستخدم والبريد وكلمة المرور'}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                  (username, email, generate_password_hash(password)))
        conn.commit()
        # سجل العملية
        c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (email, 'register'))
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({'error': 'البريد الإلكتروني مسجل بالفعل'}), 400
    finally:
        conn.close()
    return jsonify({'message': 'تم التسجيل بنجاح!'})

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT password_hash, credits, username, role FROM users WHERE email=?', (email,))
    row = c.fetchone()
    # إذا كان البريد هو بريد الأدمن المطلوب، اجبر الدور على 'admin'
    if row and email == 'alatria199@gmail.com':
        role = 'admin'
        # تحديث الدور في قاعدة البيانات إذا لم يكن كذلك
        if row[3] != 'admin':
            conn2 = sqlite3.connect(DB)
            c2 = conn2.cursor()
            c2.execute("UPDATE users SET role='admin' WHERE email=?", (email,))
            conn2.commit()
            conn2.close()
    else:
        role = row[3] if row else None
    conn.close()
    if row and check_password_hash(row[0], password):
        token = jwt.encode({
            'email': email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=12)
        }, SECRET_KEY, algorithm="HS256")
        # سجل العملية
        conn = sqlite3.connect(DB)
        c = conn.cursor()
        c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (email, 'login'))
        conn.commit()
        conn.close()
        return jsonify({'message': 'تم تسجيل الدخول بنجاح!', 'token': token, 'credits': row[1], 'username': row[2], 'role': role})
    else:
        return jsonify({'error': 'بيانات الدخول غير صحيحة!'}), 401

@app.route('/get_credits', methods=['GET'])
@token_required
def get_credits(current_user_email):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    conn.close()
    if row:
        return jsonify({'credits': row[0]})
    else:
        return jsonify({'error': 'المستخدم غير موجود'}), 404

@app.route('/bypass_request', methods=['POST'])
@token_required
def bypass_request(current_user_email):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    credits = row[0]
    if credits <= 0:
        conn.close()
        return jsonify({'error': 'لا يوجد رصيد كافٍ'}), 403
    new_credits = credits - 1
    c.execute('UPDATE users SET credits=? WHERE email=?', (new_credits, current_user_email))
    conn.commit()
    conn.close()
    # TODO: تنفيذ سكريبت bypass حقيقي هنا
    return jsonify({'message': 'تم بدء عملية Bypass', 'credits': new_credits})

@app.route('/logout', methods=['POST'])
@token_required
def logout(current_user_email):
    # JWT stateless، تسجيل الخروج هو حذف التوكن من جهة العميل
    return jsonify({'message': 'تم تسجيل الخروج بنجاح!'})
# --- FLASH ENDPOINT ---
@app.route('/flash', methods=['POST'])
@token_required
def flash(current_user_email):
    data = request.json
    model = data.get('model')
    firmware = data.get('firmware')
    if not model or not firmware:
        return jsonify({'error': 'يرجى إدخال الموديل وملف الفيرموير'}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    credits = row[0]
    if credits < 3:
        conn.close()
        return jsonify({'error': 'لا يوجد رصيد كافٍ (3 كريديت مطلوبة)'})
    new_credits = credits - 3
    c.execute('UPDATE users SET credits=? WHERE email=?', (new_credits, current_user_email))
    conn.commit()
    conn.close()
    # هنا يتم تنفيذ عملية التفليش الحقيقية
    # سجل العملية
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (current_user_email, f'flash {model}'))
    conn.commit()
    conn.close()
    return jsonify({'message': 'تم التفليش بنجاح!', 'credits': new_credits})

@app.route('/api/reset_frp', methods=['POST'])
@token_required
def api_reset_frp(current_user_email):
    data = request.json or {}
    model = data.get('model')
    if not model:
        return jsonify({'error': 'يرجى إدخال الموديل'}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    credits = row[0]
    if credits < 1:
        conn.close()
        return jsonify({'error': 'لا يوجد رصيد كافٍ (1 كريديت مطلوبة)'}), 403
    new_credits = credits - 1
    c.execute('UPDATE users SET credits=? WHERE email=?', (new_credits, current_user_email))
    conn.commit()
    conn.close()
    # هنا يتم تنفيذ عملية reset FRP الحقيقية (يمكنك ربط سكريبت خارجي هنا)
    # سجل العملية
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (current_user_email, f'reset_frp {model}'))
    conn.commit()
    conn.close()
    return jsonify({'message': 'تم تنفيذ عملية reset FRP بنجاح!', 'credits': new_credits})

# --- OPERATION ENDPOINT ---
@app.route('/operation', methods=['POST'])
@token_required
def operation(current_user_email):
    data = request.json
    op = data.get('operation')
    if not op:
        return jsonify({'error': 'يرجى تحديد العملية المطلوبة'}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    credits = row[0]
    # كل العمليات تستهلك 1 كريديت
    if credits < 1:
        conn.close()
        return jsonify({'error': 'لا يوجد رصيد كافٍ'}), 403
    new_credits = credits - 1
    c.execute('UPDATE users SET credits=? WHERE email=?', (new_credits, current_user_email))
    conn.commit()
    conn.close()
    # سجل العملية
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (current_user_email, f'operation {op}'))
    conn.commit()
    conn.close()
    return jsonify({'message': f'تم تنفيذ العملية ({op}) بنجاح!', 'credits': new_credits})

# --- MI ASSISTANT ENDPOINT ---
@app.route('/mi_assistant', methods=['POST'])
@token_required
def mi_assistant(current_user_email):
    data = request.json
    op = data.get('operation')
    if not op:
        return jsonify({'error': 'يرجى تحديد العملية المطلوبة'}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    credits = row[0]
    # كل عمليات Mi Assistant تستهلك 3 كريديت
    if credits < 3:
        conn.close()
        return jsonify({'error': 'لا يوجد رصيد كافٍ (3 كريديت مطلوبة)'})
    new_credits = credits - 3
    c.execute('UPDATE users SET credits=? WHERE email=?', (new_credits, current_user_email))
    conn.commit()
    conn.close()
    # سجل العملية
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (current_user_email, f'mi_assistant {op}'))
    conn.commit()
    conn.close()
    return jsonify({'message': f'تم تنفيذ عملية Mi Assistant ({op}) بنجاح!', 'credits': new_credits})

# --- OPLUS LOGIN ENDPOINT ---
@app.route('/oplus_login', methods=['POST'])
@token_required
def oplus_login(current_user_email):
    data = request.json
    op = data.get('operation')
    if not op:
        return jsonify({'error': 'يرجى تحديد العملية المطلوبة'}), 400
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT credits FROM users WHERE email=?', (current_user_email,))
    row = c.fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'المستخدم غير موجود'}), 404
    credits = row[0]
    # كل عمليات Oplus/Realme/Oneplus تستهلك 3 كريديت
    if credits < 3:
        conn.close()
        return jsonify({'error': 'لا يوجد رصيد كافٍ (3 كريديت مطلوبة)'})
    new_credits = credits - 3
    c.execute('UPDATE users SET credits=? WHERE email=?', (new_credits, current_user_email))
    conn.commit()
    conn.close()
    # سجل العملية
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('INSERT INTO logs (user_email, action) VALUES (?, ?)', (current_user_email, f'oplus_login {op}'))
    conn.commit()
    conn.close()
    return jsonify({'message': f'تم تنفيذ عملية Oplus/Realme/Oneplus ({op}) بنجاح!', 'credits': new_credits})

def init_db():
    # حذف قاعدة البيانات القديمة تلقائياً
    if os.path.exists(DB):
        os.remove(DB)
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        credits INTEGER DEFAULT 5,
        role TEXT DEFAULT 'user'
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        action TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )''')
    # جدول إعدادات المستخدم
    c.execute('''CREATE TABLE IF NOT EXISTS user_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT UNIQUE,
        theme TEXT DEFAULT 'dark',
        lang TEXT DEFAULT 'ar'
    )''')
    conn.commit()
    # إنشاء مستخدم أدمن جديد بكلمة مرور افتراضية
    password = generate_password_hash('admin1234')
    c.execute("INSERT INTO users (username, email, password_hash, credits, role) VALUES (?, ?, ?, ?, ?)",
              ('admin', 'hanova@gmail.com', password, 100, 'admin'))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


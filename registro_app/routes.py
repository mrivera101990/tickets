from flask import Blueprint, render_template, request, redirect, url_for
import sqlite3, qrcode, os
from datetime import datetime

registro_bp = Blueprint('registro', __name__,
                        template_folder='templates')

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'database', 'database.db')
QR_FOLDER = os.path.join(BASE_DIR, 'static', 'qr')
os.makedirs(QR_FOLDER, exist_ok=True)

@registro_bp.route('/')
def index():
    return render_template('registro.html')

@registro_bp.route('/registrar', methods=['POST'])
def registrar():
    datos = {
        'nombre': request.form['nombre'],
        'apellido_paterno': request.form['apellido_paterno'],
        'apellido_materno': request.form['apellido_materno'],
        'fecha_nacimiento': request.form['fecha_nacimiento'],
        'ci': request.form['ci'],
        'ciudad': request.form['ciudad'],
        'entrada': request.form['entrada']
    }

    qr_text = f"{datos['nombre']} {datos['apellido_paterno']} {datos['apellido_materno']} | CI: {datos['ci']} | Nac: {datos['fecha_nacimiento']} | Ciudad: {datos['ciudad']} | Entrada: {datos['entrada']}"
    qr_img = qrcode.make(qr_text)

    filename = f"{datos['ci']}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
    qr_path = os.path.join(QR_FOLDER, filename)
    qr_img.save(qr_path)

    ruta_relativa = f"static/qr/{filename}"

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO personas (nombre, apellido_paterno, apellido_materno, fecha_nacimiento, ci, ciudad, entrada, qr_path)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
              (datos['nombre'], datos['apellido_paterno'], datos['apellido_materno'],
               datos['fecha_nacimiento'], datos['ci'], datos['ciudad'], datos['entrada'], ruta_relativa))
    conn.commit()
    conn.close()

    return redirect(url_for('registro.resultado', qr_filename=filename))

@registro_bp.route('/resultado')
def resultado():
    qr_filename = request.args.get('qr_filename')
    qr_url = f"/static/qr/{qr_filename}"
    return render_template('resultado.html', qr_filename=qr_filename, qr_url=qr_url)
from flask import Blueprint, render_template, request, flash
from pyzbar.pyzbar import decode
from PIL import Image
import sqlite3
from datetime import datetime, timedelta
import os
import re
import locale

verificacion_bp = Blueprint('verificacion', __name__, url_prefix='/verificacion',
                            template_folder='templates',
                            static_folder='static')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, '..', 'database', 'database.db')
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
print("Usando base de datos en:", DB_PATH)
try:
    locale.setlocale(locale.LC_TIME, 'es_BO.UTF-8')
except:
    locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')

def limpiar_imagenes_antiguas():
    ahora = datetime.now()
    for archivo in os.listdir(UPLOAD_FOLDER):
        ruta = os.path.join(UPLOAD_FOLDER, archivo)
        if os.path.isfile(ruta):
            modificado = datetime.fromtimestamp(os.path.getmtime(ruta))
            if ahora - modificado > timedelta(minutes=10):
                os.remove(ruta)

def formatear_fecha(fecha_iso):
    dt = datetime.fromisoformat(fecha_iso)
    return dt.strftime('%A, %d de %B de %Y a las %H:%M')

@verificacion_bp.route('/', methods=['GET', 'POST'])
def verificar():
    usuario = None
    qr_leido = None
    verificado = False
    image_url = None
    fecha_ingreso = None

    if request.method == 'POST':
        limpiar_imagenes_antiguas()
        file = request.files.get('imagen')
        if file:
            try:
                image = Image.open(file.stream)
                decoded = decode(image)
                if decoded:
                    qr_leido = decoded[0].data.decode('utf-8').strip()
                    verificado = True

                    match = re.search(r'CI:\s*(\d+)', qr_leido)
                    if match:
                        ci = match.group(1)

                        conn = sqlite3.connect(DB_PATH)
                        conn.row_factory = sqlite3.Row
                        persona = conn.execute('SELECT * FROM personas WHERE ci = ?', (ci,)).fetchone()

                        if persona:
                            usuario = persona
                            hoy = datetime.now().date()
                            ingreso_existente = conn.execute('''
                                SELECT fecha_ingreso FROM ingreso
                                WHERE persona_id = ? AND DATE(fecha_ingreso) = ?
                            ''', (persona['id'], hoy.isoformat())).fetchone()

                            if ingreso_existente:
                                fecha_ingreso = formatear_fecha(ingreso_existente['fecha_ingreso'])
                                flash("⚠️ Esa entrada ya fue utilizada.", 'danger')
                            else:
                                fecha_raw = datetime.now().isoformat()
                                fecha_ingreso = formatear_fecha(fecha_raw)
                                conn.execute('INSERT INTO ingreso (persona_id, fecha_ingreso) VALUES (?, ?)',
                                             (persona['id'], fecha_raw))
                                conn.commit()
                                flash(f"✅ Ingreso registrado para {persona['nombre']} {persona['apellido_paterno']}", 'success')
                        else:
                            flash("Usuario no registrado", 'warning')
                        conn.close()
                    else:
                        flash("No se pudo extraer el CI del QR", 'danger')
                else:
                    flash("QR no válido o no detectado", 'danger')

                filename = f"qr_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
                image_path = os.path.join(UPLOAD_FOLDER, filename)
                image.convert("RGB").save(image_path, format="PNG")
                image_url = f"/verificacion/static/uploads/{filename}"
            except Exception as e:
                flash(f"Error procesando la imagen: {e}", 'danger')
        else:
            flash("No se ha subido ningún archivo", 'danger')

    return render_template('verificar.html', verificado=verificado, usuario=usuario,
                           qr_leido=qr_leido, image_url=image_url, fecha_ingreso=fecha_ingreso)
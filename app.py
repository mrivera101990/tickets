from flask import Flask, send_from_directory
from registro_app.routes import registro_bp
from verificacion_app.routes import verificacion_bp

app = Flask(__name__)
app.secret_key = 'clave_secreta'

# Registro de Blueprints
app.register_blueprint(registro_bp)
app.register_blueprint(verificacion_bp, url_prefix='/verificacion')

# Ruta personalizada para servir QR desde registro_app/static/qr
@app.route('/qr/<path:filename>')
def serve_qr(filename):
    return send_from_directory('registro_app/static/qr', filename)

if __name__ == '__main__':
    app.run(debug=True)
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const output = document.getElementById('output');
const context = canvas.getContext('2d');
let scanning = false; // Variable para controlar el estado del escaneo

// Esta función se llama desde el HTML con el botón "Activar cámara"
function activarCamara() {
    if (scanning) return; // Evita iniciar el escaneo varias veces
    scanning = true;
    document.getElementById('video').hidden = false;
    output.textContent = 'Cámara activada...';

    navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } })
        .then(stream => {
            video.srcObject = stream;
            video.setAttribute("playsinline", true);
            video.play();
            requestAnimationFrame(scanQR);
        })
        .catch(err => {
            console.error("Error al acceder a la cámara:", err);
            output.textContent = 'Error: Por favor, concede permisos para usar la cámara.';
            scanning = false;
        });
}

// Esta función se llama desde el HTML con el botón "Reiniciar"
function reiniciarEscaneo() {
    if (video.srcObject) {
        // Detiene todas las pistas (stream) de la cámara
        video.srcObject.getTracks().forEach(track => track.stop());
    }
    document.getElementById('video').hidden = true;
    output.textContent = "Esperando QR...";
    scanning = false;
}

// Lógica de escaneo en bucle
function scanQR() {
    if (!scanning) return; // Detiene el bucle si no estamos escaneando

    if (video.readyState === video.HAVE_ENOUGH_DATA) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        const imageData = context.getImageData(0, 0, canvas.width, canvas.height);
        const code = jsQR(imageData.data, canvas.width, canvas.height);

        if (code) {
            output.innerText = `QR detectado: ${code.data}`;
            sendQR(code.data);
            reiniciarEscaneo(); // Detiene el escaneo una vez que el QR es enviado
            return;
        }
    }
    requestAnimationFrame(scanQR);
}

// Nueva función para enviar los datos al servidor Flask
function sendQR(qrData) {
    fetch('/verificar', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json' // Indicamos que enviamos un JSON
        },
        body: JSON.stringify({ qr_data: qrData }) // Convertimos los datos a JSON
    })
    .then(response => response.json())
    .then(data => {
        // La respuesta del servidor
        output.textContent = data.message;
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert ${data.status}`;
        alertDiv.textContent = data.message;
        document.body.appendChild(alertDiv);
    })
    .catch(error => {
        console.error('Error al enviar los datos:', error);
        output.textContent = 'Error de conexión con el servidor.';
    });
}
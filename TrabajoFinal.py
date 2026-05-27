from flask import Flask
from flask_socketio import SocketIO, send

# Paso 1. Crear servidor
app = Flask(__name__)

# Paso 2. Activar socket
socket = SocketIO(app, cors_allowed_origins="*")

# Paso 3. Ruta principal
@app.route("/")
def inicio():
    return """
<!DOCTYPE html>
<html lang="es">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Secure Green Chat</title>

    <style>

        *{
            margin:0;
            padding:0;
            box-sizing:border-box;
        }

        body{
            min-height:100vh;
            display:flex;
            justify-content:center;
            align-items:center;
            padding:20px;
            font-family:'Segoe UI',sans-serif;
            background:linear-gradient(135deg,#021b0f,#043d24,#0b6b3a);
            color:white;
        }

        /* EFECTOS */

        body::before{
            content:"";
            position:fixed;
            width:450px;
            height:450px;
            background:rgba(0,255,120,.12);
            border-radius:50%;
            filter:blur(100px);
            top:-150px;
            left:-150px;
        }

        body::after{
            content:"";
            position:fixed;
            width:350px;
            height:350px;
            background:rgba(0,255,120,.10);
            border-radius:50%;
            filter:blur(90px);
            bottom:-120px;
            right:-120px;
        }

        /* CONTENEDOR */

        .container{
            position:relative;
            z-index:1;
            width:100%;
            max-width:520px;
            background:rgba(255,255,255,.06);
            backdrop-filter:blur(15px);
            border:1px solid rgba(0,255,120,.15);
            border-radius:24px;
            padding:28px;
            box-shadow:0 10px 35px rgba(0,0,0,.35);
        }

        /* TITULOS */

        h1{
            text-align:center;
            color:#00ff99;
            margin-bottom:20px;
            text-shadow:0 0 10px #00ff99;
        }

        .subtitle{
            text-align:center;
            color:#d9d9d9;
            font-size:14px;
            margin-bottom:25px;
        }

        /* INPUTS */

        input{
            width:100%;
            height:54px;
            border:none;
            outline:none;
            border-radius:14px;
            padding:0 16px;
            font-size:15px;
            color:white;
            background:rgba(255,255,255,.08);
            margin-bottom:15px;
        }

        input::placeholder{
            color:#cfcfcf;
        }

        input:focus{
            border:1px solid #00ff99;
            box-shadow:0 0 10px rgba(0,255,153,.4);
        }

        /* BOTONES */
        /* Ley de Fitts */

        button{
            width:100%;
            height:56px;
            border:none;
            border-radius:14px;
            background:linear-gradient(90deg,#00ff99,#00c46a);
            color:#021b0f;
            font-size:16px;
            font-weight:bold;
            cursor:pointer;
            transition:.3s;
        }

        button:hover{
            transform:translateY(-2px);
            box-shadow:0 0 15px rgba(0,255,153,.6);
        }

        /* CHAT */

        #chat{
            height:380px;
            overflow-y:auto;
            padding:15px;
            margin-bottom:15px;
            border-radius:16px;
            background:rgba(0,0,0,.25);
            border:1px solid rgba(0,255,120,.15);

            display:flex;
            flex-direction:column;
            gap:10px;
        }

        /* MENSAJES */

        .message{
            padding:12px 16px;
            border-radius:14px;
            background:rgba(0,255,120,.12);
            border:1px solid rgba(0,255,120,.15);
            max-width:85%;
            width:fit-content;
            word-wrap:break-word;
            animation:fade .3s ease;
        }

        /* MENSAJES SISTEMA */

        .system{
            align-self:center;
            background:rgba(0,255,120,.18);
            color:#00ff99;
            font-weight:bold;
        }

        /* MENSAJES USUARIO */

        .user{
            align-self:flex-end;
        }

        /* ZONA DE ENVIO */
        /* Ley de Proximidad */

        .chat-controls{
            display:flex;
            gap:10px;
        }

        .chat-controls input{
            flex:1;
            margin-bottom:0;
        }

        .chat-controls button{
            width:120px;
        }

        /* SCROLL */

        #chat::-webkit-scrollbar{
            width:6px;
        }

        #chat::-webkit-scrollbar-thumb{
            background:#00ff99;
            border-radius:10px;
        }

        /* ANIMACION */

        @keyframes fade{

            from{
                opacity:0;
                transform:translateY(10px);
            }

            to{
                opacity:1;
                transform:translateY(0);
            }

        }

        /* RESPONSIVE */

        @media(max-width:600px){

            .container{
                padding:20px;
                border-radius:18px;
            }

            #chat{
                height:300px;
            }

            .chat-controls{
                flex-direction:column;
            }

            .chat-controls button{
                width:100%;
            }

            h1{
                font-size:1.4rem;
            }

        }

    </style>
</head>

<body>

    <div class="container">

        <!-- LOGIN -->

        <div id="login-area">

            <h1>Chat de Bot 🤖</h1>

            <p class="subtitle">
                Ingrese su nombre para conectarse al chat
            </p>

            <input
                type="text"
                id="nombre"
                placeholder="Ingrese su nombre"
            >

            <button onclick="guardarNombre()">
                Conectar
            </button>

        </div>

        <!-- CHAT -->

        <div id="chat-area" style="display:none;">

            <h1>💬 Chat Global</h1>

            <div id="chat">

                <div class="message system">
                    Sistema conectado correctamente ✅
                </div>

            </div>

            <div class="chat-controls">

                <input
                    type="text"
                    id="mensaje"
                    placeholder="Escriba un mensaje..."
                >

                <button onclick="enviarMensaje()">
                    Enviar
                </button>

            </div>

        </div>

    </div>

    <!-- SOCKET.IO -->

    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.7.5/socket.io.min.js"></script>

    <script>

        var socket = io();

        var nombreUsuario = "";

        function guardarNombre(){

            var nombreInput =
                document.getElementById("nombre");

            if(nombreInput.value.trim() === ""){

                alert("Ingrese su nombre");
                return;
            }

            nombreUsuario = nombreInput.value;

            document.getElementById("login-area").style.display =
                "none";

            document.getElementById("chat-area").style.display =
                "block";

            agregarSistema(
                "🟢 " + nombreUsuario + " se conectó"
            );

        }

        function enviarMensaje(){

            var mensajeInput =
                document.getElementById("mensaje");

            if(mensajeInput.value.trim() === ""){
                return;
            }

            socket.send(
                nombreUsuario + ": " + mensajeInput.value
            );

            mensajeInput.value = "";
            mensajeInput.focus();

        }

        socket.on("message", function(mensaje){

            var chat =
                document.getElementById("chat");

            chat.innerHTML += `
                <div class="message">
                    ${mensaje}
                </div>
            `;

            chat.scrollTop =
                chat.scrollHeight;

        });

        function agregarSistema(texto){

            var chat =
                document.getElementById("chat");

            chat.innerHTML += `
                <div class="message system">
                    ${texto}
                </div>
            `;

            chat.scrollTop =
                chat.scrollHeight;

        }

        document
        .addEventListener("keypress", function(e){

            if(e.key === "Enter"){

                var area =
                    document.getElementById("chat-area");

                if(area.style.display !== "none"){
                    enviarMensaje();
                }

            }

        });

    </script>

</body>
</html>
"""

# RECIBIR MENSAJES
@socket.on("message")
def recibirMensaje(mensaje):

    print("Mensaje recibido:", mensaje)

    send(mensaje, broadcast=True)

# EJECUTAR SERVIDOR
if __name__ == "__main__":

    puerto = 5000

    socket.run(
        app,
        host="0.0.0.0",
        port=puerto,
        debug=True
    )
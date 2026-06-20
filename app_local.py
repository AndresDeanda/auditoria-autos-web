from flask import Flask, render_template, request, redirect, url_for
import requests

app = Flask(__name__)

BACKEND_URL = "http://10.251.232.92:5000"

@app.route("/")
def inicio():
    resumen = {
        "total": 0,
        "disponibles": 0,
        "rentados": 0,
        "mantenimiento": 0
    }

    backend_conectado = True

    try:
        respuesta = requests.get(
            f"{BACKEND_URL}/vehiculos",
            timeout=10
        )

        respuesta.raise_for_status()
        datos_vehiculos = respuesta.json()

        resumen["total"] = len(datos_vehiculos)

        for vehiculo in datos_vehiculos:
            estado = str(
                vehiculo.get("estado", "")
            ).lower()

            if estado == "disponible":
                resumen["disponibles"] += 1
            elif estado == "rentado":
                resumen["rentados"] += 1
            elif estado == "mantenimiento":
                resumen["mantenimiento"] += 1

    except (requests.RequestException, ValueError):
        backend_conectado = False

    return render_template(
        "index.html",
        resumen=resumen,
        backend_conectado=backend_conectado
    )

@app.route("/vehiculos")
def vehiculos():
    estado_seleccionado = request.args.get("estado", "").strip().lower()

    try:
        if estado_seleccionado:
            url_consulta = (
                f"{BACKEND_URL}/vehiculos/fragmento/"
                f"{estado_seleccionado}"
            )
        else:
            url_consulta = f"{BACKEND_URL}/vehiculos"

        respuesta = requests.get(
            url_consulta,
            timeout=10
        )

        respuesta.raise_for_status()
        datos_vehiculos = respuesta.json()

        return render_template(
            "vehiculos.html",
            vehiculos=datos_vehiculos,
            estado_seleccionado=estado_seleccionado
        )

    except requests.RequestException as error:
        return render_template(
            "vehiculos.html",
            vehiculos=[],
            estado_seleccionado=estado_seleccionado,
            error=f"No se pudo conectar con el backend: {error}"
        )

@app.route("/clientes/nuevo")
def nuevo_cliente():
    return render_template("nuevo_cliente.html")

@app.route("/clientes/guardar", methods=["POST"])
def guardar_cliente():
    datos_cliente = {
        "nombre": request.form["nombre"],
        "apellido": request.form["apellido"],
        "telefono": request.form["telefono"],
        "correo": request.form["correo"],
        "tipo_cliente": request.form["tipo_cliente"]
    }

    try:
        respuesta = requests.post(
            f"{BACKEND_URL}/cliente",
            json=datos_cliente,
            timeout=10
        )

        respuesta.raise_for_status()

        return redirect(
            url_for("inicio", cliente_guardado="1")
        )

    except requests.RequestException as error:
        return render_template(
            "nuevo_cliente.html",
            error=f"No se pudo registrar el cliente: {error}"
        )
    
@app.route("/rentas")
def rentas():
    tipo_seleccionado = request.args.get(
        "tipo",
        "normal"
    ).strip().lower()

    if tipo_seleccionado not in ["normal", "premium"]:
        tipo_seleccionado = "normal"

    try:
        respuesta = requests.get(
            f"{BACKEND_URL}/rentas/fragmento/{tipo_seleccionado}",
            timeout=10
        )

        respuesta.raise_for_status()
        datos_rentas = respuesta.json()

        return render_template(
            "rentas.html",
            rentas=datos_rentas,
            tipo_seleccionado=tipo_seleccionado
        )

    except requests.RequestException as error:
        return render_template(
            "rentas.html",
            rentas=[],
            tipo_seleccionado=tipo_seleccionado,
            error=f"No se pudo conectar con el backend: {error}"
        )
    
@app.route("/dashboard")
def dashboard():
    grafana_url = (
        "http://10.251.232.1:3000/d/ad27wq7/bdd-autos"
        "?orgId=1&from=now-6h&to=now&timezone=browser"
    )

    return render_template(
        "dashboard.html",
        grafana_url=grafana_url
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=True
    )




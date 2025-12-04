# -*- coding: ISO-8859-1 -*-

from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
import mimetypes
mimetypes.add_type('text/css', '.css')

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "clave-super-secreta-intecap"

# Configuración de la conexión a MySQL (WAMP)
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "intecap_prueba_db"
}

def get_db_connection():
    return mysql.connector.connect(**db_config)


#       RUTA INICIAL
@app.route("/")
def index():
    if "user_id" in session:
        rol = session.get("role", "").strip().lower()
        if rol == "administrador".lower():
            return redirect(url_for("usuarios"))
        else:
            return redirect(url_for("mantenimiento"))
    return redirect(url_for("login"))


#            LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario_o_email = request.form.get("usuario")
        password = request.form.get("password")

        if not usuario_o_email or not password:
            flash("Debe ingresar usuario/correo y contraseña.", "error")
            return render_template("login.html")

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
                SELECT  u.usuario_id,
                        u.usuario,
                        u.email,
                        u.password,
                        u.estado,
                        r.nombre AS rol
                FROM    usuarios u
                        INNER JOIN roles r 
                            ON u.rol_id = r.rol_id
                WHERE   (u.usuario = %s OR u.email = %s)
                AND     u.password = %s
                AND     u.estado = 1
                LIMIT 1;
                """

        cursor.execute(query, (usuario_o_email, usuario_o_email, password))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            # Guardamo en sesión
            session["user_id"] = user["usuario_id"]
            session["username"] = user["usuario"]
            session["role"] = user["rol"]

            rol = user["rol"].strip().lower()

            if rol == "administrador".lower():
                return redirect(url_for("usuarios"))
            else:
                return redirect(url_for("mantenimiento"))

        else:
            flash("Usuario/correo o contraseña incorrectos.", "error")

    return render_template("login.html")


#   LISTADO DE USUARIOS (ADMIN)
@app.route("/usuarios")
def usuarios():
    rol = session.get("role", "").strip().lower()
    if rol != "administrador".lower():
        flash("No tiene permiso para acceder.", "error")
        return redirect(url_for("mantenimiento"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
            SELECT  u.usuario_id, u.usuario, u.email, u.estado,
                    e.nombre, e.apellido, e.telefono,
                    r.nombre AS rol
            FROM    usuarios u
                    INNER JOIN empleados e 
                        ON u.empleado_id = e.empleado_id
                    INNER JOIN roles r 
                        ON u.rol_id = r.rol_id
            """

    cursor.execute(query)
    usuarios = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin_usuarios.html", usuarios=usuarios)


#  AGREGAR USUARIO (ADMIN)
@app.route("/usuarios/agregar", methods=["GET", "POST"])
def agregar_usuario():
    rol = session.get("role", "").strip().lower()
    if rol != "administrador".lower():
        return redirect(url_for("mantenimiento"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM roles")
    roles = cursor.fetchall()

    cursor.execute("SELECT * FROM puestos")
    puestos = cursor.fetchall()

    if request.method == "POST":
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        telefono = request.form["telefono"]
        email = request.form["email"]
        usuario = request.form["usuario"]
        password = request.form["password"]
        rol_id = request.form["rol_id"]
        puesto_id = request.form["puesto_id"]

        cursor.execute("""
                        INSERT INTO empleados (nombre, apellido, telefono, fecha_nacimiento, puesto_id)
                        VALUES (%s, %s, %s, '2000-01-01', %s)
                        """, (nombre, apellido, telefono, puesto_id))
        conn.commit()

        empleado_id = cursor.lastrowid

        cursor.execute("""
                        INSERT INTO usuarios (usuario, email, password, estado, rol_id, empleado_id)
                        VALUES (%s, %s, %s, 1, %s, %s)
                        """, (usuario, email, password, rol_id, empleado_id))
        conn.commit()

        return redirect(url_for("usuarios"))

    return render_template("agregar_usuario.html", roles=roles, puestos=puestos)


#  EDITAR USUARIO (ADMIN)
@app.route("/usuarios/editar/<int:usuario_id>", methods=["GET", "POST"])
def editar_usuario(usuario_id):
    rol = session.get("role", "").strip().lower()
    if rol != "administrador".lower():
        return redirect(url_for("mantenimiento"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM roles")
    roles = cursor.fetchall()

    cursor.execute("SELECT * FROM puestos")
    puestos = cursor.fetchall()

    query = """
            SELECT  u.*, e.nombre, e.apellido, e.telefono, e.puesto_id
            FROM    usuarios u
                    INNER JOIN empleados e 
                        ON u.empleado_id = e.empleado_id
            WHERE   usuario_id = %s
            """
    cursor.execute(query, (usuario_id,))
    u = cursor.fetchone()

    if request.method == "POST":
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        telefono = request.form["telefono"]
        email = request.form["email"]
        usuario = request.form["usuario"]
        rol_id = request.form["rol_id"]
        puesto_id = request.form["puesto_id"]

        cursor.execute("""
                        UPDATE  empleados
                        SET     nombre=%s, 
                                apellido=%s, 
                                telefono=%s, 
                                puesto_id=%s
                        WHERE   empleado_id=%s
                        """, (nombre, apellido, telefono, puesto_id, u["empleado_id"]))

        cursor.execute("""
                        UPDATE  usuarios
                        SET     usuario=%s, 
                                email=%s, 
                                rol_id=%s
                        WHERE   usuario_id=%s
                        """, (usuario, email, rol_id, usuario_id))

        conn.commit()
        return redirect(url_for("usuarios"))

    cursor.close()
    conn.close()

    return render_template("editar_usuario.html", u=u, roles=roles, puestos=puestos)


#  ELIMINAR USUARIO (ADMIN)
@app.route("/usuarios/eliminar/<int:usuario_id>", methods=["GET", "POST"])
def eliminar_usuario(usuario_id):
    rol = session.get("role", "").strip().lower()
    if rol != "administrador".lower():
        return redirect(url_for("mantenimiento"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
                    SELECT  u.*, e.nombre, e.apellido
                    FROM    usuarios u
                            INNER JOIN empleados e 
                                ON u.empleado_id = e.empleado_id
                    WHERE   usuario_id = %s
                    """, (usuario_id,))
    u = cursor.fetchone()

    if request.method == "POST":
        cursor.execute("DELETE FROM usuarios WHERE usuario_id=%s", (usuario_id,))
        cursor.execute("DELETE FROM empleados WHERE empleado_id=%s", (u["empleado_id"],))
        conn.commit()
        return redirect(url_for("usuarios"))

    return render_template("eliminar_usuario.html", u=u)


#   MÓDULO SOLO EMPLEADOS
@app.route("/mantenimiento")
def mantenimiento():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("mantenimiento.html")


#           LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)

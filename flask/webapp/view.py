from webapp import app
from flask import render_template, request, redirect, url_for, jsonify
import mysql.connector
import json

def obtener_conexion():
    return mysql.connector.connect(
        host='mysql', user='stock_user', password='stock_password', database='stocksync_db', charset='utf8mb4'
    )

def registrar_movimiento(cursor, producto_id, cantidad_cambio):
    if cantidad_cambio == 0: return
    tipo = "ENTRADA" if cantidad_cambio > 0 else "SALIDA"
    # Lógica de anomalía: Si sacan más de 20 de golpe, es inusual
    es_inusual = 1 if (tipo == "SALIDA" and abs(cantidad_cambio) > 20) else 0
    cursor.execute(
        "INSERT INTO historial_movimientos (producto_id, tipo_movimiento, cantidad, movimiento_inusual) VALUES (%s, %s, %s, %s)",
        (producto_id, tipo, abs(cantidad_cambio), es_inusual)
    )

@app.route('/')
def index():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, stock FROM productos")
    inventario = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('index.html', inventario=inventario)

@app.route('/agregar', methods=['POST'])
def agregar_producto():
    nombre, stock = request.form.get('nombre'), request.form.get('stock')
    if nombre and stock:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("INSERT INTO productos (nombre, stock) VALUES (%s, %s)", (nombre, int(stock)))
        producto_id = cursor.lastrowid
        registrar_movimiento(cursor, producto_id, int(stock))
        conexion.commit()
        cursor.close()
        conexion.close()
    return redirect(url_for('index'))

@app.route('/actualizar/<int:id_producto>', methods=['POST'])
def actualizar_stock(id_producto):
    nuevo_stock = int(request.form.get('nuevo_stock'))
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    
    # Obtener stock actual para saber la diferencia
    cursor.execute("SELECT stock FROM productos WHERE id = %s", (id_producto,))
    producto = cursor.fetchone()
    
    if producto:
        diferencia = nuevo_stock - producto['stock']
        cursor.execute("UPDATE productos SET stock = %s WHERE id = %s", (nuevo_stock, id_producto))
        registrar_movimiento(cursor, id_producto, diferencia)
        conexion.commit()
        
    cursor.close()
    conexion.close()
    return redirect(url_for('index'))

@app.route('/buscar', methods=['GET'])
def buscar():
    query = request.args.get('q', '')
    resultados = None
    if query:
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos WHERE nombre LIKE %s", (f"%{query}%",))
        resultados = cursor.fetchall()
        cursor.close()
        conexion.close()
    return render_template('buscar.html', resultados=resultados, query=query)

@app.route('/carga-masiva', methods=['GET', 'POST'])
def carga_masiva():
    if request.method == 'POST':
        archivo = request.files.get('archivo')
        if archivo and archivo.filename.endswith('.json'):
            datos = json.load(archivo)
            conexion = obtener_conexion()
            cursor = conexion.cursor()
            for item in datos:
                cursor.execute("INSERT INTO productos (nombre, stock) VALUES (%s, %s)", (item['nombre'], item['stock']))
                producto_id = cursor.lastrowid
                registrar_movimiento(cursor, producto_id, item['stock'])
            conexion.commit()
            cursor.close()
            conexion.close()
            return redirect(url_for('index'))
    return render_template('carga_masiva.html')

@app.route('/auditoria', methods=['GET'])
def auditoria():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM historial_movimientos ORDER BY fecha DESC")
    movimientos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template('auditoria.html', movimientos=movimientos)

@app.route('/api/productos', methods=['GET'])
def api_listar_productos():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, stock FROM productos")
    productos = cursor.fetchall()
    cursor.close()
    conexion.close()

    return jsonify(productos)


@app.route('/api/productos', methods=['POST'])
def api_agregar_producto():
    datos = request.get_json()

    if not datos or 'nombre' not in datos or 'stock' not in datos:
        return jsonify({
            "error": "Se requiere nombre y stock"
        }), 400

    nombre = datos['nombre']
    stock = int(datos['stock'])

    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO productos (nombre, stock) VALUES (%s, %s)",
        (nombre, stock)
    )

    producto_id = cursor.lastrowid
    registrar_movimiento(cursor, producto_id, stock)

    conexion.commit()
    cursor.close()
    conexion.close()

    return jsonify({
        "mensaje": "Producto agregado correctamente",
        "id": producto_id,
        "nombre": nombre,
        "stock": stock
    }), 201


@app.route('/api/productos/<int:id_producto>', methods=['GET'])
def api_obtener_producto(id_producto):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, nombre, stock FROM productos WHERE id = %s",
        (id_producto,)
    )
    producto = cursor.fetchone()
    cursor.close()
    conexion.close()

    if not producto:
        return jsonify({
            "error": "Producto no encontrado"
        }), 404

    return jsonify(producto)


@app.route('/api/productos/<int:id_producto>/stock', methods=['GET'])
def api_consultar_stock(id_producto):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, nombre, stock FROM productos WHERE id = %s",
        (id_producto,)
    )
    producto = cursor.fetchone()
    cursor.close()
    conexion.close()

    if not producto:
        return jsonify({
            "error": "Producto no encontrado"
        }), 404

    return jsonify({
        "id": producto["id"],
        "nombre": producto["nombre"],
        "stock": producto["stock"]
    })


@app.route('/api/productos/<int:id_producto>/stock', methods=['PUT'])
def api_actualizar_stock(id_producto):
    datos = request.get_json()

    if not datos or 'nuevo_stock' not in datos:
        return jsonify({
            "error": "Se requiere el campo nuevo_stock"
        }), 400

    nuevo_stock = int(datos['nuevo_stock'])

    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    cursor.execute(
        "SELECT stock FROM productos WHERE id = %s",
        (id_producto,)
    )
    producto = cursor.fetchone()

    if not producto:
        cursor.close()
        conexion.close()
        return jsonify({
            "error": "Producto no encontrado"
        }), 404

    diferencia = nuevo_stock - producto['stock']

    cursor.execute(
        "UPDATE productos SET stock = %s WHERE id = %s",
        (nuevo_stock, id_producto)
    )

    registrar_movimiento(cursor, id_producto, diferencia)

    conexion.commit()
    cursor.close()
    conexion.close()

    return jsonify({
        "mensaje": "Stock actualizado correctamente",
        "producto_id": id_producto,
        "nuevo_stock": nuevo_stock,
        "diferencia": diferencia
    })


@app.route('/api/movimientos', methods=['GET'])
def api_listar_movimientos():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT id, producto_id, tipo_movimiento, cantidad, fecha, movimiento_inusual
        FROM historial_movimientos
        ORDER BY fecha DESC
        """
    )
    movimientos = cursor.fetchall()
    cursor.close()
    conexion.close()

    return jsonify(movimientos)
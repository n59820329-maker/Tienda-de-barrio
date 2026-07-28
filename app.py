from itertools import product
from datetime import datetime
from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = '123456789'

def get_db_connection():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='tienda'
    )
    return conn

@app.route('/')
def home():
    return render_template('login.html')


@app.route('/registro')
def registro():
    return render_template('registro.html')

@app.route('/login', methods=['POST'])
def login():
    correo = request.form['correo']
    password = request.form['password']
    rol = request.form['rol']
    if rol == 'admin':
        
        if correo == 'neison@gmail.com' and password == '3127349142':
            return redirect('/admin')
        
        else:
            return "Credenciales de administrador incorrectas"
        
    elif rol == 'usuario':
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE correo=%s AND password=%s AND rol=%s", (correo, password, rol))
        
        user = cursor.fetchone()
        conn.close()
        if user:
            
            session['idUser'] = user[0] 
            return  redirect('/catalogo')
        else:
            return "Credenciales de usuario incorrectas"
            
@app.route('/catalogo')
def catalogo():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    user= session.get('idUser')
    conn.close()
    return render_template(
        'catalogo.html',
        productos=productos,
        user=user
    )  

@app.route('/admin')
def admin():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    cursor.execute("SELECT * FROM carrito")
    carrito = cursor.fetchall()
    cursor.execute("SELECT * FROM compras ORDER BY fecha DESC")
    compras = cursor.fetchall()
    conn.close()
    return render_template(
        'admin.html',
        users=users,
        productos=productos,
        carrito=carrito,
        compras=compras
    )   

@app.route('/addproductos')
def vistaAddProducto():
    return render_template('addproductos.html')

@app.route('/addproductos', methods=['POST'])
def addProducto():

    nombre = request.form['nombre']
    precio = request.form['precio']
    imagen = request.form['imagen']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO productos(nombre, precio, imagen) VALUES(%s, %s, %s)",
        (nombre, precio, imagen)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/admin')


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos(
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL,
            precio INT NOT NULL,
            imagen VARCHAR(255) NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/agregaralcarrito', methods=['POST'])
def agregaralcarrito():
    idUser = request.form['idUser']
    idProducto = request.form['idProducto']
    cantidad = request.form['cantidad']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO carrito(idUser, idProducto, cantidad) VALUES(%s, %s, %s)",
        (idUser, idProducto, cantidad)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/catalogo')

@app.route('/carrito')
def carrito():
    idUser = session.get('idUser')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT carrito.idCarrito,
               productos.nombre,
               productos.precio,
               productos.imagen,
               carrito.cantidad
        FROM carrito
        INNER JOIN productos
        ON carrito.idProducto = productos.id
        WHERE carrito.idUser = %s
    """, (idUser,))

    carrito = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('carrito.html', carrito=carrito)


def init_db():
    conn=get_db_connection()
    cursor=conn.cursor()
    cursor.execute(''' CREATE TABLE IF NOT EXISTS users(
        idUser INT PRIMARY KEY,
        nombre VARCHAR(30) NOT NULL,
        correo VARCHAR(30) NOT NULL,
        password VARCHAR(100) NOT NULL,
        rol varchar(30) NOT NULL
        )
        ''')
    conn.commit()
    conn.close()
init_db()

def init_db():
    conn=get_db_connection()
    cursor=conn.cursor()
    cursor.execute(''' CREATE TABLE IF NOT EXISTS carrito(
        idCarrito INT AUTO_INCREMENT PRIMARY KEY,
        idUser INT NOT NULL,
        idProducto INT NOT NULL,
        cantidad INT NOT NULL,
        FOREIGN KEY (idUser) REFERENCES users(idUser),
        FOREIGN KEY (idProducto) REFERENCES productos(id)
        )
        ''')
    conn.commit()
    conn.close()
init_db()

def init_db():
    conn=get_db_connection()
    cursor=conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS compras(
            idCompra INT AUTO_INCREMENT PRIMARY KEY,
            idUser INT NOT NULL,
            nombre_usuario VARCHAR(30) NOT NULL,
            idProducto INT NOT NULL,
            nombre_producto VARCHAR(100) NOT NULL,
            precio INT NOT NULL,
            cantidad INT NOT NULL,
            fecha DATETIME NOT NULL
        )
    ''')
    
    conn.commit()
    conn.close()
init_db()
 



@app.route('/finalizar', methods=['POST'])
def finalizar():
    idUser = session.get('idUser')
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT nombre FROM users WHERE idUser=%s",(idUser,))
    usuario = cursor.fetchone()
    nombre_usuario = usuario[0]
    cursor.execute("""
        SELECT carrito.idCarrito,
               productos.id,
               productos.nombre,
               productos.precio,
               carrito.cantidad
        FROM carrito
        INNER JOIN productos
        ON carrito.idProducto = productos.id
        WHERE carrito.idUser = %s""", (idUser,))
    items = cursor.fetchall()
    fecha = datetime.now()
    compras_guardadas = []
    for item in items:
        idProducto      = item[1]
        nombre_producto = item[2]
        precio          = item[3]
        cantidad        = item[4]
        subtotal = precio * cantidad
        cursor.execute("""INSERT INTO compras(idUser, nombre_usuario, idProducto, nombre_producto, precio, cantidad, fecha)VALUES(%s, %s, %s, %s, %s, %s, %s)""", (idUser, nombre_usuario, idProducto,nombre_producto, precio, cantidad, fecha))

        compras_guardadas.append({
            'nombre_producto': nombre_producto,
            'precio': precio,
            'cantidad': cantidad,
            'subtotal': subtotal
        })

    cursor.execute(
        "DELETE FROM carrito WHERE idUser=%s",(idUser,))
    conn.commit()
    cursor.close()
    conn.close()
    total = sum(
        c['subtotal']
        for c in compras_guardadas
    )
    return render_template('factura.html',
        nombre_usuario=nombre_usuario,
        compras=compras_guardadas,
        total=total,
        fecha=fecha.strftime('%d/%m/%Y %H:%M')
    )
 

 


@app.route('/add', methods=['POST'])
def add_user():
    idUser = request.form['idUser']
    nombre = request.form['nombre']
    correo = request.form['correo']
    password = request.form['password']
    rol = 'usuario'
    conn=get_db_connection()
    cursor=conn.cursor()
    cursor.execute("INSERT INTO users (idUser ,nombre, correo, password, rol) VALUES (%s, %s, %s, %s, %s)", (idUser, nombre, correo, password, rol))
    
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit_user(id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        cursor.execute("UPDATE users SET nombre=%s, correo=%s WHERE idUser=%s", (nombre, correo, id))
        conn.commit()
        conn.close()
        return redirect('/admin')
    else:
        cursor.execute("SELECT * FROM users WHERE idUser=%s", (id,))
        user = cursor.fetchone()
        conn.close()
        return render_template('edit.html', user=user)
    
    
@app.route('/editproductos/<int:id>', methods=['GET', 'POST'])
def editproductos(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        nombre = request.form['nombre']
        precio = request.form['precio']
        imagen = request.form['imagen']
        cursor.execute(
            "UPDATE productos SET nombre=%s, precio=%s, imagen=%s WHERE id=%s",
            (nombre, precio, imagen, id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return redirect('/admin')
    else:
        cursor.execute(
            "SELECT * FROM productos WHERE id=%s",
            (id,)
        )
        producto = cursor.fetchone()
        cursor.close()
        conn.close()
        return render_template( 'editproductos.html', producto=producto )
        
    

@app.route('/delete/<int:id>', methods=['GET'])
def delete_user(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE idUser=%s", (id,))
    conn.commit()
    conn.close()
    return redirect('/admin')

@app.route('/deleteproductos/<int:id>', methods=['GET'])
def deleteproductos(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM carrito WHERE idProducto=%s",
        (id,)
    )
    cursor.execute(
        "DELETE FROM productos WHERE id=%s",
        (id,)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return redirect('/admin')

@app.route('/deletecarrito/<int:id>', methods=['GET'])
def deletecarrito(id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM carrito WHERE idCarrito=%s", (id,))
    conn.commit()
    conn.close()
    return redirect('/admin')


if __name__ == '__main__':
    app.run(debug=True)

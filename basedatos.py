import sqlite3
import bcrypt

# Función para crear las tablas si no existen
def crear_tablas(db_name='facturacion.db'):
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()

        # Crear la tabla Clientes
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Clientes (
            id_cliente_Brit INTEGER PRIMARY KEY AUTOINCREMENT,
            CI_Brit VARCHAR(20) NOT NULL UNIQUE,
            cliente_Brit VARCHAR(255) NOT NULL,
            direccion_Brit VARCHAR(255),
            telefono_Brit VARCHAR(10),
            email_Brit VARCHAR(255)
        )
        ''')

        # Crear la tabla Productos
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Productos (
            id_producto_Brit INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_Brit VARCHAR(255) NOT NULL,
            descripcion_Brit TEXT,
            precio_unitario_Brit DECIMAL(10,2) NOT NULL,
            stock_Brit INT NOT NULL
        )
        ''')

        # Crear la tabla Facturas
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Facturas (
            id_factura_Brit INTEGER PRIMARY KEY AUTOINCREMENT,
            id_cliente_Brit INTEGER NOT NULL,
            fecha_emision_Brit DATE NOT NULL,
            subtotal_Brit DECIMAL(10,2) NOT NULL,
            impuesto_Brit DECIMAL(10,2) NOT NULL,
            total_Brit DECIMAL(10,2) NOT NULL,
            forma_pago_Brit VARCHAR(255),
            FOREIGN KEY (id_cliente_Brit) REFERENCES Clientes(id_cliente_Brit)
        )
        ''')

        # Crear la tabla DetallesFactura
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS DetallesFactura (
            id_detalle_Brit INTEGER PRIMARY KEY AUTOINCREMENT,
            id_factura_Brit INTEGER NOT NULL,
            id_producto_Brit INTEGER NOT NULL,
            cantidad_Brit INT NOT NULL,
            precio_unitario_Brit DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (id_factura_Brit) REFERENCES Facturas(id_factura_Brit),
            FOREIGN KEY (id_producto_Brit) REFERENCES Productos(id_producto_Brit)
        )
        ''')

        # Crear la tabla Pagos
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Pagos (
            id_pago_Brit INTEGER PRIMARY KEY AUTOINCREMENT,
            id_factura_Brit INTEGER NOT NULL,
            fecha_pago_Brit DATE NOT NULL,
            monto_Brit DECIMAL(10,2) NOT NULL,
            forma_pago_Brit VARCHAR(255) NOT NULL,
            FOREIGN KEY (id_factura_Brit) REFERENCES Facturas(id_factura_Brit)
        )
        ''')

        # Crear la tabla Usuarios con contraseña hasheada
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Usuarios (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_usuario VARCHAR(50) NOT NULL UNIQUE,
            contrasena_hash BLOB NOT NULL, -- Almacenamos el hash como BLOB
            rol VARCHAR(10) NOT NULL DEFAULT 'usuario' CHECK(rol IN ('admin', 'usuario')),
            email VARCHAR(100) UNIQUE
        )
        ''')

        conn.commit()
        print("✅ Tablas creadas/verificadas correctamente.")  # DEPURACIÓN

    except sqlite3.Error as e:
        print(f"❌ Error al crear tablas: {e}")

    finally:
        if conn:
            conn.close()

# Función para ejecutar una consulta (con impresión para depuración)
def ejecutar_consulta(query, parametros=()):
    conn = None
    cursor = None
    try:
        print("🟡 Ejecutando consulta:")
        print("  → SQL:", query)
        print("  → Parámetros:", parametros)

        conn = sqlite3.connect('facturacion.db')
        cursor = conn.cursor()

        cursor.execute(query, parametros)

        if query.strip().upper().startswith(('INSERT', 'UPDATE', 'DELETE')):
            conn.commit()
            print("  → Consulta de modificación ejecutada correctamente.")
            return True

        if query.strip().upper().startswith('SELECT'):
            resultados = cursor.fetchall()
            print("  → Resultados:", resultados)
            return resultados

        return True

    except sqlite3.IntegrityError as e:
        print(f"❌ Error de integridad: {e}")
        raise

    except sqlite3.Error as e:
        print(f"❌ Error general de base de datos: {e}")
        raise

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Función para hashear la contraseña
def hashear_contrasena(contrasena):
    # Generar una sal (salt) aleatoria
    salt = bcrypt.gensalt()
    # Hashear la contraseña utilizando la sal
    hashed_password = bcrypt.hashpw(contrasena.encode('utf-8'), salt)
    return hashed_password

# Función para verificar la contraseña hasheada
def verificar_contrasena(contrasena, hash_almacenado):
    return bcrypt.checkpw(contrasena.encode('utf-8'), hash_almacenado)

# Código para probar la base y los usuarios con contraseñas hasheadas
if __name__ == '__main__':
    crear_tablas()

    # Insertar usuario administrador 
    admin_contrasena = 'admin123'
    admin_hash = hashear_contrasena(admin_contrasena)
    try:
        ejecutar_consulta(
            "INSERT INTO Usuarios (nombre_usuario, contrasena_hash, rol, email) VALUES (?, ?, ?, ?)",
            ('admin', admin_hash, 'admin', 'admin@example.com')
        )
        print("✅ Usuario administrador insertado (con contraseña hasheada).")
    except sqlite3.IntegrityError:
        print("ℹ️ El usuario administrador ya existe.")
    except Exception as e:
        print(f"❌ Error al insertar usuario administrador: {e}")

    # Insertar usuario cajero
    cajero_contrasena = 'cajero456'
    cajero_hash = hashear_contrasena(cajero_contrasena)
    try:
        ejecutar_consulta(
            "INSERT INTO Usuarios (nombre_usuario, contrasena_hash, rol, email) VALUES (?, ?, ?, ?)",
            ('cajero1', cajero_hash, 'usuario', 'cajero1@example.com')
        )
        print("✅ Usuario cajero insertado (con contraseña hasheada).")
    except sqlite3.IntegrityError:
        print("ℹ️ El usuario cajero ya existe.")
    except Exception as e:
        print(f"❌ Error al insertar usuario cajero: {e}")

    # Ejemplo de verificación de contraseña (esto iría en tu lógica de login)
    print("\n🔑 Verificando contraseñas:")
    usuario_a_verificar = 'admin'
    contrasena_ingresada_admin = 'admin123'
    usuario_data = ejecutar_consulta("SELECT contrasena_hash FROM Usuarios WHERE nombre_usuario = ?", (usuario_a_verificar,))
    if usuario_data:
        hash_almacenado = usuario_data[0][0]
        if verificar_contrasena(contrasena_ingresada_admin, hash_almacenado):
            print(f"✅ Contraseña correcta para {usuario_a_verificar}.")
        else:
            print(f"❌ Contraseña incorrecta para {usuario_a_verificar}.")
    else:
        print(f"⚠️ Usuario {usuario_a_verificar} no encontrado.")

    usuario_a_verificar = 'cajero1'
    contrasena_ingresada_cajero = 'cajero123' # Intencionalmente incorrecta
    usuario_data = ejecutar_consulta("SELECT contrasena_hash FROM Usuarios WHERE nombre_usuario = ?", (usuario_a_verificar,))
    if usuario_data:
        hash_almacenado = usuario_data[0][0]
        if verificar_contrasena(contrasena_ingresada_cajero, hash_almacenado):
            print(f"✅ Contraseña correcta para {usuario_a_verificar}.")
        else:
            print(f"❌ Contraseña incorrecta para {usuario_a_verificar}.")
    else:
        print(f"⚠️ Usuario {usuario_a_verificar} no encontrado.")
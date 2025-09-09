import sqlite3
import wx
import datetime
from basedatos import ejecutar_consulta
from gestion_pagos import GestionPagos
from reportlab.lib.pagesizes import letter, A6  # Añadimos A6
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch, mm  # Añadimos mm
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate  # Importe cambiado
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics  # Añadimos pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont  # Añadimos TTFont
from reportlab.lib.enums import TA_RIGHT, TA_CENTER  # Añadí opciones de alineación
from reportlab.pdfbase.pdfmetrics import stringWidth

class Facturacion(wx.Panel):
    def __init__(self, parent, usuario_rol):
        wx.Panel.__init__(self, parent)
        self.usuario_rol = usuario_rol
        self.id_factura_actual_Brit = None  # Almacenar el ID de la factura actual
        self.InitUI()

    def InitUI(self):
        # Interfaz de Facturación
        self.SetBackgroundColour('#b8bc94')
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Título e imagen
        titulo_sizer = wx.BoxSizer(wx.HORIZONTAL)  # Sizer horizontal para el título y la imagen

        titulo = wx.StaticText(self, label="Facturación")
        titulo.SetFont(wx.Font(18, wx.SWISS, wx.NORMAL, wx.BOLD))
        titulo_sizer.Add(titulo, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)

        main_sizer.Add(titulo_sizer, 0, wx.ALL | wx.CENTER, 10)  # Agregar el sizer del título al sizer principal

        # Panel para la información del cliente y producto
        panel_cliente_producto = wx.Panel(self)
        panel_cliente_producto.SetBackgroundColour('#b8bc94')
        sizer_cliente_producto = wx.GridBagSizer(5, 5)

        # Fila 0
        sizer_cliente_producto.Add(wx.StaticText(panel_cliente_producto, label="Buscar Cliente:"), pos=(0, 0), flag=wx.ALIGN_CENTER_VERTICAL)
        self.buscar_cliente_ctrl_Brit = wx.SearchCtrl(panel_cliente_producto, style=wx.TE_PROCESS_ENTER)
        sizer_cliente_producto.Add(self.buscar_cliente_ctrl_Brit, pos=(0, 1), span=(1, 3), flag=wx.EXPAND)

        sizer_cliente_producto.Add(wx.StaticText(panel_cliente_producto, label="Buscar Producto:"), pos=(0, 4), flag=wx.ALIGN_CENTER_VERTICAL)
        self.buscar_producto_ctrl_Brit = wx.SearchCtrl(panel_cliente_producto, style=wx.TE_PROCESS_ENTER)
        sizer_cliente_producto.Add(self.buscar_producto_ctrl_Brit, pos=(0, 5), span=(1, 3), flag=wx.EXPAND)

        sizer_cliente_producto.Add(wx.StaticText(panel_cliente_producto, label="Cantidad:"), pos=(0, 8), flag=wx.ALIGN_CENTER_VERTICAL)
        self.cantidad_ctrl_Brit = wx.SpinCtrl(panel_cliente_producto, value="1", min=1, max=100)
        sizer_cliente_producto.Add(self.cantidad_ctrl_Brit, pos=(0, 9))

        # Fila 1
        self.lista_clientes_Brit = wx.ListBox(panel_cliente_producto)
        sizer_cliente_producto.Add(self.lista_clientes_Brit, pos=(1, 0), span=(1, 4), flag=wx.EXPAND)

        self.lista_productos_Brit = wx.ListBox(panel_cliente_producto)
        sizer_cliente_producto.Add(self.lista_productos_Brit, pos=(1, 4), span=(1, 4), flag=wx.EXPAND)

        # Fila 2
        agregar_producto_btn_Brit = wx.Button(panel_cliente_producto, label="Agregar")
        agregar_producto_btn_Brit.Bind(wx.EVT_BUTTON, self.agregar_producto)
        sizer_cliente_producto.Add(agregar_producto_btn_Brit, pos=(2, 8), flag=wx.EXPAND)

        # ----> Botón Eliminar <----
        eliminar_producto_btn_Brit = wx.Button(panel_cliente_producto, label="Eliminar")
        eliminar_producto_btn_Brit.Bind(wx.EVT_BUTTON, self.eliminar_producto)
        sizer_cliente_producto.Add(eliminar_producto_btn_Brit, pos=(2, 9), flag=wx.EXPAND)
        # ----> Fin Botón Eliminar <----

        panel_cliente_producto.SetSizerAndFit(sizer_cliente_producto)
        main_sizer.Add(panel_cliente_producto, 0, wx.ALL | wx.EXPAND, 10)

        # Lista de productos
        self.lista_productos_factura_Brit = wx.ListCtrl(self, style=wx.LC_REPORT)
        self.lista_productos_factura_Brit.InsertColumn(0, 'ID_Brit', width=100)
        self.lista_productos_factura_Brit.InsertColumn(1, 'Descripción_Brit', width=250)
        self.lista_productos_factura_Brit.InsertColumn(2, 'Precio Unitario_Brit', width=150)
        self.lista_productos_factura_Brit.InsertColumn(3, 'Cantidad_Brit', width=150)
        self.lista_productos_factura_Brit.InsertColumn(4, 'Total_Brit', width=105)
        main_sizer.Add(self.lista_productos_factura_Brit, 1, wx.ALL | wx.EXPAND, 10)

        # Sección Total y Botones
        total_sizer = wx.BoxSizer(wx.HORIZONTAL)
        total_sizer.Add((10, 0), 0, wx.EXPAND)  # Espaciador de 10 píxeles de ancho
        total_sizer.Add(wx.StaticText(self, label="Total:"), 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        self.total_txt_Brit = wx.StaticText(self, label="0.00")
        total_sizer.Add(self.total_txt_Brit, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        main_sizer.Add(total_sizer, 0, wx.ALL | wx.ALIGN_CENTER_HORIZONTAL, 10)

        # Opciones de forma de pago
        self.forma_pago_Brit = wx.RadioBox(self, label="Forma de Pago", choices=["Efectivo", "Tarjeta"], majorDimension=1, style=wx.RA_SPECIFY_ROWS)
        main_sizer.Add(self.forma_pago_Brit, 0, wx.ALL | wx.ALIGN_CENTER, 10)

        # Botones de acción
        action_sizer = wx.BoxSizer(wx.HORIZONTAL)
        generar_factura_btn_Brit = wx.Button(self, label="Generar Factura")
        generar_factura_btn_Brit.Bind(wx.EVT_BUTTON, self.generar_factura)
        action_sizer.Add(generar_factura_btn_Brit, 0, wx.ALL, 5)

    

        main_sizer.Add(action_sizer, 0, wx.ALL | wx.ALIGN_CENTER, 10)

        self.SetSizerAndFit(main_sizer)

        # Crear una instancia de GestionPagos y añadirla al panel principal
        self.gestion_pagos_Brit = GestionPagos(self, self.usuario_rol)
        self.gestion_pagos_Brit.Hide()

        # Bind events
        self.buscar_cliente_ctrl_Brit.Bind(wx.EVT_TEXT, self.buscar_cliente)
        self.lista_clientes_Brit.Bind(wx.EVT_LISTBOX, self.seleccionar_cliente)
        self.buscar_producto_ctrl_Brit.Bind(wx.EVT_TEXT, self.buscar_producto)
        self.lista_productos_Brit.Bind(wx.EVT_LISTBOX, self.seleccionar_producto)


    def buscar_cliente(self, event):
        texto_busqueda_Brit = self.buscar_cliente_ctrl_Brit.GetValue()
        query_Brit = f"SELECT id_cliente_Brit, CI_Brit, cliente_Brit FROM Clientes WHERE CI_Brit LIKE '%{texto_busqueda_Brit}%' OR cliente_Brit LIKE '%{texto_busqueda_Brit}%'"
        resultados_Brit = ejecutar_consulta(query_Brit)
        self.lista_clientes_Brit.Clear()
        if resultados_Brit:
            for resultado_Brit in resultados_Brit:
                self.lista_clientes_Brit.Append(f"{resultado_Brit[0]} - {resultado_Brit[1]} - {resultado_Brit[2]}")
        else:
            self.lista_clientes_Brit.Append("")

    def seleccionar_cliente(self, event):
        seleccion_Brit = self.lista_clientes_Brit.GetStringSelection()
        self.cliente_txt_Brit = seleccion_Brit

    def buscar_producto(self, event):
        texto_busqueda_Brit = self.buscar_producto_ctrl_Brit.GetValue()
        query_Brit = f"SELECT id_producto_Brit, nombre_Brit, stock_Brit, precio_unitario_Brit FROM Productos WHERE nombre_Brit LIKE '%{texto_busqueda_Brit}%' OR CAST(id_producto_Brit AS TEXT) LIKE '%{texto_busqueda_Brit}%'"
        resultados_Brit = ejecutar_consulta(query_Brit)
        self.lista_productos_Brit.Clear()
        if resultados_Brit:
            for resultado_Brit in resultados_Brit:
                self.lista_productos_Brit.Append(f"{resultado_Brit[0]} - {resultado_Brit[1]} - Stock: {resultado_Brit[2]} - Precio: {resultado_Brit[3]}")
        else:
            self.lista_productos_Brit.Append("")

    def seleccionar_producto(self, event):
        seleccion_Brit = self.lista_productos_Brit.GetStringSelection()
        self.producto_txt_Brit = seleccion_Brit

    def agregar_producto(self, event):
        try:
            id_producto_Brit, nombre_Brit, stock_Brit, precio_unitario_Brit = self.producto_txt_Brit.split(" - ")[0], self.producto_txt_Brit.split(" - ")[1], self.producto_txt_Brit.split(" - ")[2].split(": ")[1], self.producto_txt_Brit.split(" - ")[3].split(": ")[1]
            id_producto_Brit = int(id_producto_Brit)
            precio_unitario_Brit = float(precio_unitario_Brit)
        except ValueError:
            wx.MessageBox("Seleccione un producto válido.", "Error", wx.ICON_ERROR)
            return

        cantidad_Brit = self.cantidad_ctrl_Brit.GetValue()

        # Verificar el stock disponible
        stock_disponible_Brit = int(stock_Brit)

        # ----> Control del stock <----
        cantidad_en_factura = 0
        for i in range(self.lista_productos_factura_Brit.GetItemCount()):
            if int(self.lista_productos_factura_Brit.GetItem(i, 0).GetText()) == id_producto_Brit:
                cantidad_en_factura += int(self.lista_productos_factura_Brit.GetItem(i, 3).GetText())

        if cantidad_Brit + cantidad_en_factura > stock_disponible_Brit:
            wx.MessageBox(f"No hay suficiente stock para el producto {nombre_Brit}. Stock disponible: {stock_disponible_Brit}, ya agregado: {cantidad_en_factura}", "Error", wx.ICON_ERROR)
            return
        # ----> Fin control del stock <----

        # Calcular total con IVA (asumiendo un IVA del 10%)
        total_con_iva_Brit = precio_unitario_Brit * cantidad_Brit * 1.1  # Aquí se agrega el IVA del 10%
        indice_Brit = self.lista_productos_factura_Brit.GetItemCount()
        self.lista_productos_factura_Brit.InsertItem(indice_Brit, str(id_producto_Brit))
        self.lista_productos_factura_Brit.SetItem(indice_Brit, 1, nombre_Brit)
        
        # Formatear el precio unitario y el total con puntos y símbolo de guaraníes
        precio_unitario_formateado = "₲ {:,.0f}".format(precio_unitario_Brit).replace(",", ".")
        total_con_iva_formateado = "₲ {:,.0f}".format(total_con_iva_Brit).replace(",", ".")
        
        self.lista_productos_factura_Brit.SetItem(indice_Brit, 2, precio_unitario_formateado)
        self.lista_productos_factura_Brit.SetItem(indice_Brit, 3, str(cantidad_Brit))
        self.lista_productos_factura_Brit.SetItem(indice_Brit, 4, total_con_iva_formateado)

        # Actualizar el total de la factura
        self.actualizar_total()

    def eliminar_producto(self, event):
        """Elimina el producto seleccionado de la lista de productos de la factura."""
        indice_seleccionado_Brit = self.lista_productos_factura_Brit.GetFirstSelected()
        if indice_seleccionado_Brit != -1:
            self.lista_productos_factura_Brit.DeleteItem(indice_seleccionado_Brit)
            self.actualizar_total()
        else:
            wx.MessageBox("Seleccione un producto para eliminar.", "Error", wx.ICON_ERROR)

    def actualizar_total(self):
        total_Brit = 0
        for i in range(self.lista_productos_factura_Brit.GetItemCount()):
            # Eliminar el símbolo de guaraníes y los puntos para convertir a float
            total_item = self.lista_productos_factura_Brit.GetItem(i, 4).GetText().replace("₲ ", "").replace(".", "")
            total_Brit += float(total_item)

        # Formatear el total con puntos, símbolo de guaraníes y el símbolo ₲
        total_formateado = "₲ {:,.0f}".format(total_Brit).replace(",", ".")
        self.total_txt_Brit.SetLabel(total_formateado)

    def generar_factura(self, event):
        # Obtener la fecha actual en formato día/mes/año
        fecha_emision_Brit = datetime.datetime.now().strftime('%d/%m/%Y')

        # Obtener los datos del cliente
        try:
            id_cliente_Brit = int(self.cliente_txt_Brit.split(" - ")[0])
            query_cliente = "SELECT cliente_Brit, CI_Brit, direccion_Brit, telefono_Brit FROM Clientes WHERE id_cliente_Brit = ?"
            cliente_info = ejecutar_consulta(query_cliente, (id_cliente_Brit,))
            if cliente_info:
                nombre_cliente = cliente_info[0][0]
                cliente_ci_ruc = cliente_info[0][1]
                cliente_direccion = cliente_info[0][2]
                cliente_telefono = cliente_info[0][3]
            else:
                nombre_cliente = "Cliente Desconocido"
                cliente_ci_ruc = "N/A"
                cliente_direccion = "N/A"
                cliente_telefono = ""
        except (ValueError, IndexError):
            wx.MessageBox("Seleccione un cliente válido.", "Error", wx.ICON_ERROR)
            return

        # Calcular subtotal, impuesto y total
        subtotal_Brit = 0
        productos_para_pdf = []
        for i in range(self.lista_productos_factura_Brit.GetItemCount()):
            precio_unitario_str = self.lista_productos_factura_Brit.GetItem(i, 2).GetText().replace("₲ ", "").replace(".", "")
            cantidad_str = self.lista_productos_factura_Brit.GetItem(i, 3).GetText()
            precio_unitario_Brit = float(precio_unitario_str)
            cantidad_Brit = int(cantidad_str)
            subtotal_Brit += precio_unitario_Brit * cantidad_Brit
            productos_para_pdf.append({
                'id': self.lista_productos_factura_Brit.GetItem(i, 0).GetText(),
                'descripcion': self.lista_productos_factura_Brit.GetItem(i, 1).GetText(),
                'precio_unitario': precio_unitario_str,
                'cantidad': cantidad_str,
                'total': self.lista_productos_factura_Brit.GetItem(i, 4).GetText().replace("₲ ", "").replace(".", "") # Quitar símbolo y puntos
            })

        impuesto_Brit = subtotal_Brit * 0.1
        total_Brit = subtotal_Brit + impuesto_Brit

        # Obtener la forma de pago seleccionada
        forma_pago_Brit = self.forma_pago_Brit.GetStringSelection()

        # Insertar la factura en la base de datos y obtener el ID de la factura
        query_factura_Brit = """
            INSERT INTO Facturas (id_cliente_Brit, fecha_emision_Brit, subtotal_Brit, impuesto_Brit, total_Brit, forma_pago_Brit) 
            VALUES (?, ?, ?, ?, ?, ?)
        """
        parametros_factura_Brit = (id_cliente_Brit, fecha_emision_Brit, subtotal_Brit, impuesto_Brit, total_Brit, forma_pago_Brit)
        try:
            conn = sqlite3.connect('facturacion.db')
            cursor = conn.cursor()
            cursor.execute(query_factura_Brit, parametros_factura_Brit)
            conn.commit()
            id_factura_Brit = cursor.lastrowid
            conn.close()
        except Exception as e:
            wx.MessageBox(f"Error al generar la factura: {str(e)}", "Error", wx.ICON_ERROR)
            return

        # Insertar los productos en la base de datos y actualizar el stock
        for i in range(self.lista_productos_factura_Brit.GetItemCount()):
            id_producto_Brit = int(self.lista_productos_factura_Brit.GetItem(i, 0).GetText())
            cantidad_Brit = int(self.lista_productos_factura_Brit.GetItem(i, 3).GetText())
            precio_unitario_Brit = float(self.lista_productos_factura_Brit.GetItem(i, 2).GetText().replace("₲ ", "").replace(".", ""))
            query_detalle_Brit = """
                INSERT INTO DetallesFactura (id_factura_Brit, id_producto_Brit, cantidad_Brit, precio_unitario_Brit)
                VALUES (?, ?, ?, ?)
            """
            parametros_detalle_Brit = (id_factura_Brit, id_producto_Brit, cantidad_Brit, precio_unitario_Brit)
            try:
                conn = sqlite3.connect('facturacion.db')
                cursor = conn.cursor()
                cursor.execute(query_detalle_Brit, parametros_detalle_Brit)
                conn.commit()
                conn.close()
            except Exception as e:
                wx.MessageBox(f"Error al insertar el producto {id_producto_Brit}: {str(e)}", "Error", wx.ICON_ERROR)
                return

            # Actualizar el stock del producto
            query_actualizar_stock_Brit = "UPDATE Productos SET stock_Brit = stock_Brit - ? WHERE id_producto_Brit = ?"
            parametros_actualizar_stock_Brit = (cantidad_Brit, id_producto_Brit)
            try:
                conn = sqlite3.connect('facturacion.db')
                cursor = conn.cursor()
                cursor.execute(query_actualizar_stock_Brit, parametros_actualizar_stock_Brit)
                conn.commit()
                conn.close()
            except Exception as e:
                wx.MessageBox(f"Error al actualizar el stock del producto {id_producto_Brit}: {str(e)}", "Error", wx.ICON_ERROR)
                return

        # Insertar el pago en la tabla Pagos
        fecha_pago_Brit = wx.DateTime.Now().FormatISODate()
        monto_Brit = total_Brit
        query_pago_Brit = "INSERT INTO Pagos (id_factura_Brit, fecha_pago_Brit, monto_Brit, forma_pago_Brit) VALUES (?, ?, ?, ?)"
        parametros_pago_Brit = (id_factura_Brit, fecha_pago_Brit, monto_Brit, forma_pago_Brit)
        try:
            conn = sqlite3.connect('facturacion.db')
            cursor = conn.cursor()
            cursor.execute(query_pago_Brit, parametros_pago_Brit)
            conn.commit()
            conn.close()
        except Exception as e:
            wx.MessageBox(f"Error al insertar el pago: {str(e)}", "Error", wx.ICON_ERROR)
            return

        # Generar el PDF de la factura
        self.generar_pdf_factura(id_factura_Brit, nombre_cliente, fecha_emision_Brit, productos_para_pdf, subtotal_Brit, impuesto_Brit, total_Brit, forma_pago_Brit, cliente_ci_ruc, cliente_direccion, cliente_telefono)

        # Mostrar un mensaje de éxito
        wx.MessageBox(f"Factura {id_factura_Brit} generada exitosamente.", "Éxito", wx.ICON_INFORMATION)

        # Limpiar los campos para una nueva factura
        self.limpiar_campos()

        # Actualizar la lista de pagos en GestionPagos
        self.gestion_pagos_Brit.cargar_pagos()


    def generar_pdf_factura(self, id_factura, nombre_cliente, fecha_emision, productos, subtotal, impuesto, total, forma_pago, cliente_ci_ruc, cliente_direccion, cliente_telefono="", formato_ticket=True):
        """Genera el PDF de la factura en formato carta o ticket."""

        if formato_ticket:
            pagesize = A6
            c = canvas.Canvas(f"factura_{id_factura}.pdf", pagesize=pagesize)
            try:
                pdfmetrics.registerFont(TTFont('Courier', 'Courier'))
            except Exception as e:
                print(f"Error al registrar la fuente Courier: {e}")
                c.setFont("Helvetica", 8)
            else:
                c.setFont("Courier", 8)

            y = pagesize[1] - 20
            line_height = 8
            max_descripcion_length = 14
            start_x = 10
            col_padding = 5
            c.setFont("Courier", 8)

            def draw_line(text, x, y_pos, align='left'):
                if align == 'right':
                    c.drawRightString(x, y_pos, text)
                elif align == 'center':
                    c.drawCentredString(pagesize[0] / 2, y_pos, text)
                else:
                    c.drawString(x, y_pos, text)

            # **Pre-cálculo del ancho aproximado del bloque**
            max_line_width = max(
                stringWidth("SUPER GUSTACO", "Courier", 8),
                stringWidth("RUC: 2924912", "Courier", 8),
                stringWidth("Av. Defensores del Chaco, Fortin Camacho", "Courier", 8),
                stringWidth("Tel: 0983273773", "Courier", 8),
                stringWidth("----------------------------------------------------", "Courier", 8),
                stringWidth(f"Factura Nro: {id_factura}", "Courier", 8),
                stringWidth(f"Fecha: {fecha_emision}", "Courier", 8),
                stringWidth(f"Cliente: {nombre_cliente[:20]}", "Courier", 8),
                stringWidth(f"CI/RUC: {cliente_ci_ruc}", "Courier", 8),
                stringWidth("ID Cant. Descripción P.Unit Total", "Courier", 8),
                stringWidth("Pago: Efectivo", "Courier", 8),  # Ajustar según la forma de pago
                stringWidth("Gracias por su compra.", "Courier", 8),
                stringWidth("¡Vuelva pronto!", "Courier", 8)
            )
            start_x = (pagesize[0] - max_line_width) / 2  # Calcular el margen izquierdo

            # Encabezado (Centrado)
            draw_line("SUPER GUSTACO", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line(f"RUC: 2924912", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line("Av. Defensores del Chaco, Fortin Camacho", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line("Tel: 0983273773", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line("----------------------------------------------------", pagesize[0] / 2, y, 'center')
            y -= line_height

            # Información de la Factura (Centrado)
            draw_line(f"Factura Nro: {id_factura}", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line(f"Fecha: {fecha_emision}", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line(f"Cliente: {nombre_cliente[:20]}", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line(f"CI/RUC: {cliente_ci_ruc}", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line("----------------------------------------------------", pagesize[0] / 2, y, 'center')
            y -= line_height

            # Encabezados de columna (Ajustado con offsets)
            col_id = start_x
            col_cant = start_x + 20
            col_desc = start_x + 40
            col_precio = pagesize[0] - 50
            col_total = pagesize[0] - 10

            draw_line("ID", col_id, y)
            draw_line("Cant.", col_cant, y)
            draw_line("Descripción", col_desc, y)
            draw_line("P.Unit", col_precio, y, 'right')
            draw_line("Total", col_total, y, 'right')
            y -= line_height
            draw_line("----------------------------------------------------", pagesize[0] / 2, y, 'center')
            y -= line_height

            for p in productos:
                prod_id = str(p['id']).rjust(2)
                cantidad = str(p['cantidad']).rjust(2)
                precio_unitario = f"{p['precio_unitario']}".rjust(5)
                total_item = f"{p['total']}".rjust(5)
                descripcion = p['descripcion']
                lineas_descripcion = [descripcion[i:i + max_descripcion_length] for i in range(0, len(descripcion), max_descripcion_length)]

                # Primera línea del producto
                c.drawString(col_id, y, prod_id)
                c.drawString(col_cant, y, cantidad)
                c.drawString(col_desc, y, lineas_descripcion[0].ljust(max_descripcion_length))
                c.drawRightString(col_precio, y, precio_unitario)
                c.drawRightString(col_total, y, total_item)
                y -= line_height

                # Líneas adicionales de la descripción
                for linea in lineas_descripcion[1:]:
                    c.drawString(col_desc + 9, y, linea.ljust(max_descripcion_length))
                    y -= line_height

            draw_line("----------------------------------------------------", pagesize[0] / 2, y, 'center')
            y -= line_height

            # Totales (Alineados a la derecha, bloque centrado)
            draw_line(f"Subtotal: {int(subtotal):>9}", pagesize[0] - 10, y, 'right')
            y -= line_height
            draw_line(f"IVA (10%): {int(impuesto):>9}", pagesize[0] - 10, y, 'right')
            y -= line_height
            draw_line(f"TOTAL: {int(total):>9}", pagesize[0] - 10, y, 'right')
            y -= line_height
            draw_line(f"Pago: {forma_pago}", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line("----------------------------------------------------", pagesize[0] / 2, y, 'center')
            y -= line_height

            # Mensajes finales (Centrado)
            draw_line("Gracias por su compra.", pagesize[0] / 2, y, 'center')
            y -= line_height
            draw_line("¡Vuelva pronto!", pagesize[0] / 2, y, 'center')

        else:
            # El código para el formato carta se mantiene igual
            c.setFont("Helvetica", 10)
            empresa_nombre = "Super Gustaco"
            empresa_ruc = "2924912"
            empresa_direccion = "Av. Defensores del Chaco, Fortin Camacho"
            empresa_telefono = "0983273773"

            c.drawString(1 * inch, 10.5 * inch, empresa_nombre)
            c.drawString(1 * inch, 10.25 * inch, f"RUC: {empresa_ruc}")
            c.drawString(1 * inch, 10 * inch, empresa_direccion)
            c.drawString(1 * inch, 9.75 * inch, f"Teléfono: {empresa_telefono}")
            c.drawString(4 * inch, 10.5 * inch, f"Factura No: {id_factura}")
            c.drawString(4 * inch, 10.25 * inch, f"Fecha de Emisión: {fecha_emision}")
            c.drawString(1 * inch, 8.5 * inch, f"Cliente: {nombre_cliente}")
            c.drawString(1 * inch, 8.25 * inch, f"CI/RUC: {cliente_ci_ruc}")
            c.drawString(1 * inch, 8 * inch, f"Dirección: {cliente_direccion}")
            if cliente_telefono:
                c.drawString(1 * inch, 7.75 * inch, f"Teléfono: {cliente_telefono}")

            data = [["ID", "Descripción", "Precio Unitario", "Cantidad", "Total"]]
            for p in productos:
                data.append([p['id'], p['descripcion'], f"₲ {int(p['precio_unitario']):,}".replace(",", "."), p['cantidad'], f"₲ {int(p['total']):,}".replace(",", ".")])

            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            table.wrapOn(c, 6 * inch, 6 * inch)
            table.drawOn(c, 1 * inch, 6.5 * inch)

            c.drawString(4 * inch, 4.5 * inch, f"Subtotal: ₲ {int(subtotal):,}".replace(",", "."))
            c.drawString(4 * inch, 4.25 * inch, f"IVA (10%): ₲ {int(impuesto):,}".replace(",", "."))
            c.drawString(4 * inch, 4 * inch, f"Total: ₲ {int(total):,}".replace(",", "."))
            c.drawString(4 * inch, 3.75 * inch, f"Forma de Pago: {forma_pago}")
            c.drawString(1 * inch, 2.75 * inch, "Gracias por su compra.")

        c.save()
        wx.MessageBox(f"Factura {id_factura} generada en factura_{id_factura}.pdf", "PDF Generado", wx.ICON_INFORMATION)



    def limpiar_campos(self):
        self.cliente_txt_Brit = ""
        self.lista_productos_factura_Brit.DeleteAllItems()
        self.total_txt_Brit.SetLabel("0.00")
        self.buscar_cliente_ctrl_Brit.Clear()
        self.buscar_producto_ctrl_Brit.Clear()
        self.lista_clientes_Brit.Clear()
        self.lista_productos_Brit.Clear()

    def mostrar_pagos(self, event):
        self.gestion_pagos_Brit.Show()
        self.gestion_pagos_Brit.cargar_pagos()
import wx.adv
from basedatos import ejecutar_consulta
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
import os

class GestionProductos(wx.Panel):
    def __init__(self, parent, usuario_rol):
        super().__init__(parent)
        self.usuario_rol = usuario_rol
        self.InitUI()

    def InitUI(self):
        # Interfaz de Gestión de Productos
        self.SetBackgroundColour('#b8bc94')
        titulo = wx.StaticText(self, label="Gestor de Productos", pos=(300, 3))
        titulo.SetFont(wx.Font(16, wx.SWISS, wx.NORMAL, wx.BOLD))

        notebook = wx.Notebook(self, pos=(10, 70), size=(480, 320), style=wx.NB_TOP)

        if self.usuario_rol == 'admin':
            # Panel para agregar productos (solo para admin)
            panel_agregar_Brit = wx.Panel(notebook)
            sizer_agregar_Brit = wx.GridBagSizer(5, 5)

            sizer_agregar_Brit.Add(wx.StaticText(panel_agregar_Brit, label="Nombre:"), pos=(1, 1))
            self.nombre_Brit = wx.TextCtrl(panel_agregar_Brit)
            sizer_agregar_Brit.Add(self.nombre_Brit, pos=(1, 2))

            sizer_agregar_Brit.Add(wx.StaticText(panel_agregar_Brit, label="Descripción:"), pos=(2, 1))
            self.descripcion_Brit = wx.TextCtrl(panel_agregar_Brit)
            sizer_agregar_Brit.Add(self.descripcion_Brit, pos=(2, 2))

            sizer_agregar_Brit.Add(wx.StaticText(panel_agregar_Brit, label="Precio Unitario:"), pos=(3, 1))
            self.precio_Brit = wx.TextCtrl(panel_agregar_Brit)
            self.precio_Brit.Bind(wx.EVT_CHAR, self.validar_entrada_numerica)   # Validación de entrada numérica
            sizer_agregar_Brit.Add(self.precio_Brit, pos=(3, 2))

            sizer_agregar_Brit.Add(wx.StaticText(panel_agregar_Brit, label="Stock:"), pos=(4, 1))
            self.stock_Brit = wx.TextCtrl(panel_agregar_Brit)
            self.stock_Brit.Bind(wx.EVT_CHAR, self.validar_entrada_numerica)   # Validación de entrada numérica
            sizer_agregar_Brit.Add(self.stock_Brit, pos=(4, 2))

            guardar_producto_btn_Brit = wx.Button(panel_agregar_Brit, label="Guardar Producto")
            guardar_producto_btn_Brit.Bind(wx.EVT_BUTTON, self.guardar_producto)
            sizer_agregar_Brit.Add(guardar_producto_btn_Brit, pos=(5, 1), span=(1, 2), flag=wx.EXPAND)

            panel_agregar_Brit.SetSizerAndFit(sizer_agregar_Brit)
            notebook.AddPage(panel_agregar_Brit, "Agregar Producto")
        else:
            # Para usuarios, inicializar los atributos en None para evitar errores
            self.nombre_Brit = None
            self.descripcion_Brit = None
            self.precio_Brit = None
            self.stock_Brit = None

        # Panel para listar productos (visible para ambos roles)
        panel_listar_Brit = wx.Panel(notebook)
        sizer_listar_Brit = wx.BoxSizer(wx.VERTICAL)

        self.search_ctrl_Brit = wx.SearchCtrl(panel_listar_Brit, style=wx.TE_PROCESS_ENTER)
        sizer_listar_Brit.Add(self.search_ctrl_Brit, 0, wx.ALL | wx.EXPAND, 5)
        self.search_ctrl_Brit.Bind(wx.EVT_TEXT, self.on_search)

        self.search_btn_Brit = wx.Button(panel_listar_Brit, label="Buscar")
        self.search_btn_Brit.Bind(wx.EVT_BUTTON, self.on_search)
        sizer_listar_Brit.Add(self.search_btn_Brit, 0, wx.ALL | wx.CENTER, 5)

        sizer_botones = wx.BoxSizer(wx.HORIZONTAL)
        self.lista_productos_Brit = wx.ListCtrl(panel_listar_Brit, style=wx.LC_REPORT | wx.LC_HRULES)
        self.lista_productos_Brit.InsertColumn(0, 'ID', width=90)
        self.lista_productos_Brit.InsertColumn(1, 'Nombre', width=200)
        self.lista_productos_Brit.InsertColumn(2, 'Descripción', width=200)
        self.lista_productos_Brit.InsertColumn(3, 'Precio Unitario', width=150)
        self.lista_productos_Brit.InsertColumn(4, 'Stock', width=108)
        sizer_listar_Brit.Add(self.lista_productos_Brit, 1, wx.ALL | wx.EXPAND, 5)

        editar_producto_btn_Brit = wx.Button(panel_listar_Brit, label="Editar")
        editar_producto_btn_Brit.Bind(wx.EVT_BUTTON, self.editar_producto)
        sizer_botones.Add(editar_producto_btn_Brit, 0, wx.ALL, 5)

        # Crear el botón de eliminar solo si el usuario es 'admin'
        if self.usuario_rol == 'admin':
            eliminar_producto_btn_Brit = wx.Button(panel_listar_Brit, label="Eliminar")
            eliminar_producto_btn_Brit.Bind(wx.EVT_BUTTON, self.eliminar_producto)
            sizer_botones.Add(eliminar_producto_btn_Brit, 0, wx.ALL, 5)

             # *** AÑADE ESTA SECCIÓN ***
            generar_reporte_btn_Brit = wx.Button(panel_listar_Brit, label="Generar Reporte")
            generar_reporte_btn_Brit.Bind(wx.EVT_BUTTON, self.generar_reporte_pdf) # Asocia la función de generación de PDF
            sizer_botones.Add(generar_reporte_btn_Brit, 0, wx.ALL, 5)
            # *** FIN DE LA SECCIÓN A AÑADIR ***

        sizer_listar_Brit.Add(sizer_botones, 0, wx.ALL | wx.CENTER, 5)  # Agregar el sizer de botones

        panel_listar_Brit.SetSizerAndFit(sizer_listar_Brit)

        # Añadir los paneles al notebook
        notebook.AddPage(panel_listar_Brit, "Listar Productos")
        if self.usuario_rol == 'admin':
            pass # El panel de agregar ya se añadió para admin

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(notebook, 1, wx.ALL | wx.EXPAND, 5)
        self.SetSizer(sizer)

        # Cargar los productos al iniciar
        self.cargar_productos()

    def validar_entrada_numerica(self, event):
        key_code = event.GetKeyCode()

        # Permitir caracteres de control como backspace, delete, etc.
        if key_code in (wx.WXK_BACK, wx.WXK_DELETE, wx.WXK_TAB, wx.WXK_LEFT, wx.WXK_RIGHT):
            event.Skip()
            return

        # Permitir solo números y punto decimal
        if chr(key_code).isdigit() or chr(key_code) == '.':
            event.Skip()
        else:
            return

    def guardar_producto(self, event):
        nombre = self.nombre_Brit.GetValue()
        descripcion = self.descripcion_Brit.GetValue()
        precio = self.precio_Brit.GetValue()
        stock = self.stock_Brit.GetValue()

        # Validar datos
        if not nombre or not descripcion or not precio or not stock:
            wx.MessageBox("Por favor, complete todos los campos.", "Error", wx.ICON_ERROR)
            return

        try:
            precio = float(precio)
            stock = int(stock)
        except ValueError:
            wx.MessageBox("El precio debe ser un número y el stock debe ser un entero.", "Error", wx.ICON_ERROR)
            return

        query = "INSERT INTO Productos (nombre_Brit, descripcion_Brit, precio_unitario_Brit, stock_Brit) VALUES (?, ?, ?, ?)"
        parametros = (nombre, descripcion, precio, stock)
        ejecutar_consulta(query, parametros)
        wx.MessageBox("Producto guardado correctamente", "Info")
        # Limpiar los campos de entrada después de guardar
        self.nombre_Brit.Clear()
        self.descripcion_Brit.Clear()
        self.precio_Brit.Clear()
        self.stock_Brit.Clear()

        self.cargar_productos()

    def cargar_productos(self):
        self.lista_productos_Brit.DeleteAllItems()
        query = "SELECT id_producto_Brit, nombre_Brit, descripcion_Brit, precio_unitario_Brit, stock_Brit FROM Productos"
        resultados = ejecutar_consulta(query)

        for row in resultados:
            indice = self.lista_productos_Brit.GetItemCount()
            self.lista_productos_Brit.InsertItem(indice, str(row[0]))
            for i in range(1, self.lista_productos_Brit.GetColumnCount()):
                if i == 3:   # Columna "Precio Unitario"
                    precio_formateado = "₲ {:,.0f}".format(float(row[i])).replace(",", ".")
                    self.lista_productos_Brit.SetItem(indice, i, precio_formateado)
                else:
                    self.lista_productos_Brit.SetItem(indice, i, str(row[i]))

    def on_search(self, event):
        texto_busqueda = self.search_ctrl_Brit.GetValue()
        query = f"SELECT id_producto_Brit, nombre_Brit, descripcion_Brit, precio_unitario_Brit, stock_Brit FROM Productos WHERE nombre_Brit LIKE '%{texto_busqueda}%'"
        resultados = ejecutar_consulta(query)
        self.lista_productos_Brit.DeleteAllItems()
        for row in resultados:
            indice = self.lista_productos_Brit.GetItemCount()
            self.lista_productos_Brit.InsertItem(indice, str(row[0]))
            for i in range(1, self.lista_productos_Brit.GetColumnCount()):
                if i == 3:   # Columna "Precio Unitario"
                    precio_formateado = "₲ {:,.0f}".format(float(row[i])).replace(",", ".")
                    self.lista_productos_Brit.SetItem(indice, i, precio_formateado)
                else:
                    self.lista_productos_Brit.SetItem(indice, i, str(row[i]))

    def editar_producto(self, event):
        seleccion = self.lista_productos_Brit.GetFirstSelected()
        if seleccion >= 0 and self.usuario_rol == 'admin':
            id_producto_Brit = self.lista_productos_Brit.GetItemText(seleccion)
            nombre = self.lista_productos_Brit.GetItem(seleccion, 1).GetText()
            descripcion = self.lista_productos_Brit.GetItem(seleccion, 2).GetText()
            precio = self.lista_productos_Brit.GetItem(seleccion, 3).GetText().replace("₲ ", "").replace(".", "")
            stock = self.lista_productos_Brit.GetItem(seleccion, 4).GetText()

            dialogo_Brit = wx.Dialog(self, title="Editar Producto", size=(300, 200))
            sizer_dialogo_Brit = wx.GridBagSizer(5, 5)
            sizer_dialogo_Brit.Add(wx.StaticText(dialogo_Brit, label="Nombre:"), pos=(0, 0))
            nombre_ctrl_Brit = wx.TextCtrl(dialogo_Brit, value=nombre)
            sizer_dialogo_Brit.Add(nombre_ctrl_Brit, pos=(0, 1))

            sizer_dialogo_Brit.Add(wx.StaticText(dialogo_Brit, label="Descripción:"), pos=(1, 0))
            descripcion_ctrl_Brit = wx.TextCtrl(dialogo_Brit, value=descripcion)
            sizer_dialogo_Brit.Add(descripcion_ctrl_Brit, pos=(1, 1))

            sizer_dialogo_Brit.Add(wx.StaticText(dialogo_Brit, label="Precio Unitario:"), pos=(2, 0))
            precio_ctrl_Brit = wx.TextCtrl(dialogo_Brit, value=precio)
            sizer_dialogo_Brit.Add(precio_ctrl_Brit, pos=(2, 1))

            sizer_dialogo_Brit.Add(wx.StaticText(dialogo_Brit, label="Stock:"), pos=(3, 0))
            stock_ctrl_Brit = wx.TextCtrl(dialogo_Brit, value=stock)
            sizer_dialogo_Brit.Add(stock_ctrl_Brit, pos=(3, 1))

            guardar_btn_Brit = wx.Button(dialogo_Brit, label="Guardar")
            sizer_dialogo_Brit.Add(guardar_btn_Brit, pos=(4, 0), span=(1, 2), flag=wx.EXPAND)

            dialogo_Brit.SetSizerAndFit(sizer_dialogo_Brit)

            guardar_btn_Brit.Bind(wx.EVT_BUTTON, lambda evt: self.actualizar_producto(evt, dialogo_Brit, id_producto_Brit, nombre_ctrl_Brit.GetValue(), descripcion_ctrl_Brit.GetValue(), precio_ctrl_Brit.GetValue(), stock_ctrl_Brit.GetValue()))
            dialogo_Brit.ShowModal()
        elif self.usuario_rol == 'usuario':
            wx.MessageBox("No tiene permisos para editar productos.", "Acceso Denegado", wx.ICON_WARNING)
        else:
            wx.MessageBox("Seleccione un producto para editar.", "Error", wx.ICON_ERROR)
    def eliminar_producto(self, event):
        seleccion = self.lista_productos_Brit.GetFirstSelected()
        if seleccion >= 0:
            id_producto_Brit = self.lista_productos_Brit.GetItemText(seleccion)
            nombre = self.lista_productos_Brit.GetItem(seleccion, 1).GetText()

            confirmacion = wx.MessageBox(f"¿Estás seguro de que deseas eliminar el producto '{nombre}'?", 
                                         "Confirmar eliminación", wx.YES_NO | wx.ICON_QUESTION)
            if confirmacion == wx.YES:
                query = "DELETE FROM Productos WHERE id_producto_Brit = ?"
                ejecutar_consulta(query, (id_producto_Brit,))
                wx.MessageBox("Producto eliminado correctamente.", "Éxito", wx.ICON_INFORMATION)
                self.cargar_productos()
        else:
            wx.MessageBox("Por favor, seleccione un producto para eliminar.", "Error", wx.ICON_ERROR)


    def actualizar_producto(self, event, dialog, id_producto_Brit, nombre, descripcion, precio, stock):
        query = "UPDATE Productos SET nombre_Brit = ?, descripcion_Brit = ?, precio_unitario_Brit = ?, stock_Brit = ? WHERE id_producto_Brit = ?"
        parametros = (nombre, descripcion, precio, stock, id_producto_Brit)
        ejecutar_consulta(query, parametros)
        dialog.Destroy()
        self.cargar_productos()

    def generar_reporte_pdf(self, event):
        try:
            # Crear nombre de archivo con fecha y hora
            fecha_hora = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
            nombre_archivo = f"Reporte_Productos_{fecha_hora}.pdf"

            # Crear canvas
            c = canvas.Canvas(nombre_archivo, pagesize=letter)
            width, height = letter

            c.setFont("Helvetica-Bold", 16)
            c.drawString(200, height - 40, "REPORTE DE PRODUCTOS")

            c.setFont("Helvetica", 10)
            c.drawString(40, height - 60, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

            # Encabezados
            encabezados = ['ID', 'Nombre', 'Descripción', 'Precio Unitario', 'Stock']
            ancho_columnas = [50, 150, 150, 100, 80] # Ajusta los anchos según necesites
            x = 40
            y = height - 100
            c.setFont("Helvetica-Bold", 10)
            for i, col in enumerate(encabezados):
                c.drawString(x, y, col)
                x += ancho_columnas[i]
            y -= 20

            # Datos
            c.setFont("Helvetica", 9)
            for i in range(self.lista_productos_Brit.GetItemCount()):
                x = 40
                for j in range(self.lista_productos_Brit.GetColumnCount()):
                    texto = self.lista_productos_Brit.GetItemText(i, j)
                    c.drawString(x, y, texto)
                    x += ancho_columnas[j]
                y -= 15 # Reduce el espaciado entre filas
                if y < 50:  # Salto de página
                    c.showPage()
                    y = height - 50
                    c.setFont("Helvetica", 9)
                    # Volver a escribir encabezados en la nueva página si lo deseas
                    x_encabezado = 40
                    c.setFont("Helvetica-Bold", 10)
                    for k, col in enumerate(encabezados):
                        c.drawString(x_encabezado, y, col)
                        x_encabezado += ancho_columnas[k]
                    y -= 20
                    c.setFont("Helvetica", 9)

            c.save()

            wx.MessageBox(f"Reporte de productos generado exitosamente:\n{os.path.abspath(nombre_archivo)}", "Éxito", wx.ICON_INFORMATION)

        except Exception as e:
            wx.MessageBox(f"Error al generar el reporte de productos: {e}", "Error", wx.ICON_ERROR)
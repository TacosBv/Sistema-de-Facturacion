import sqlite3
import wx
import datetime
from basedatos import ejecutar_consulta
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

class GestionPagos(wx.Panel):
    def __init__(self, parent, usuario_rol):
        wx.Panel.__init__(self, parent)
        self.usuario_rol = usuario_rol
        self.SetBackgroundColour('#b8bc94')

        titulo = wx.StaticText(self, label="Gestor de Pagos", pos=(300, 3))
        titulo.SetFont(wx.Font(16, wx.SWISS, wx.NORMAL, wx.BOLD))

        notebook = wx.Notebook(self, pos=(10, 70), size=(780, 360))

        panel_listar = wx.Panel(notebook)
        sizer_listar = wx.BoxSizer(wx.VERTICAL)

        # Buscador por CI
        buscador_sizer = wx.BoxSizer(wx.HORIZONTAL)
        buscador_sizer.Add(wx.StaticText(panel_listar, label="Buscar por CI:"), 0, wx.ALL | wx.CENTER, 5)
        self.buscar_ci_txt = wx.TextCtrl(panel_listar)
        buscador_sizer.Add(self.buscar_ci_txt, 1, wx.ALL | wx.EXPAND, 5)
        buscar_btn = wx.Button(panel_listar, label="Buscar")
        buscar_btn.Bind(wx.EVT_BUTTON, self.buscar_por_ci)
        buscador_sizer.Add(buscar_btn, 0, wx.ALL | wx.CENTER, 5)
        sizer_listar.Add(buscador_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Lista de pagos
        self.lista_pagos_Brit = wx.ListCtrl(panel_listar, style=wx.LC_REPORT | wx.LC_HRULES)
        columnas = [
            ('ID Pago', 50),
            ('ID Factura', 70),
            ('Producto', 100),
            ('Cantidad', 70),
            ('Fecha de Pago', 100),
            ('Monto', 80),
            ('Forma de Pago', 100),
            ('Cliente', 100),
            ('CI', 90)
        ]

        for i, (titulo_col, ancho) in enumerate(columnas):
            self.lista_pagos_Brit.InsertColumn(i, titulo_col)
            self.lista_pagos_Brit.SetColumnWidth(i, ancho)

        sizer_listar.Add(self.lista_pagos_Brit, 1, wx.ALL | wx.EXPAND, 5)

        # Botones
        sizer_botones = wx.BoxSizer(wx.HORIZONTAL)

        actualizar_btn_Brit = wx.Button(panel_listar, label="Actualizar")
        actualizar_btn_Brit.Bind(wx.EVT_BUTTON, self.cargar_pagos)
        sizer_botones.Add(actualizar_btn_Brit, 0, wx.ALL | wx.CENTER, 5)

        if self.usuario_rol == 'admin':
            generar_reporte_btn = wx.Button(panel_listar, label="Generar Reporte")
            generar_reporte_btn.Bind(wx.EVT_BUTTON, self.generar_reporte_pdf)
            sizer_botones.Add(generar_reporte_btn, 0, wx.ALL | wx.CENTER, 5)

        sizer_listar.Add(sizer_botones, 0, wx.ALL | wx.CENTER, 5)

        panel_listar.SetSizerAndFit(sizer_listar)
        notebook.AddPage(panel_listar, "Listar Pagos")

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(notebook, 1, wx.ALL | wx.EXPAND, 5)
        self.SetSizer(sizer)

        self.cargar_pagos()

    def cargar_pagos(self, event=None, ci_filtro=None):
        self.lista_pagos_Brit.DeleteAllItems()

        query = """
            SELECT
                p.id_pago_Brit,
                p.id_factura_Brit,
                pr.nombre_Brit AS producto,
                df.cantidad_Brit AS cantidad,
                p.fecha_pago_Brit,
                p.monto_Brit,
                p.forma_pago_Brit,
                c.cliente_Brit,
                c.ci_Brit
            FROM Pagos p
            JOIN Facturas f ON p.id_factura_Brit = f.id_factura_Brit
            JOIN DetallesFactura df ON f.id_factura_Brit = df.id_factura_Brit
            JOIN Productos pr ON df.id_producto_Brit = pr.id_producto_Brit
            JOIN Clientes c ON f.id_cliente_Brit = c.id_cliente_Brit
        """
        params = ()
        if ci_filtro:
            query += " WHERE c.ci_Brit = ?"
            params = (ci_filtro,)

        resultados = ejecutar_consulta(query, params)

        for row in resultados:
            indice = self.lista_pagos_Brit.GetItemCount()
            self.lista_pagos_Brit.InsertItem(indice, str(row[0]))
            self.lista_pagos_Brit.SetItem(indice, 1, str(row[1]))
            self.lista_pagos_Brit.SetItem(indice, 2, str(row[2]))
            self.lista_pagos_Brit.SetItem(indice, 3, str(row[3]))
            self.lista_pagos_Brit.SetItem(indice, 7, str(row[7]))  # Cliente
            self.lista_pagos_Brit.SetItem(indice, 8, str(row[8]))  # CI

            fecha_formateada = datetime.datetime.strptime(row[4], '%Y-%m-%d').strftime('%d/%m/%Y')
            self.lista_pagos_Brit.SetItem(indice, 4, fecha_formateada)

            monto_formateado = "₲ {:,.0f}".format(row[5]).replace(",", ".")
            self.lista_pagos_Brit.SetItem(indice, 5, monto_formateado)

            self.lista_pagos_Brit.SetItem(indice, 6, str(row[6]))

    def buscar_por_ci(self, event):
        ci = self.buscar_ci_txt.GetValue().strip()
        if ci:
            self.cargar_pagos(ci_filtro=ci)
        else:
            wx.MessageBox("Ingrese un número de CI para buscar.", "Aviso", wx.ICON_WARNING)

    def generar_reporte_pdf(self, event):
        try:
            fecha_hora = datetime.datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
            nombre_archivo = f"Reporte_Pagos_{fecha_hora}.pdf"

            c = canvas.Canvas(nombre_archivo, pagesize=letter)
            width, height = letter

            c.setFont("Helvetica-Bold", 14)
            c.drawString(220, height - 40, "REPORTE DE PAGOS")

            c.setFont("Helvetica", 9)
            c.drawString(40, height - 60, f"Generado: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

            encabezados = ['ID Pago', 'ID Factura', 'Producto', 'Cantidad', 'Fecha de Pago',
                           'Monto', 'Forma de Pago', 'Cliente', 'CI']
            ancho_columnas = [45, 45, 100, 45, 70, 55, 70, 100, 50]

            x_inicial = 40
            y = height - 100

            def dibujar_encabezados(y_pos):
                x = x_inicial
                c.setFont("Helvetica-Bold", 8)
                for i, col in enumerate(encabezados):
                    c.drawString(x, y_pos, col)
                    x += ancho_columnas[i]

            dibujar_encabezados(y)
            y -= 18

            datos = []
            for i in range(self.lista_pagos_Brit.GetItemCount()):
                fila = []
                for j in range(self.lista_pagos_Brit.GetColumnCount()):
                    fila.append(self.lista_pagos_Brit.GetItemText(i, j))
                datos.append(fila)

            datos.sort(key=lambda x: (x[1], x[7]))

            c.setFont("Helvetica", 7.5)
            factura_anterior = ""
            cliente_anterior = ""

            for fila in datos:
                x = x_inicial
                id_factura = fila[1]
                cliente = fila[7]

                if id_factura != factura_anterior or cliente != cliente_anterior:
                    y -= 10
                    factura_anterior = id_factura
                    cliente_anterior = cliente

                for i, texto in enumerate(fila):
                    c.drawString(x, y, texto)
                    x += ancho_columnas[i]

                y -= 12

                if y < 50:
                    c.showPage()
                    y = height - 50
                    dibujar_encabezados(y)
                    y -= 18
                    c.setFont("Helvetica", 7.5)

            c.save()
            wx.MessageBox(f"Reporte de pagos generado exitosamente:\n{os.path.abspath(nombre_archivo)}", "Éxito", wx.ICON_INFORMATION)

        except Exception as e:
            wx.MessageBox(f"Error al generar el reporte de pagos: {e}", "Error", wx.ICON_ERROR)

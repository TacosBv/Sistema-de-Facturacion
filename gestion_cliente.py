import re
import sqlite3
import wx
from basedatos import ejecutar_consulta
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
import os

class GestionClientes(wx.Panel):
    def __init__(self, parent, usuario_rol):
        super().__init__(parent)
        self.usuario_rol = usuario_rol
        self.InitUI()

    def InitUI(self):
        self.SetBackgroundColour('#b8bc94')
        titulo = wx.StaticText(self, label="Gestor de Clientes", pos=(300, 3))
        titulo.SetFont(wx.Font(16, wx.SWISS, wx.NORMAL, wx.BOLD))

        notebook = wx.Notebook(self, pos=(10, 70), size=(480, 320), style=wx.NB_TOP)

        # Panel para agregar clientes
        panel_agregar = wx.Panel(notebook)
        sizer_agregar = wx.GridBagSizer(5, 5)

        sizer_agregar.Add(wx.StaticText(panel_agregar, label="CI:"), pos=(1, 1))
        self.ci_Brit = wx.TextCtrl(panel_agregar)
        sizer_agregar.Add(self.ci_Brit, pos=(1, 2))

        sizer_agregar.Add(wx.StaticText(panel_agregar, label="Cliente:"), pos=(2, 1))
        self.cliente_Brit = wx.TextCtrl(panel_agregar)
        sizer_agregar.Add(self.cliente_Brit, pos=(2, 2))

        sizer_agregar.Add(wx.StaticText(panel_agregar, label="Dirección:"), pos=(3, 1))
        self.direccion_Brit = wx.TextCtrl(panel_agregar)
        sizer_agregar.Add(self.direccion_Brit, pos=(3, 2))

        sizer_agregar.Add(wx.StaticText(panel_agregar, label="Teléfono:"), pos=(4, 1))
        self.telefono_Brit = wx.TextCtrl(panel_agregar)
        self.telefono_Brit.Bind(wx.EVT_CHAR, self.validar_telefono)
        sizer_agregar.Add(self.telefono_Brit, pos=(4, 2))

        sizer_agregar.Add(wx.StaticText(panel_agregar, label="Email:"), pos=(5, 1))
        self.email_Brit = wx.TextCtrl(panel_agregar)
        sizer_agregar.Add(self.email_Brit, pos=(5, 2))

        guardar_cliente_btn = wx.Button(panel_agregar, label="Guardar Cliente")
        guardar_cliente_btn.Bind(wx.EVT_BUTTON, self.guardar_cliente)
        sizer_agregar.Add(guardar_cliente_btn, pos=(6, 1), span=(1, 2), flag=wx.EXPAND)

        panel_agregar.SetSizerAndFit(sizer_agregar)

        # Panel para listar y buscar clientes
        panel_listar = wx.Panel(notebook)
        sizer_listar = wx.BoxSizer(wx.VERTICAL)

        self.search_ctrl_Brit = wx.SearchCtrl(panel_listar, style=wx.TE_PROCESS_ENTER)
        sizer_listar.Add(self.search_ctrl_Brit, 0, wx.ALL | wx.EXPAND, 5)
        self.search_ctrl_Brit.Bind(wx.EVT_TEXT, self.on_search)

        self.search_btn_Brit = wx.Button(panel_listar, label="Buscar")
        self.search_btn_Brit.Bind(wx.EVT_BUTTON, self.on_search)
        sizer_listar.Add(self.search_btn_Brit, 0, wx.ALL | wx.CENTER, 5)

        sizer_botones = wx.BoxSizer(wx.HORIZONTAL)
        self.lista_clientes_Brit = wx.ListCtrl(panel_listar, style=wx.LC_REPORT | wx.LC_HRULES)
        self.lista_clientes_Brit.InsertColumn(0, 'ID', width=50)
        self.lista_clientes_Brit.InsertColumn(1, 'CI', width=100)
        self.lista_clientes_Brit.InsertColumn(2, 'Cliente', width=150)
        self.lista_clientes_Brit.InsertColumn(3, 'Dirección', width=180)
        self.lista_clientes_Brit.InsertColumn(4, 'Teléfono', width=100)
        self.lista_clientes_Brit.InsertColumn(5, 'Email', width=168)
        sizer_listar.Add(self.lista_clientes_Brit, 1, wx.ALL | wx.EXPAND, 5)

        self.editar_cliente_btn_Brit = wx.Button(panel_listar, label="Editar Cliente")
        self.editar_cliente_btn_Brit.Bind(wx.EVT_BUTTON, self.editar_cliente)
        sizer_botones.Add(self.editar_cliente_btn_Brit, 0, wx.ALL, 5)

        # Crear el botón de eliminar solo si el usuario es 'admin'
        if self.usuario_rol == 'admin':
            self.eliminar_cliente_btn_Brit = wx.Button(panel_listar, label="Eliminar Cliente")
            self.eliminar_cliente_btn_Brit.Bind(wx.EVT_BUTTON, self.eliminar_cliente)
            sizer_botones.Add(self.eliminar_cliente_btn_Brit, 0, wx.ALL, 5)
            # Asegúrate de que el sizer de botones se añada al sizer de la lista DESPUÉS de crear el botón
            sizer_listar.Add(sizer_botones, 0, wx.ALL | wx.CENTER, 5)
        else:
            # Si no es admin, igual añadimos el sizer de botones (aunque solo tenga el botón editar)
            sizer_listar.Add(sizer_botones, 0, wx.ALL | wx.CENTER, 5)

        # Crear el botón de eliminar solo si el usuario es 'admin'
        if self.usuario_rol == 'admin':
        # Botón de generar reporte (solo para admin)
            self.generar_reporte_btn = wx.Button(panel_listar, label="Generar Reporte")
            self.generar_reporte_btn.Bind(wx.EVT_BUTTON, self.generar_reporte_pdf)
            sizer_botones.Add(self.generar_reporte_btn, 0, wx.ALL, 5)

        # Añadir los botones (editar, y si es admin también eliminar y generar reporte)
        sizer_listar.Add(sizer_botones, 0, wx.ALL | wx.CENTER, 5)


        panel_listar.SetSizerAndFit(sizer_listar)
        notebook.AddPage(panel_agregar, "Agregar Cliente")
        notebook.AddPage(panel_listar, "Listar Clientes")
        
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(notebook, 1, wx.ALL | wx.EXPAND, 5)
        self.SetSizer(sizer)
        self.cargar_clientes()

    def validar_telefono(self, event):
        """
        Valida la entrada en el campo de teléfono para permitir solo
        dígitos numéricos y limitar la longitud a 10 caracteres.
        """
        keycode = event.GetKeyCode()
        texto_actual = self.telefono_Brit.GetValue()

        if chr(keycode).isdigit() and len(texto_actual) < 10 or keycode in (wx.WXK_BACK, wx.WXK_DELETE):
            event.Skip()
        else:
            return

    def guardar_cliente(self, event):
        # Obtener los valores de los campos
        ci = self.ci_Brit.GetValue()
        cliente = self.cliente_Brit.GetValue()
        direccion = self.direccion_Brit.GetValue()
        telefono = self.telefono_Brit.GetValue()
        email = self.email_Brit.GetValue()

        # Validar que el teléfono tenga al menos 10 números
        if len(telefono) < 10:
            wx.MessageBox("El número de teléfono debe tener al menos 10 dígitos.", "Error", wx.ICON_ERROR)
            return

        # Validar el formato del email
        patron_email = r".+@.+\..+"
        if not re.match(patron_email, email):
            wx.MessageBox("El formato del correo electrónico no es válido.", "Error", wx.ICON_ERROR)
            return

        query = "INSERT INTO Clientes (CI_Brit, cliente_Brit, direccion_Brit, telefono_Brit, email_Brit) VALUES (?, ?, ?, ?, ?)"
        parametros = (ci, cliente, direccion, telefono, email)

        try:
            # Ejecutar la consulta
            ejecutar_consulta(query, parametros)
            wx.MessageBox("Cliente guardado correctamente", "Info")

            # Limpiar los campos de entrada después de guardar
            self.ci_Brit.Clear()
            self.cliente_Brit.Clear()
            self.direccion_Brit.Clear()
            self.telefono_Brit.Clear()
            self.email_Brit.Clear()

            self.cargar_clientes()

        except sqlite3.IntegrityError:  # Capturar la excepción de integridad
            wx.MessageBox("Ya existe un cliente con ese CI.", "Error", wx.ICON_ERROR)
        except Exception as e:
            wx.MessageBox(f"Error al guardar el cliente: {e}", "Error", wx.ICON_ERROR)

    def cargar_clientes(self):
        self.lista_clientes_Brit.DeleteAllItems()
        query = "SELECT * FROM Clientes"
        resultados = ejecutar_consulta(query)
        for row in resultados:
            self.lista_clientes_Brit.Append(row)

    def on_search(self, event):
        texto_busqueda = self.search_ctrl_Brit.GetValue()
        query = f"SELECT * FROM Clientes WHERE CI_Brit LIKE '%{texto_busqueda}%' OR cliente_Brit LIKE '%{texto_busqueda}%'"
        resultados = ejecutar_consulta(query)
        self.lista_clientes_Brit.DeleteAllItems()
        for row in resultados:
            self.lista_clientes_Brit.Append(row)

    def editar_cliente(self, event):
        seleccion = self.lista_clientes_Brit.GetFocusedItem()
        if seleccion == -1:
            wx.MessageBox("Seleccione un cliente para editar", "Error")
            return

        id_cliente_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 0)  # Obtener el ID del cliente

        # Obtener los datos del cliente seleccionado
        ci_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 1)
        cliente_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 2)
        direccion_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 3)
        telefono_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 4)
        email_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 5)

        # Crear un diálogo para editar los datos del cliente
        dlg = wx.Dialog(self, title="Editar Cliente")
        panel_dlg = wx.Panel(dlg)
        sizer_dlg = wx.GridBagSizer(5, 5)

        sizer_dlg.Add(wx.StaticText(panel_dlg, label="CI:"), pos=(1, 1))
        self.edit_ci_Brit = wx.TextCtrl(panel_dlg, value=ci_Brit)
        sizer_dlg.Add(self.edit_ci_Brit, pos=(1, 2))

        sizer_dlg.Add(wx.StaticText(panel_dlg, label="Cliente:"), pos=(2, 1))
        self.edit_cliente_Brit = wx.TextCtrl(panel_dlg, value=cliente_Brit)
        sizer_dlg.Add(self.edit_cliente_Brit, pos=(2, 2))

        sizer_dlg.Add(wx.StaticText(panel_dlg, label="Dirección:"), pos=(3, 1))
        self.edit_direccion_Brit = wx.TextCtrl(panel_dlg, value=direccion_Brit)
        sizer_dlg.Add(self.edit_direccion_Brit, pos=(3, 2))

        sizer_dlg.Add(wx.StaticText(panel_dlg, label="Teléfono:"), pos=(4, 1))
        self.edit_telefono_Brit = wx.TextCtrl(panel_dlg, value=telefono_Brit)
        sizer_dlg.Add(self.edit_telefono_Brit, pos=(4, 2))

        sizer_dlg.Add(wx.StaticText(panel_dlg, label="Email:"), pos=(5, 1))
        self.edit_email_Brit = wx.TextCtrl(panel_dlg, value=email_Brit)
        sizer_dlg.Add(self.edit_email_Brit, pos=(5, 2))

        guardar_cambios_btn = wx.Button(panel_dlg, label="Guardar Cambios")

        # Pasar una referencia explícita al diálogo (dlg) al método guardar_cambios_cliente
        guardar_cambios_btn.Bind(wx.EVT_BUTTON, lambda evt: self.guardar_cambios_cliente(evt, id_cliente_Brit, dlg))
        sizer_dlg.Add(guardar_cambios_btn, pos=(6, 1), span=(1, 2), flag=wx.EXPAND)

        panel_dlg.SetSizerAndFit(sizer_dlg)
        dlg.Fit()
        dlg.ShowModal()

    def guardar_cambios_cliente(self, event, id_cliente_Brit, dlg):
        ci = self.edit_ci_Brit.GetValue()
        cliente = self.edit_cliente_Brit.GetValue()
        direccion = self.edit_direccion_Brit.GetValue()
        telefono = self.edit_telefono_Brit.GetValue()
        email = self.edit_email_Brit.GetValue()

        # Validar que el teléfono tenga al menos 10 números
        if len(telefono) < 10:
            wx.MessageBox("El número de teléfono debe tener al menos 10 dígitos.", "Error", wx.ICON_ERROR)
            return

        # Validar el formato del email
        patron_email = r".+@.+\..+"
        if not re.match(patron_email, email):
            wx.MessageBox("El formato del correo electrónico no es válido.", "Error", wx.ICON_ERROR)
            return

        query = """
            UPDATE Clientes
            SET CI_Brit = ?, cliente_Brit = ?, direccion_Brit = ?, telefono_Brit = ?, email_Brit = ?
            WHERE id_cliente_Brit = ?
        """
        parametros = (ci, cliente, direccion, telefono, email, id_cliente_Brit)

        try:
            ejecutar_consulta(query, parametros)
            wx.MessageBox("Cliente actualizado correctamente", "Info")
            dlg.Destroy()  # Cerrar el diálogo
            self.cargar_clientes()  # Recargar la lista de clientes actualizada
        except Exception as e:
            wx.MessageBox(f"Error al actualizar el cliente: {e}", "Error", wx.ICON_ERROR)


    def eliminar_cliente(self, event):
        seleccion = self.lista_clientes_Brit.GetFocusedItem()
        if seleccion == -1:
            wx.MessageBox("Seleccione un cliente para eliminar", "Error")
            return

        id_cliente_Brit = self.lista_clientes_Brit.GetItemText(seleccion, 0)

        # Confirmación antes de eliminar
        confirmacion = wx.MessageBox(f"¿Está seguro de que desea eliminar el cliente con ID {id_cliente_Brit}?",
                                       "Confirmar eliminación", wx.YES_NO | wx.ICON_QUESTION)

        if confirmacion == wx.YES:
            query = "DELETE FROM Clientes WHERE id_cliente_Brit = ?"
            parametros = (id_cliente_Brit,)

            try:
                ejecutar_consulta(query, parametros)
                wx.MessageBox("Cliente eliminado correctamente", "Info")
            except Exception as e:
                wx.MessageBox(f"Error al ejecutar la consulta: {e}", "Error", wx.ICON_ERROR)

            self.cargar_clientes()

    def generar_reporte_pdf(self, event):
        try:
            # Crear nombre de archivo con fecha y hora
            fecha_hora = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
            nombre_archivo = f"Reporte_Clientes_{fecha_hora}.pdf"

            # Crear canvas
            c = canvas.Canvas(nombre_archivo, pagesize=letter)
            width, height = letter

            c.setFont("Helvetica-Bold", 16)
            c.drawString(200, height - 40, "REPORTE DE CLIENTES")

            c.setFont("Helvetica", 10)
            c.drawString(40, height - 60, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

            # Encabezados
            encabezados = ['ID', 'CI', 'Cliente', 'Dirección', 'Teléfono', 'Email']
            x = 40
            y = height - 100
            c.setFont("Helvetica-Bold", 10)
            for col in encabezados:
                c.drawString(x, y, col)
                x += 90
            y -= 20

            # Datos
            c.setFont("Helvetica", 9)
            query = "SELECT * FROM Clientes"
            resultados = ejecutar_consulta(query)

            for fila in resultados:
                x = 40
                for dato in fila:
                    c.drawString(x, y, str(dato))
                    x += 90
                y -= 20
                if y < 50:  # Salto de página
                    c.showPage()
                    y = height - 50
                    c.setFont("Helvetica", 9)

            c.save()

            wx.MessageBox(f"Reporte generado exitosamente:\n{os.path.abspath(nombre_archivo)}", "Éxito", wx.ICON_INFORMATION)
        except Exception as e:
            wx.MessageBox(f"Error al generar el reporte: {e}", "Error", wx.ICON_ERROR)
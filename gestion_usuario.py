import wx
from basedatos import ejecutar_consulta, hashear_contrasena

class GestionUsuarios(wx.Panel):
    def __init__(self, parent):
        super().__init__(parent)
        self.InitUI()

    def InitUI(self):
        self.SetBackgroundColour('#b8bc94')  # Fondo claro

        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Título
        titulo = wx.StaticText(self, label="Gestión de Usuarios")
        titulo.SetFont(wx.Font(18, wx.SWISS, wx.NORMAL, wx.BOLD))
        main_sizer.Add(titulo, 0, wx.ALL | wx.CENTER, 10)

        # Panel para la lista de usuarios y botones
        content_sizer = wx.BoxSizer(wx.HORIZONTAL)

        # Lista de usuarios
        self.lista_usuarios = wx.ListCtrl(self, style=wx.LC_REPORT | wx.BORDER_SUNKEN)
        self.lista_usuarios.InsertColumn(0, 'ID', width=50)
        self.lista_usuarios.InsertColumn(1, 'Usuario', width=150)
        self.lista_usuarios.InsertColumn(2, 'Rol', width=100)
        self.lista_usuarios.InsertColumn(3, 'Email', width=200)
        content_sizer.Add(self.lista_usuarios, 1, wx.EXPAND | wx.ALL, 10)

        # Panel para los botones
        botones_sizer = wx.BoxSizer(wx.VERTICAL)
        self.agregar_btn = wx.Button(self, label="Agregar Usuario")
        self.editar_btn = wx.Button(self, label="Editar Usuario")
        self.eliminar_btn = wx.Button(self, label="Eliminar Usuario")

        botones_sizer.Add(self.agregar_btn, 0, wx.ALL | wx.EXPAND, 5)
        botones_sizer.Add(self.editar_btn, 0, wx.ALL | wx.EXPAND, 5)
        botones_sizer.Add(self.eliminar_btn, 0, wx.ALL | wx.EXPAND, 5)
        content_sizer.Add(botones_sizer, 0, wx.ALL, 10)

        main_sizer.Add(content_sizer, 1, wx.EXPAND | wx.ALL, 10)

        self.SetSizerAndFit(main_sizer)

        # Enlazar eventos a los botones
        self.agregar_btn.Bind(wx.EVT_BUTTON, self.on_agregar_usuario)
        self.editar_btn.Bind(wx.EVT_BUTTON, self.on_editar_usuario)
        self.eliminar_btn.Bind(wx.EVT_BUTTON, self.on_eliminar_usuario)

        # Cargar la lista de usuarios al iniciar
        self.cargar_usuarios()

    def cargar_usuarios(self):
        self.lista_usuarios.DeleteAllItems()
        query = "SELECT id_usuario, nombre_usuario, rol, email FROM Usuarios"
        usuarios = ejecutar_consulta(query)
        if usuarios:
            for usuario in usuarios:
                self.lista_usuarios.Append((str(usuario[0]), usuario[1], usuario[2], usuario[3]))

    def on_agregar_usuario(self, event):
        dlg = AgregarEditarUsuarioDialog(self, title="Agregar Nuevo Usuario")
        if dlg.ShowModal() == wx.ID_OK:
            nombre_usuario, contraseña, rol, email = dlg.get_datos()
            contrasena_hash = hashear_contrasena(contraseña)
            query = "INSERT INTO Usuarios (nombre_usuario, contrasena_hash, rol, email) VALUES (?, ?, ?, ?)"
            parametros = (nombre_usuario, contrasena_hash, rol, email)
            ejecutar_consulta(query, parametros)
            self.cargar_usuarios()
        dlg.Destroy()

    def on_editar_usuario(self, event):
        seleccionado = self.lista_usuarios.GetFirstSelected()
        if seleccionado != -1:
            id_usuario = self.lista_usuarios.GetItem(seleccionado, 0).GetText()
            nombre_usuario_actual = self.lista_usuarios.GetItem(seleccionado, 1).GetText()
            rol_actual = self.lista_usuarios.GetItem(seleccionado, 2).GetText()
            email_actual = self.lista_usuarios.GetItem(seleccionado, 3).GetText()

            dlg = AgregarEditarUsuarioDialog(self, title="Editar Usuario",
                                            usuario_inicial=nombre_usuario_actual,
                                            contraseña_inicial="", # No mostrar la contraseña actual por seguridad
                                            rol_inicial=rol_actual,
                                            email_inicial=email_actual,
                                            es_edicion=True)
            if dlg.ShowModal() == wx.ID_OK:
                nombre_usuario, contraseña, rol, email = dlg.get_datos()
                parametros = (nombre_usuario, rol, email, id_usuario)
                if contraseña:
                    contrasena_hash = hashear_contrasena(contraseña)
                    query = "UPDATE Usuarios SET nombre_usuario = ?, contrasena_hash = ?, rol = ?, email = ? WHERE id_usuario = ?"
                    parametros = (nombre_usuario, contrasena_hash, rol, email, id_usuario)
                else:
                    query = "UPDATE Usuarios SET nombre_usuario = ?, rol = ?, email = ? WHERE id_usuario = ?"

                ejecutar_consulta(query, parametros)
                self.cargar_usuarios()
            dlg.Destroy()
        else:
            wx.MessageBox("Seleccione un usuario para editar.", "Advertencia", wx.OK | wx.ICON_WARNING)

    def on_eliminar_usuario(self, event):
        seleccionado = self.lista_usuarios.GetFirstSelected()
        if seleccionado != -1:
            id_usuario = self.lista_usuarios.GetItem(seleccionado, 0).GetText()
            nombre_usuario = self.lista_usuarios.GetItem(seleccionado, 1).GetText()
            confirmacion = wx.MessageBox(f"¿Está seguro que desea eliminar el usuario '{nombre_usuario}'?",
                                            "Confirmar Eliminación", wx.YES_NO | wx.ICON_QUESTION)
            if confirmacion == wx.YES:
                query = "DELETE FROM Usuarios WHERE id_usuario = ?"
                parametros = (id_usuario,)
                ejecutar_consulta(query, parametros)
                self.cargar_usuarios()
        else:
            wx.MessageBox("Seleccione un usuario para eliminar.", "Advertencia", wx.OK | wx.ICON_WARNING)


import wx

class AgregarEditarUsuarioDialog(wx.Dialog):
    def __init__(self, parent, title, usuario_inicial="", contraseña_inicial="", rol_inicial="usuario", email_inicial="", es_edicion=False):
        super().__init__(parent, title=title)
        self.es_edicion = es_edicion

        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        label_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        text_ctrl_width = 250
        control_spacing = 10
        border_size = 15
        button_width = 100

        # --- Campo Usuario ---
        usuario_sizer = wx.BoxSizer(wx.HORIZONTAL)
        usuario_label = wx.StaticText(panel, label="Usuario:")
        usuario_label.SetFont(label_font)
        self.usuario_ctrl = wx.TextCtrl(panel, value=usuario_inicial, size=(text_ctrl_width, -1))
        usuario_sizer.Add(usuario_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        usuario_sizer.Add(self.usuario_ctrl, 1, wx.EXPAND | wx.LEFT, control_spacing)
        main_sizer.Add(usuario_sizer, 0, wx.EXPAND | wx.ALL, border_size)

        # --- Campo Contraseña ---
        contraseña_sizer = wx.BoxSizer(wx.HORIZONTAL)
        contraseña_label = wx.StaticText(panel, label="Contraseña:")
        contraseña_label.SetFont(label_font)
        self.contraseña_ctrl = wx.TextCtrl(panel, style=wx.TE_PASSWORD, value=contraseña_inicial, size=(text_ctrl_width, -1))
        contraseña_sizer.Add(contraseña_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        contraseña_sizer.Add(self.contraseña_ctrl, 1, wx.EXPAND | wx.LEFT, control_spacing)
        main_sizer.Add(contraseña_sizer, 0, wx.EXPAND | wx.ALL, border_size)
        if self.es_edicion:
            lbl_info_pass = wx.StaticText(panel, label="Dejar en blanco para no cambiar la contraseña.")
            lbl_info_pass.SetForegroundColour(wx.Colour(100, 100, 100))
            main_sizer.Add(lbl_info_pass, 0, wx.LEFT | wx.BOTTOM, border_size)

        # --- Campo Email ---
        email_sizer = wx.BoxSizer(wx.HORIZONTAL)
        email_label = wx.StaticText(panel, label="Email:")
        email_label.SetFont(label_font)
        self.email_ctrl = wx.TextCtrl(panel, value=email_inicial, size=(text_ctrl_width, -1))
        email_sizer.Add(email_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        email_sizer.Add(self.email_ctrl, 1, wx.EXPAND | wx.LEFT, control_spacing)
        main_sizer.Add(email_sizer, 0, wx.EXPAND | wx.ALL, border_size)

        # --- Campo Rol ---
        rol_sizer = wx.BoxSizer(wx.HORIZONTAL)
        rol_label = wx.StaticText(panel, label="Rol:")
        rol_label.SetFont(label_font)
        roles = ["admin", "usuario"]
        self.rol_ctrl = wx.ComboBox(panel, choices=roles, style=wx.CB_READONLY, value=rol_inicial, size=(text_ctrl_width, -1))
        rol_sizer.Add(rol_label, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        rol_sizer.Add(self.rol_ctrl, 1, wx.EXPAND | wx.LEFT, control_spacing)
        main_sizer.Add(rol_sizer, 0, wx.EXPAND | wx.ALL, border_size)

        # --- Botones de acción ---
        botones_sizer = wx.BoxSizer(wx.HORIZONTAL)
        guardar_btn = wx.Button(panel, label="Guardar", size=(button_width, -1))
        cancelar_btn = wx.Button(panel, label="Cancelar", size=(button_width, -1))
        botones_sizer.Add(guardar_btn, 0, wx.ALL, 5)
        botones_sizer.Add(cancelar_btn, 0, wx.ALL, 5)
        main_sizer.Add(botones_sizer, 0, wx.ALIGN_RIGHT | wx.ALL, border_size)

        panel.SetSizerAndFit(main_sizer)
        self.Fit()

        self.Bind(wx.EVT_BUTTON, self.on_guardar, guardar_btn)
        self.Bind(wx.EVT_BUTTON, self.on_cancelar, cancelar_btn)

        self.SetAffirmativeId(wx.ID_OK)
        self.SetEscapeId(wx.ID_CANCEL)

    def get_datos(self):
        return self.usuario_ctrl.GetValue(), self.contraseña_ctrl.GetValue(), self.rol_ctrl.GetValue(), self.email_ctrl.GetValue()

    def on_guardar(self, event):
        if not self.usuario_ctrl.GetValue() or not self.email_ctrl.GetValue():
            wx.MessageBox("El usuario y el email son obligatorios.", "Error", wx.OK | wx.ICON_ERROR)
            return
        if not self.es_edicion and not self.contraseña_ctrl.GetValue():
            wx.MessageBox("La contraseña es obligatoria para crear un nuevo usuario.", "Error", wx.OK | wx.ICON_ERROR)
            return
        self.EndModal(wx.ID_OK)

    def on_cancelar(self, event):
        self.EndModal(wx.ID_CANCEL)

if __name__ == '__main__':
    app = wx.App()
    frame = wx.Frame(None, title="Prueba Diálogo Nuevo Usuario")
    dlg = AgregarEditarUsuarioDialog(frame, title="Agregar Nuevo Usuario")
    dlg.ShowModal()
    dlg.Destroy()
    frame.Destroy()
    app.MainLoop()
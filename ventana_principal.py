import wx
from gestion_cliente import GestionClientes
from gestion_productos import GestionProductos
from facturacion import Facturacion
from gestion_pagos import GestionPagos
from gestion_usuario import GestionUsuarios
from basedatos import ejecutar_consulta, verificar_contrasena

class VentanaPrincipal_Brit(wx.Frame):
    def __init__(self, parent=None, title="Sistema de Gestión de Facturación", size=(800, 600)):
        print("VentanaPrincipal_Brit.__init__ llamado")
        super().__init__(parent, title=title, size=size)
        self.usuario_rol = None
        self.panel_login = None
        self.notebook_Brit = None
        self.cerrar_sesion_btn = None
        self.cerrando_ventana = False  # Bandera para saber si se cierra por la X
        self.cerrado_con_x = False  # Nueva bandera para saber si la ventana se cierra con la X
        self.panel_principal = wx.Panel(self)  # Crear el panel principal aquí
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)
        self.panel_principal.SetSizer(self.main_sizer)
        self.InitUI_Brit()
        self.Centre()
        self.SetMinSize((800, 600))
        print("Fin de __init__ de VentanaPrincipal_Brit")

    def InitUI_Brit(self):
        self.ShowLoginPanel()
        self.Bind(wx.EVT_CLOSE, self.OnCloseFrame)

    def OnCloseFrame(self, event):
        print("VentanaPrincipal_Brit.OnCloseFrame llamado")

        # Comprobamos si se está cerrando la ventana con la X
        self.cerrado_con_x = True

        # Si no hay usuario logueado y se cierra por la X, cerramos la ventana directamente
        if not self.usuario_rol:
            self.Destroy()  # Solo cerramos si no hay un usuario logueado
        else:
            dlg = wx.MessageDialog(self, "¿Estás seguro de que deseas salir de la aplicación?",
                                    "Confirmar salida", wx.YES_NO | wx.ICON_QUESTION)
            if dlg.ShowModal() == wx.ID_YES:
                self.Destroy()  # Solo destruir la ventana en caso de confirmación explícita
            else:
                event.Veto()  # Cancelar el cierre de la ventana si el usuario no quiere salir
            dlg.Destroy()
        print("Fin de OnCloseFrame")

    def OnCerrarSesion(self, event):
        print("VentanaPrincipal_Brit.OnCerrarSesion llamado")

        # Establecer la bandera para indicar que el usuario ha cerrado sesión
        self.cerrando_ventana = True

        # Ocultar el notebook (interfaz principal)
        if self.notebook_Brit:
            print("Ocultando notebook_Brit")
            self.notebook_Brit.Hide()

        # Ocultar el botón de cerrar sesión
        if self.cerrar_sesion_btn:
            print("Ocultando cerrar_sesion_btn")
            self.cerrar_sesion_btn.Hide()

        # Mostrar nuevamente el panel de login
        self.ShowLoginPanel()

        # Resetear el rol del usuario
        self.usuario_rol = None

        # Resetear el título de la ventana
        self.SetTitle("Sistema de Gestión de Facturación")

        # Asegurarse de que el panel principal se actualice
        self.panel_principal.Layout()

        # No destruir la ventana, solo ocultar las interfaces secundarias
        print("Fin de OnCerrarSesion")

    def ShowLoginPanel(self):
        # Si la ventana se está cerrando por la X, no mostramos el login
        if self.cerrado_con_x:
            print("La ventana se está cerrando por la X, no se muestra el login")
            self.cerrado_con_x = False  # Resetear el flag
            return

        print("VentanaPrincipal_Brit.ShowLoginPanel llamado")
        # Restante del código para mostrar el panel de login...

        # Ocultar otros widgets sin destruirlos
        if self.notebook_Brit:
            print("Ocultando notebook_Brit en ShowLoginPanel")
            self.notebook_Brit.Hide()
        if self.cerrar_sesion_btn:
            print("Ocultando cerrar_sesion_btn en ShowLoginPanel")
            self.cerrar_sesion_btn.Hide()

        # Crear el panel de login si no existe
        if not self.panel_login:
            print("Creando panel_login en ShowLoginPanel")
            self.panel_login = wx.Panel(self.panel_principal)
            login_sizer = wx.BoxSizer(wx.VERTICAL)

            usuario_label = wx.StaticText(self.panel_login, label="Usuario:")
            self.usuario_ctrl = wx.TextCtrl(self.panel_login)
            contrasena_label = wx.StaticText(self.panel_login, label="Contraseña:")
            self.contrasena_ctrl = wx.TextCtrl(self.panel_login, style=wx.TE_PASSWORD)
            login_btn = wx.Button(self.panel_login, label="Iniciar Sesión")

            login_sizer.Add(usuario_label, 0, wx.ALL | wx.EXPAND, 5)
            login_sizer.Add(self.usuario_ctrl, 0, wx.ALL | wx.EXPAND, 5)
            login_sizer.Add(contrasena_label, 0, wx.ALL | wx.EXPAND, 5)
            login_sizer.Add(self.contrasena_ctrl, 0, wx.ALL | wx.EXPAND, 5)
            login_sizer.Add(login_btn, 0, wx.ALL | wx.CENTER, 10)

            self.panel_login.SetSizerAndFit(login_sizer)
            self.main_sizer.Add(self.panel_login, 1, wx.EXPAND | wx.ALL, 10)
            login_btn.Bind(wx.EVT_BUTTON, self.OnLogin)
        else:
            print("Mostrando panel_login en ShowLoginPanel")
            self.panel_login.Show()

        self.panel_principal.Layout()
        self.Fit() # Asegurar que la ventana se ajuste al contenido
        print("Fin de ShowLoginPanel")

    def OnLogin(self, event):
        print("VentanaPrincipal_Brit.OnLogin llamado")
        usuario = self.usuario_ctrl.GetValue()
        contrasena = self.contrasena_ctrl.GetValue()

        self.usuario_ctrl.Disable()
        self.contrasena_ctrl.Disable()

        rol = self.ValidarCredenciales(usuario, contrasena)

        self.usuario_ctrl.Enable()
        self.contrasena_ctrl.Enable()

        if rol:
            self.usuario_rol = rol
            self.ShowMainInterface()
        else:
            wx.MessageBox("Credenciales incorrectas. Intente nuevamente.", "Error de Login", wx.ICON_ERROR)
            self.contrasena_ctrl.Clear()
            self.usuario_ctrl.SetFocus()

        print("Fin de OnLogin")

    def ValidarCredenciales(self, usuario, contrasena):
        try:
            query = "SELECT contrasena_hash, rol FROM Usuarios WHERE nombre_usuario = ?"
            parametros = (usuario,)
            resultado = ejecutar_consulta(query, parametros)
            if resultado:
                hash_almacenado = resultado[0][0]
                rol = resultado[0][1]
                # Verificar la contraseña ingresada con el hash almacenado
                if verificar_contrasena(contrasena, hash_almacenado):
                    return rol
        except Exception as e:
            wx.MessageBox(f"Error en la base de datos: {e}", "Error", wx.ICON_ERROR)
        return None

    def ShowMainInterface(self):
        print("VentanaPrincipal_Brit.ShowMainInterface llamado")

        # Ocultar el panel de login si está visible
        if self.panel_login and self.panel_login.IsShown():
            print("Ocultando panel_login en ShowMainInterface")
            self.panel_login.Hide()

        # Crear el notebook si no existe
        if not self.notebook_Brit:
            print("Creando notebook_Brit en ShowMainInterface")
            self.notebook_Brit = wx.Notebook(self.panel_principal)

            gestion_clientes_Brit = GestionClientes(self.notebook_Brit, self.usuario_rol)
            gestion_productos_Brit = GestionProductos(self.notebook_Brit, self.usuario_rol)
            facturacion_Brit = Facturacion(self.notebook_Brit, self.usuario_rol)
            gestion_pagos_Brit = GestionPagos(self.notebook_Brit, self.usuario_rol)

            self.notebook_Brit.AddPage(gestion_clientes_Brit, "Clientes")
            self.notebook_Brit.AddPage(gestion_productos_Brit, "Productos/Servicios")
            self.notebook_Brit.AddPage(facturacion_Brit, "Facturación")
            self.notebook_Brit.AddPage(gestion_pagos_Brit, "Pagos")

            if self.usuario_rol == 'admin':
                gestion_usuarios_Brit = GestionUsuarios(self.notebook_Brit)
                self.notebook_Brit.AddPage(gestion_usuarios_Brit, "Gestión de Usuarios")

            self.main_sizer.Add(self.notebook_Brit, 1, wx.EXPAND)
        else:
            print("Revelando notebook_Brit en ShowMainInterface")
            self.notebook_Brit.Show()

        if not self.cerrar_sesion_btn:
            self.cerrar_sesion_btn = wx.Button(self.panel_principal, label="Cerrar Sesión")
            self.cerrar_sesion_btn.Bind(wx.EVT_BUTTON, self.OnCerrarSesion)
            self.main_sizer.Add(self.cerrar_sesion_btn, 0, wx.ALL | wx.ALIGN_RIGHT, 10)
        else:
            print("Mostrando cerrar_sesion_btn en ShowMainInterface")
            self.cerrar_sesion_btn.Show()

        self.panel_principal.Layout()
        self.Fit()
        self.SetTitle(f"Sistema de Gestión de Facturación - Usuario: {self.usuario_rol}")

if __name__ == '__main__':
    app = wx.App()
    frame = VentanaPrincipal_Brit(None, title="Sistema de Gestión de Facturación")
    frame.Show()
    app.MainLoop()
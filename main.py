import wx
from login_dialog import DialogoLogin
from gestion_cliente import GestionClientes
from gestion_productos import GestionProductos
from facturacion import Facturacion
from gestion_pagos import GestionPagos
from gestion_usuario import GestionUsuarios
from basedatos import crear_tablas, ejecutar_consulta, verificar_contrasena

# Llama a la función para crear las tablas al inicio de la aplicación
crear_tablas()

class VentanaPrincipal_Brit(wx.Frame):
    def __init__(self, parent, usuario_rol):
        super().__init__(parent)
        self.usuario_rol = usuario_rol
        self.InitUI_Brit()

    def InitUI_Brit(self):
        panel_Brit = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        notebook_Brit = wx.Notebook(panel_Brit)

        self.gestion_clientes_Brit = GestionClientes(notebook_Brit, self.usuario_rol)
        self.gestion_productos_Brit = GestionProductos(notebook_Brit, self.usuario_rol)
        self.facturacion_Brit = Facturacion(notebook_Brit, self.usuario_rol)
        self.gestion_pagos_Brit = GestionPagos(notebook_Brit, self.usuario_rol)

        notebook_Brit.AddPage(self.gestion_clientes_Brit, "Clientes")
        notebook_Brit.AddPage(self.gestion_productos_Brit, "Productos/Servicios")
        notebook_Brit.AddPage(self.facturacion_Brit, "Facturación")
        notebook_Brit.AddPage(self.gestion_pagos_Brit, "Pagos")

        if self.usuario_rol == 'admin':
            self.gestion_usuarios_Brit = GestionUsuarios(notebook_Brit)
            notebook_Brit.AddPage(self.gestion_usuarios_Brit, "Gestión de Usuarios")

        main_sizer.Add(notebook_Brit, 1, wx.EXPAND)

        cerrar_sesion_btn = wx.Button(panel_Brit, label="Cerrar Sesión")
        cerrar_sesion_btn.Bind(wx.EVT_BUTTON, self.OnCerrarSesion)
        main_sizer.Add(cerrar_sesion_btn, 0, wx.ALL | wx.ALIGN_RIGHT, 10)

        panel_Brit.SetSizer(main_sizer)

        self.SetTitle("Sistema de Gestión de Facturación                                                                                                                                                                                                                          Gustavo Britez 5650485")
        self.SetSize((800, 600))
        self.SetSizeHints(800, 600, 800, 600)
        self.SetWindowStyle(wx.DEFAULT_FRAME_STYLE & ~(wx.RESIZE_BORDER | wx.MAXIMIZE_BOX))
        self.Centre()

        self.Bind(wx.EVT_CLOSE, self.OnCloseFrame)

    def OnCerrarSesion(self, event):
        self.Hide()
        wx.CallAfter(wx.GetApp().MostrarLogin)

    def OnCloseFrame(self, event):
        self.Hide()
        wx.CallAfter(wx.GetApp().MostrarLogin)

class App_Brit(wx.App):
    def OnInit(self):
        self.frame = None
        self.MostrarLogin()
        return True

    def MostrarLogin(self):
        login_dlg = DialogoLogin(None)
        login_dlg.SetSize((800, 600))
        login_dlg.Centre()
        result = login_dlg.ShowModal()
        if result == wx.ID_OK:
            usuario_rol = login_dlg.GetUsuarioRol()
            login_dlg.Destroy()

            self.frame = VentanaPrincipal_Brit(None, usuario_rol)
            self.SetTopWindow(self.frame)
            self.frame.Show()
        else:
            login_dlg.Destroy()
            self.ExitMainLoop()

    def OnExit(self):
        return 0

if __name__ == '__main__':
    app = App_Brit(False)
    app.MainLoop()
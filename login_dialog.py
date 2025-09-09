import wx
from basedatos import ejecutar_consulta, verificar_contrasena

class DialogoLogin(wx.Dialog):
    def __init__(self, parent):
        super().__init__(parent, title="Iniciar Sesión", size=(800, 600), style=wx.DEFAULT_DIALOG_STYLE & ~(wx.RESIZE_BORDER | wx.MAXIMIZE_BOX))

        # Sizer principal horizontal
        main_sizer = wx.BoxSizer(wx.HORIZONTAL)

        # --- Panel Izquierdo (Logo y Título - Color original) ---
        left_panel = wx.Panel(self, style=wx.BORDER_RAISED)
        left_panel.SetBackgroundColour(wx.Colour(184, 188, 148))#Color original
        left_sizer = wx.BoxSizer(wx.VERTICAL)

        # Intenta cargar una imagen
        try:
            img = wx.Image("imagenes/taco.png", wx.BITMAP_TYPE_PNG).Scale(400, 400)
            bmp = wx.StaticBitmap(left_panel, wx.ID_ANY, wx.Bitmap(img))
            left_sizer.Add(bmp, 0, wx.ALL | wx.CENTER, 20)
        except wx.wxAssertionError:
            lbl_logo = wx.StaticText(left_panel, label="Logo Aquí")
            font_logo = wx.Font(20, wx.SWISS, wx.NORMAL, wx.BOLD)
            lbl_logo.SetFont(font_logo)
            left_sizer.Add(lbl_logo, 0, wx.ALL | wx.CENTER, 20)

        # --- Borde negro fino alrededor del texto ---
        static_box = wx.StaticBox(left_panel, label="") # StaticBox sin etiqueta
        box_sizer = wx.StaticBoxSizer(static_box, wx.VERTICAL)

        lbl_titulo_app = wx.StaticText(left_panel, label="Super Gustaco")
        font_titulo_app = wx.Font(26, wx.SWISS, wx.NORMAL, wx.BOLD)
        lbl_titulo_app.SetFont(font_titulo_app)
        lbl_titulo_app.SetForegroundColour(wx.Colour(204, 132, 0))
        box_sizer.Add(lbl_titulo_app, 0, wx.ALL | wx.CENTER, 10)

        left_sizer.Add(box_sizer, 0, wx.ALL | wx.CENTER, 10) # Añadir el StaticBoxSizer al sizer principal izquierdo

        left_panel.SetSizerAndFit(left_sizer)
        main_sizer.Add(left_panel, 1, wx.EXPAND | wx.ALL, 10)

        # --- Panel Derecho (Campos de Login - Blanco con Fondo de Imagen) ---
        self.right_panel = wx.Panel(self)
        self.right_panel.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self.right_panel.Bind(wx.EVT_PAINT, self.on_paint_right_panel)
        self.imagen_fondo_derecha = None
        self.cargar_imagen_fondo_derecha(r"imagenes\vecteezy_abstract-aesthetic-shape-corner-border-with-hand-drawn-leaf_20027945.png")
        self.right_panel.SetBackgroundColour(wx.WHITE) # Fondo blanco para el panel derecho

        right_sizer = wx.BoxSizer(wx.VERTICAL)

        font_labels = wx.Font(wx.FontInfo(12).FaceName("Swiss").Weight(wx.FONTWEIGHT_BOLD).Underlined(False))
        font_inputs = wx.Font(wx.FontInfo(12))
        color_texto = wx.Colour(0, 0, 0) # Texto negro

        # Usuario con icono
        usuario_hbox = wx.BoxSizer(wx.HORIZONTAL)
        try:
            img_user = wx.Image("imagenes/avatar-de-usuario.png", wx.BITMAP_TYPE_PNG).Scale(24, 24)
            bmp_user = wx.StaticBitmap(self.right_panel, wx.ID_ANY, wx.Bitmap(img_user))
            usuario_hbox.Add(bmp_user, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        except wx.wxAssertionError:
            pass

        usuario_label = wx.StaticText(self.right_panel, label="Usuario:")
        usuario_label.SetFont(font_labels)
        usuario_label.SetForegroundColour(color_texto)
        self.usuario_ctrl = wx.TextCtrl(self.right_panel, style=wx.TE_PROCESS_ENTER)
        self.usuario_ctrl.SetFont(font_inputs)
        usuario_hbox.Add(usuario_label, 0, wx.LEFT | wx.ALIGN_CENTER_VERTICAL, 5)
        right_sizer.Add(usuario_hbox, 0, wx.ALL | wx.EXPAND, 20)
        right_sizer.Add(self.usuario_ctrl, 0, wx.LEFT | wx.RIGHT | wx.EXPAND, 20)

        # Contraseña con icono
        contrasena_hbox = wx.BoxSizer(wx.HORIZONTAL)
        try:
            img_lock = wx.Image("imagenes/contra.png", wx.BITMAP_TYPE_PNG).Scale(24, 24)
            bmp_lock = wx.StaticBitmap(self.right_panel, wx.ID_ANY, wx.Bitmap(img_lock))
            contrasena_hbox.Add(bmp_lock, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)
        except wx.wxAssertionError:
            pass

        contrasena_label = wx.StaticText(self.right_panel, label="Contraseña:")
        contrasena_label.SetFont(font_labels)
        contrasena_label.SetForegroundColour(color_texto)
        self.contrasena_ctrl = wx.TextCtrl(self.right_panel, style=wx.TE_PASSWORD | wx.TE_PROCESS_ENTER)
        self.contrasena_ctrl.SetFont(font_inputs)
        contrasena_hbox.Add(contrasena_label, 0, wx.LEFT | wx.ALIGN_CENTER_VERTICAL, 5)
        right_sizer.Add(contrasena_hbox, 0, wx.ALL | wx.EXPAND, 20)
        right_sizer.Add(self.contrasena_ctrl, 0, wx.LEFT | wx.RIGHT | wx.EXPAND | wx.BOTTOM, 20)

        login_btn = wx.Button(self.right_panel, label="Iniciar Sesión")
        login_btn.SetFont(wx.Font(12, wx.DEFAULT, wx.NORMAL, wx.BOLD))
        right_sizer.Add(login_btn, 0, wx.ALL | wx.CENTER, 20)

        self.right_panel.SetSizerAndFit(right_sizer)
        main_sizer.Add(self.right_panel, 1, wx.EXPAND | wx.ALL, 10)

        self.SetSizerAndFit(main_sizer)
        self.Centre()

        login_btn.Bind(wx.EVT_BUTTON, self.OnLogin)
        self.Bind(wx.EVT_TEXT_ENTER, self.OnLogin, self.usuario_ctrl)
        self.Bind(wx.EVT_TEXT_ENTER, self.OnLogin, self.contrasena_ctrl)

        self.usuario_valido = False
        self.usuario_rol = None

    def cargar_imagen_fondo_derecha(self, ruta_imagen):
        try:
            img = wx.Image(ruta_imagen, wx.BITMAP_TYPE_ANY)
            if img.IsOk():
                ancho_panel = int(self.GetClientSize().width / 2) # Convertir a entero
                alto_panel = int(self.GetClientSize().height)    # Convertir a entero
                img = img.Scale(ancho_panel, alto_panel, wx.IMAGE_QUALITY_HIGH)
                self.imagen_fondo_derecha = wx.Bitmap(img)
            else:
                wx.LogError(f"No se pudo cargar la imagen de fondo: {ruta_imagen}")
        except wx.PyAssertionError as e:
            wx.LogError(f"Error al cargar la imagen de fondo: {e}")
        except FileNotFoundError:
            wx.LogError(f"Archivo de fondo no encontrado: {ruta_imagen}")

    def on_paint_right_panel(self, event):
        dc = wx.PaintDC(self.right_panel)
        dc.SetBackground(wx.Brush(self.right_panel.GetBackgroundColour())) # Asegurar el color de fondo
        dc.Clear()
        if self.imagen_fondo_derecha:
            dc.DrawBitmap(self.imagen_fondo_derecha, 0, 0)

    def OnLogin(self, event):
        usuario = self.usuario_ctrl.GetValue()
        contrasena = self.contrasena_ctrl.GetValue()

        rol = self.ValidarCredenciales(usuario, contrasena)
        if rol:
            self.usuario_valido = True
            self.usuario_rol = rol
            self.EndModal(wx.ID_OK)
        else:
            wx.MessageBox("Credenciales incorrectas. Intente nuevamente.", "Error de Login", wx.ICON_ERROR)
            self.contrasena_ctrl.Clear()
            self.usuario_ctrl.SetFocus()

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

    def GetUsuarioRol(self):
        return self.usuario_rol
"""Görünüm: renkler, piksel yazı tipi ve piksel parçalar. Rengi değiştirmek için burası yeterli."""
import os
import tkinter as tk
from pathlib import Path
from tkinter import font, ttk

ZEMIN = "#FFE3E0"
YUZEY = "#FFF5F2"
DUGME = "#FFC4C4"
VURGU = "#FF9FA8"
ACIK = "#FFF0EE"
GOLGE = "#E58C97"
CIZGI = "#8C3F50"
YAZI = "#6E2A3B"
SOLUK = "#B98089"
HATA = "#B3123B"

_YAZI_DOSYASI = Path(__file__).with_name("piksel.ttf")
_YAZI_AILESI = "Pixelify Sans"


def windows_hazirla() -> None:
    """Pencere açılmadan önce: net görüntü ve yalnız bu programa özel yazı tipi."""
    if os.name != "nt":
        return
    import ctypes

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    ctypes.windll.gdi32.AddFontResourceExW(str(_YAZI_DOSYASI), 0x10, 0)


def uygula(pencere: tk.Tk) -> None:
    """Pencerenin ve listenin renklerini, yazı tipini ayarlar."""
    aile = _YAZI_AILESI if _YAZI_AILESI in font.families(pencere) else "Courier New"
    font.nametofont("TkDefaultFont").configure(family=aile, size=12)
    pencere.configure(bg=ZEMIN)
    _baslik_cubugunu_boya(pencere)

    stil = ttk.Style(pencere)
    stil.theme_use("clam")
    satir = font.nametofont("TkDefaultFont").metrics("linespace") + 10
    stil.configure("Treeview", font="TkDefaultFont", rowheight=satir, background=YUZEY,
                   fieldbackground=YUZEY, foreground=YAZI, borderwidth=0)
    stil.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    stil.map("Treeview", background=[("selected", DUGME)], foreground=[("selected", YAZI)])
    stil.configure("Treeview.Heading", font="TkDefaultFont", background=DUGME, foreground=YAZI,
                   relief="flat", borderwidth=0, padding=6)
    stil.map("Treeview.Heading", background=[("active", DUGME)])
    stil.configure("Vertical.TScrollbar", background=DUGME, troughcolor=ZEMIN, arrowcolor=CIZGI,
                   bordercolor=CIZGI, lightcolor=ACIK, darkcolor=GOLGE)
    stil.map("Vertical.TScrollbar", background=[("disabled", ZEMIN), ("active", VURGU)])


def birim(parca: tk.Misc) -> int:
    """Bir 'pikselin' ekran büyüklüğüne göre kalınlığı."""
    return max(2, round(parca.winfo_fpixels("1i") / 96 * 2))


def _baslik_cubugunu_boya(pencere: tk.Tk) -> None:
    """Windows 11'de üst çubuğu pembe yapar; eski sürümlerde etkisizdir."""
    if os.name != "nt":
        return
    import ctypes

    pencere.update_idletasks()
    cerceve = ctypes.windll.user32.GetParent(pencere.winfo_id())
    for ozellik, renk in ((35, DUGME), (36, YAZI), (34, CIZGI)):  # zemin, yazı, kenar
        r, g, b = renk[1:3], renk[3:5], renk[5:7]
        deger = ctypes.c_int(int(b + g + r, 16))
        ctypes.windll.dwmapi.DwmSetWindowAttribute(cerceve, ozellik, ctypes.byref(deger), 4)


class PikselDugme(tk.Canvas):
    """Köşeleri kesik, basınca içeri çöken düğme. Fareyle ve klavyeyle çalışır."""

    def __init__(self, ust, yazi, komut, ana=False):
        self._yazi, self._komut, self._ana = yazi, komut, ana
        self._acik = True
        self._uzerinde = self._basili = False
        yt = font.nametofont("TkDefaultFont")
        p = birim(ust)
        super().__init__(ust, bg=ZEMIN, highlightthickness=0, takefocus=1, cursor="hand2",
                         width=yt.measure(yazi) + p * (24 if ana else 14),
                         height=yt.metrics("linespace") + p * (10 if ana else 8))
        self.bind("<Configure>", lambda _: self._ciz())
        self.bind("<FocusIn>", lambda _: self._ciz())
        self.bind("<FocusOut>", lambda _: self._ciz())
        self.bind("<Enter>", lambda _: self._durum(uzerinde=True))
        self.bind("<Leave>", lambda _: self._durum(uzerinde=False, basili=False))
        self.bind("<ButtonPress-1>", lambda _: self._durum(basili=True))
        self.bind("<ButtonRelease-1>", lambda _: self._birak())
        self.bind("<space>", lambda _: self._calistir())
        self.bind("<Return>", lambda _: self._calistir())

    def etkin(self, acik: bool) -> None:
        self._acik = acik
        self.configure(cursor="hand2" if acik else "arrow", takefocus=int(acik))
        self._ciz()

    def _durum(self, uzerinde=None, basili=None):
        self._uzerinde = self._uzerinde if uzerinde is None else uzerinde
        self._basili = self._basili if basili is None else basili
        self._ciz()

    def _birak(self):
        basiliydi = self._basili
        self._durum(basili=False)
        if basiliydi:
            self._calistir()

    def _calistir(self):
        if self._acik:
            self._komut()

    def _ciz(self):
        self.delete("all")
        p, g, y = birim(self), self.winfo_width(), self.winfo_height()
        dolu = lambda x1, y1, x2, y2, renk: self.create_rectangle(x1, y1, x2, y2, fill=renk, width=0)
        cokuk = self._basili and self._acik
        cizgi = CIZGI if self._acik else SOLUK
        zemin = ZEMIN if not self._acik else VURGU if self._ana or self._uzerinde else DUGME
        dolu(p, 0, g - p, y, cizgi)          # köşesi kesik çerçeve
        dolu(0, p, g, y - p, cizgi)
        dolu(p, p, g - p, y - p, zemin)
        if self._acik:
            dolu(p, p, g - p, 2 * p, GOLGE if cokuk else ACIK)
            dolu(p, y - 2 * p, g - p, y - p, ACIK if cokuk else GOLGE)
        kay = p if cokuk else 0
        self.create_text(g // 2 + kay, y // 2 + kay, text=self._yazi, font="TkDefaultFont",
                         fill=YAZI if self._acik else SOLUK)
        if self.focus_get() is self and self._acik:
            self.create_rectangle(3 * p, 3 * p, g - 3 * p, y - 3 * p, outline=CIZGI, dash=(2, 2))


class PikselCubuk(tk.Canvas):
    """Blok blok dolan ilerleme çubuğu."""

    def __init__(self, ust):
        super().__init__(ust, bg=ZEMIN, highlightthickness=0, height=birim(ust) * 11)
        self._oran = 0.0
        self.bind("<Configure>", lambda _: self._ciz())

    def ayarla(self, oran: float) -> None:
        self._oran = oran
        self._ciz()

    def _ciz(self):
        self.delete("all")
        p, g, y = birim(self), self.winfo_width(), self.winfo_height()
        self.create_rectangle(0, 0, g, y, fill=CIZGI, width=0)
        self.create_rectangle(p, p, g - p, y - p, fill=YUZEY, width=0)
        adet = max(1, (g - 4 * p) // (6 * p))
        blok = (g - 3 * p) / adet
        for i in range(round(adet * self._oran)):
            x = 2 * p + i * blok
            self.create_rectangle(round(x), 2 * p, round(x + blok) - p, y - 2 * p, fill=VURGU, width=0)

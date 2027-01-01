"""Pencere. Ne yapılacağını bilir, dönüştürmenin nasıl yapıldığını bilmez."""
import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from typing import Callable

import tema
from donusturme import (WORD_UZANTILARI, Donusturucu, hata_metni, toplu_cevir, word_dosyalari)


class Pencere(tk.Frame):
    def __init__(self, kok: tk.Tk, motor_yap: Callable[[], Donusturucu]):
        super().__init__(kok, bg=tema.ZEMIN)
        self._kok, self._motor_yap = kok, motor_yap
        self._dosyalar: list[Path] = []
        self._hedef: Path | None = None
        self._olaylar: queue.Queue = queue.Queue()
        self._calisiyor = False
        self._sayac = {"tamam": 0, "hata": 0}
        self._dugmeler: list[tema.PikselDugme] = []
        self._b = tema.birim(kok)

        self.pack(fill="both", expand=True, padx=8 * self._b, pady=8 * self._b)
        self._ust_dugmeler()
        self._alt_bolum()
        self._liste_bolumu()
        kok.protocol("WM_DELETE_WINDOW", self._kapat)

    # --- yerleşim ---
    def _dugme(self, ust, yazi, komut, **ek):
        dugme = tema.PikselDugme(ust, yazi, komut, **ek)
        self._dugmeler.append(dugme)
        return dugme

    def _kutu(self, ust=None):
        return tk.Frame(ust or self, bg=tema.ZEMIN)

    def _etiket(self, ust, yazi=""):
        return tk.Label(ust, text=yazi, bg=tema.ZEMIN, fg=tema.YAZI, anchor="w", justify="left")

    def _ust_dugmeler(self):
        kutu = self._kutu()
        kutu.pack(fill="x")
        for yazi, komut in (("Dosya ekle", self._dosya_ekle), ("Klasör ekle", self._klasor_ekle),
                            ("Seçileni çıkar", self._cikar), ("Temizle", self._temizle)):
            self._dugme(kutu, yazi, komut).pack(side="left", padx=(0, 4 * self._b))

    def _alt_bolum(self):
        kutu = self._kutu()
        kutu.pack(side="bottom", fill="x")

        kayit = self._kutu(kutu)
        kayit.pack(fill="x")
        self._dugme(kayit, "Değiştir", self._hedef_sec).pack(side="right")
        self._hedef_yazi = self._etiket(kayit, "Kayıt yeri: Word dosyasının yanı")
        self._hedef_yazi.pack(side="left", fill="x", expand=True)

        self._cubuk = tema.PikselCubuk(kutu)
        self._cubuk.pack(fill="x", pady=5 * self._b)

        son = self._kutu(kutu)
        son.pack(fill="x")
        self._dugme(son, "PDF'e çevir", self._baslat, ana=True).pack(side="right")
        self._bilgi = self._etiket(son, "Başlamak için Word dosyası ekle.")
        self._bilgi.pack(side="left", fill="x", expand=True)
        self._bilgi.bind("<Configure>", lambda o: self._bilgi.config(wraplength=o.width - 8))

    def _liste_bolumu(self):
        cerceve = tk.Frame(self, bg=tema.CIZGI, padx=self._b, pady=self._b)
        cerceve.pack(fill="both", expand=True, pady=6 * self._b)
        self._liste = ttk.Treeview(cerceve, columns=("ad", "durum"), show="headings")
        for sutun, baslik in (("ad", "Dosya"), ("durum", "Durum")):
            self._liste.heading(sutun, text=baslik, anchor="w")
            self._liste.column(sutun, width=150 * self._b)
        self._liste.tag_configure("hata", foreground=tema.HATA)
        kaydir = ttk.Scrollbar(cerceve, command=self._liste.yview)
        self._liste.configure(yscrollcommand=kaydir.set)
        kaydir.pack(side="right", fill="y")
        self._liste.pack(side="left", fill="both", expand=True)
        self._liste.bind("<Delete>", lambda _: self._calisiyor or self._cikar())

    # --- liste ---
    def ekle(self, yollar):
        for yol in (Path(y).resolve() for y in yollar):
            if yol not in self._dosyalar:
                self._dosyalar.append(yol)
                self._liste.insert("", "end", iid=str(yol), values=(yol.name, "Bekliyor"))
        self._sayiyi_yaz()

    def _sayiyi_yaz(self):
        self._bilgi.config(text=f"{len(self._dosyalar)} dosya listede." if self._dosyalar
                           else "Başlamak için Word dosyası ekle.")

    def _dosya_ekle(self):
        desen = " ".join(f"*{u}" for u in sorted(WORD_UZANTILARI))
        self.ekle(filedialog.askopenfilenames(title="Word dosyası seç",
                                              filetypes=[("Word dosyaları", desen)]))

    def _klasor_ekle(self):
        klasor = filedialog.askdirectory(title="Word dosyalarının klasörü")
        if not klasor:
            return
        bulunan = word_dosyalari(Path(klasor))
        self.ekle(bulunan)
        if not bulunan:
            self._bilgi.config(text="Bu klasörde Word dosyası yok.")

    def _cikar(self):
        for iid in self._liste.selection():
            self._liste.delete(iid)
            self._dosyalar.remove(Path(iid))
        self._sayiyi_yaz()

    def _temizle(self):
        self._liste.delete(*self._liste.get_children())
        self._dosyalar.clear()
        self._cubuk.ayarla(0)
        self._sayiyi_yaz()

    def _hedef_sec(self):
        klasor = filedialog.askdirectory(title="PDF'ler nereye kaydedilsin?")
        self._hedef = Path(klasor) if klasor else None
        self._hedef_yazi.config(text=f"Kayıt yeri: {klasor or 'Word dosyasının yanı'}")

    # --- dönüştürme ---
    def _baslat(self):
        if not self._dosyalar:
            self._bilgi.config(text="Önce en az bir Word dosyası ekle.")
            return
        self._calisma_durumu(True)
        self._sayac = {"tamam": 0, "hata": 0}
        self._cubuk.ayarla(0)
        self._bilgi.config(text="Word açılıyor…")
        threading.Thread(target=self._arka_plan, args=(list(self._dosyalar), self._hedef),
                         daemon=True).start()
        self.after(100, self._olaylari_isle)

    def _arka_plan(self, dosyalar, hedef):
        """Ayrı iş parçacığı: pencereye dokunmaz, yalnız kuyruğa yazar."""
        sorun = ""
        try:
            toplu_cevir(self._motor_yap(), dosyalar, hedef, lambda *o: self._olaylar.put(o))
        except ImportError:
            sorun = "pywin32 kurulu değil. Komut satırında: py -m pip install pywin32"
        except Exception as hata:
            sorun = f"Word çalıştırılamadı: {hata_metni(hata)}"
        self._olaylar.put((None, "bitti", sorun))

    def _olaylari_isle(self):
        while not self._olaylar.empty():
            dosya, durum, metin = self._olaylar.get()
            if durum == "bitti":
                self._bitir(metin)
                return
            self._satiri_guncelle(dosya, durum, metin)
        self.after(100, self._olaylari_isle)

    def _satiri_guncelle(self, dosya, durum, metin):
        self._liste.item(str(dosya), values=(dosya.name, metin), tags=(durum,))
        self._liste.see(str(dosya))
        if durum in self._sayac:
            self._sayac[durum] += 1
        biten = sum(self._sayac.values())
        self._cubuk.ayarla(biten / len(self._dosyalar))
        self._bilgi.config(text=f"{biten} / {len(self._dosyalar)} tamamlandı")

    def _bitir(self, sorun):
        self._calisma_durumu(False)
        hata = f", {self._sayac['hata']} hata" if self._sayac["hata"] else ""
        self._bilgi.config(text=sorun or f"Bitti: {self._sayac['tamam']} PDF hazır{hata}.")

    def _calisma_durumu(self, calisiyor):
        self._calisiyor = calisiyor
        for dugme in self._dugmeler:
            dugme.etkin(not calisiyor)

    def _kapat(self):
        if self._calisiyor:
            self._bilgi.config(text="Çevirme sürüyor, bitince kapatabilirsin.")
        else:
            self._kok.destroy()

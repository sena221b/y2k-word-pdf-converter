"""Word -> PDF. Programı başlatır: parçaları seçer ve birbirine bağlar."""
import tkinter as tk

import tema
from arayuz import Pencere
from donusturme import WordDonusturucu


def main():
    tema.windows_hazirla()
    kok = tk.Tk()
    kok.title("Word'den PDF'e")
    tema.uygula(kok)
    b = tema.birim(kok)
    kok.geometry(f"{370 * b}x{250 * b}")
    kok.minsize(320 * b, 210 * b)
    Pencere(kok, WordDonusturucu)
    kok.mainloop()


if __name__ == "__main__":
    main()

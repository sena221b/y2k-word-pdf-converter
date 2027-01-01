"""Dönüştürme işleri. Arayüzden habersizdir; tek başına da kullanılabilir."""
from pathlib import Path
from typing import Callable, Iterable, Protocol

WORD_UZANTILARI = {".docx", ".doc", ".docm", ".rtf"}
Bildir = Callable[[Path, str, str], None]  # (dosya, durum, açıklama)


class Donusturucu(Protocol):
    """Arayüzün beklediği sözleşme. Başka bir motor yazmak için bunu sağlamak yeterli."""

    def __enter__(self) -> "Donusturucu": ...
    def __exit__(self, *hata) -> None: ...
    def cevir(self, kaynak: Path, hedef: Path) -> None: ...


class WordDonusturucu:
    """PDF'i bilgisayarda kurulu Word'e hazırlatır."""

    _PDF = 17
    _MAKROLARI_KAPAT = 3

    def __enter__(self):
        import pythoncom
        import win32com.client

        pythoncom.CoInitialize()
        try:
            # Ayrı bir Word açılır; o sırada açık olan belgelere dokunulmaz.
            self._word = win32com.client.DispatchEx("Word.Application")
            self._word.Visible = False
            self._word.DisplayAlerts = 0
            self._word.AutomationSecurity = self._MAKROLARI_KAPAT
        except Exception:
            pythoncom.CoUninitialize()
            raise
        return self

    def __exit__(self, *hata):
        import pythoncom

        try:
            self._word.Quit(0)
        finally:
            self._word = None
            pythoncom.CoUninitialize()

    def cevir(self, kaynak, hedef):
        # Sıra: ad, dönüşüm sorusu, salt okunur, son kullanılanlar, parola.
        # Uydurma parola, parolalı dosyada Word'ün pencere açıp beklemesini önler.
        belge = self._word.Documents.Open(str(kaynak), False, True, False, "?")
        try:
            belge.ExportAsFixedFormat(str(hedef), self._PDF)
        finally:
            belge.Close(0)


def word_dosyalari(klasor: Path) -> list[Path]:
    """Klasördeki Word dosyaları; Word'ün '~$' ile başlayan geçici dosyaları hariç."""
    return sorted(
        p for p in Path(klasor).iterdir()
        if p.is_file() and p.suffix.lower() in WORD_UZANTILARI and not p.name.startswith("~$")
    )


def bos_hedef(kaynak: Path, klasor: Path | None = None) -> Path:
    """Var olan PDF'in üstüne yazmayan yol: ad.pdf, ad (1).pdf, ad (2).pdf…"""
    klasor = klasor or kaynak.parent
    hedef, sira = klasor / f"{kaynak.stem}.pdf", 1
    while hedef.exists():
        hedef = klasor / f"{kaynak.stem} ({sira}).pdf"
        sira += 1
    return hedef


def toplu_cevir(motor: Donusturucu, dosyalar: Iterable[Path],
                klasor: Path | None, bildir: Bildir) -> None:
    """Dosyaları sırayla çevirir. Bir dosyadaki hata diğerlerini durdurmaz."""
    with motor:
        for kaynak in dosyalar:
            bildir(kaynak, "suruyor", "Çevriliyor…")
            try:
                hedef = bos_hedef(kaynak, klasor)
                motor.cevir(kaynak, hedef)
                bildir(kaynak, "tamam", f"Hazır: {hedef.name}")
            except Exception as hata:
                bildir(kaynak, "hata", f"Hata: {hata_metni(hata)}")


def hata_metni(hata: Exception) -> str:
    """Word'ün uzun hata bilgisinden okunabilir kısmı alır."""
    bilgi = getattr(hata, "excepinfo", None)
    metin = bilgi[2] if bilgi and len(bilgi) > 2 and bilgi[2] else hata
    return " ".join(str(metin).split())

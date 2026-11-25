"""
Veri akış izleyici: def/c-use/p-use noktalarını ast ile çıkarır, senaryoları
sys.settrace ile çalıştırıp kritik değişkenlerin yaşam döngüsünü satır satır yazdırır
ve UR / DU / DD anomalilerini işaretler.

Kullanım: python veri_akis_izleme.py [dosya.py]
"""

import ast
import io
import sys
from collections import defaultdict

KRITIK = ("name", "grade", "student_grades")
GIRIS_FONKSIYONLARI = {"input", "read_int"}

SENARYOLAR = [
    ("S1 - Uçtan uca normal akış (Ali, 90 girişten ekrana)", "1\nAli\n90\n4\n9\n"),
    ("S2 - A1 (UR): grade tanımlanmadan kullanılır", "3\nAli\n9\n"),
    ("S3 - A1 (bayat değer) ve A2 (DU)", "1\nAli\n90\n3\nVeli\n9\n"),
    ("S4 - A5 (DD): aynı isimle tekrar ekleme", "1\nAli\n90\n1\nAli\n70\n4\n9\n"),
    ("S5 - A3: boş sözlükte ortalama", "8\n9\n"),
    ("S6 - A6 (DU, yol düzeyi): olmayan öğrenciyi güncelleme", "2\nVeli\n80\n9\n"),
]


class DefUseCikarici(ast.NodeVisitor):
    """Kritik değişkenlerin def / c-use / p-use satırlarını çıkarır."""

    def __init__(self):
        self.olaylar = defaultdict(list)
        self.parametreler = {}
        self.cikislar = set()
        self.for_govdeleri = {}
        self.ozet = defaultdict(lambda: defaultdict(list))
        self._fonk = "<modül>"
        self._kosul = 0
        self._iter = False

    def _ekle(self, satir, olay, ad):
        if ad not in KRITIK:
            return
        kayit = (olay, ad, self._iter)
        if kayit not in self.olaylar[satir]:
            self.olaylar[satir].append(kayit)
        tur = "def" if olay.startswith("def") else olay
        if satir not in self.ozet[(self._fonk, ad)][tur]:
            self.ozet[(self._fonk, ad)][tur].append(satir)

    def visit_FunctionDef(self, node):
        onceki, self._fonk = self._fonk, node.name
        adlar = [a.arg for a in node.args.args]
        self.parametreler[node.name] = (node.lineno, adlar)
        for ad in adlar:
            if ad in KRITIK:
                self.ozet[(node.name, ad)]["def"].append(node.lineno)
        for ifade in node.body:
            self.visit(ifade)
        self._fonk = onceki

    def _kosullu(self, node):
        self._kosul += 1
        self.visit(node.test)
        self._kosul -= 1
        for ifade in node.body + node.orelse:
            self.visit(ifade)

    visit_If = _kosullu
    visit_While = _kosullu

    def _hedef(self, hedef, satir, olay):
        if isinstance(hedef, ast.Name):
            self._ekle(satir, olay, hedef.id)
        elif isinstance(hedef, (ast.Tuple, ast.List)):
            for eleman in hedef.elts:
                self._hedef(eleman, satir, olay)
        elif isinstance(hedef, ast.Subscript) and isinstance(hedef.value, ast.Name):
            self._ekle(satir, olay, hedef.value.id)
            self.visit(hedef.slice)

    def visit_Assign(self, node):
        girdi = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                    and n.func.id in GIRIS_FONKSIYONLARI for n in ast.walk(node.value))
        self.visit(node.value)
        for hedef in node.targets:
            self._hedef(hedef, node.lineno, "def (giriş)" if girdi else "def")

    def visit_Delete(self, node):
        for hedef in node.targets:
            self._hedef(hedef, node.lineno, "def (silme)")

    def visit_For(self, node):
        self._iter = True
        self.visit(node.iter)
        self._iter = False
        self._hedef(node.target, node.lineno, "def")
        self.for_govdeleri[node.lineno] = (node.body[0].lineno, node.body[-1].end_lineno)
        for ifade in node.body + node.orelse:
            self.visit(ifade)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self._ekle(node.lineno, "p-use" if self._kosul else "c-use", node.id)

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id == "print":
            if any(isinstance(n, ast.Name) for a in node.args for n in ast.walk(a)):
                self.cikislar.add(node.lineno)
        self.generic_visit(node)


def _kisalt(deger, uzunluk=34):
    metin = repr(deger)
    return metin if len(metin) <= uzunluk else metin[:uzunluk - 3] + "..."


def izle(dosya, kaynak, analiz, girdi):
    """Programı girdiyle çalıştırır, kritik değişkenlerin olaylarını döndürür."""
    kayitlar = []
    cikti = io.StringIO()
    bekleyen = []
    bekleyen_cikis = []
    kullanilmamis = defaultdict(set)
    sozluk_kullanilmamis = set()
    son_satir = {}
    hata = []

    def deger(frame, ad):
        if ad in frame.f_locals:
            return frame.f_locals[ad], True
        if ad in frame.f_globals:
            return frame.f_globals[ad], True
        return None, False

    def ekle(satir, fonk, olay, ad, metin, uyari=""):
        kayitlar.append((satir, fonk, olay, ad, metin, uyari))

    def tanim_kaydet(frame, satir, fonk, ad, olay, onceki):
        val, var = deger(frame, ad)
        uyari = ""
        if ad == "student_grades":
            if olay != "def (silme)" and onceki is not None and var:
                for anahtar in val:
                    if anahtar in onceki and anahtar in sozluk_kullanilmamis \
                            and onceki[anahtar] != val[anahtar]:
                        uyari = (f"DD: {anahtar!r} anahtarının önceki değeri "
                                 f"({onceki[anahtar]!r}) hiç kullanılmadan yeniden tanımlandı")
                yeni = [k for k in val if k not in onceki or onceki[k] != val[k]]
                sozluk_kullanilmamis.update(yeni)
        else:
            if ad in kullanilmamis[id(frame)]:
                uyari = f"DD: {ad} önceki değeri kullanılmadan yeniden tanımlandı"
            kullanilmamis[id(frame)].add(ad)
        ekle(satir, fonk, olay, ad, _kisalt(val) if var else "<tanımsız>", uyari)

    def cozumle(frame, olay, satir):
        for kayit in list(bekleyen):
            f, s, fonk, ad, ol, onceki = kayit
            if f is not frame:
                continue
            bekleyen.remove(kayit)
            if olay == "exception":
                continue
            govde = analiz.for_govdeleri.get(s)
            if govde and not (olay == "line" and govde[0] <= satir <= govde[1]):
                continue
            tanim_kaydet(f, s, fonk, ad, ol, onceki)
        for kayit in list(bekleyen_cikis):
            if kayit[0] is frame or olay in ("call", "return"):
                bekleyen_cikis.remove(kayit)
                yazilan = cikti.getvalue()[kayit[3]:].strip()
                ekle(kayit[1], kayit[2], "çıkış (print)", "", _kisalt(yazilan, 40))

    def izleyici(frame, olay, arg):
        if frame.f_code.co_filename != dosya:
            return None
        satir = frame.f_lineno
        fonk = frame.f_code.co_name.replace("<module>", "<modül>")
        cozumle(frame, olay, satir)

        if olay == "call" and fonk in analiz.parametreler:
            p_satir, adlar = analiz.parametreler[fonk]
            for ad in adlar:
                if ad in KRITIK:
                    val, _ = deger(frame, ad)
                    ekle(p_satir, fonk, "def (param)", ad, _kisalt(val))
                    kullanilmamis[id(frame)].add(ad)

        elif olay == "line":
            govde = None
            for s, aralik in analiz.for_govdeleri.items():
                if s == satir:
                    govde = aralik
            tekrar = govde is not None and govde[0] <= son_satir.get(id(frame), -1) <= govde[1]
            for ol, ad, iter_mi in analiz.olaylar.get(satir, []):
                if ol.startswith("def"):
                    onceki = None
                    if ad == "student_grades" and "student_grades" in frame.f_globals:
                        onceki = dict(frame.f_globals["student_grades"])
                    bekleyen.append((frame, satir, fonk, ad, ol, onceki))
                    continue
                if iter_mi and tekrar:
                    continue
                val, var = deger(frame, ad)
                uyari = "" if var else "UR: değer atanmadan kullanılıyor"
                ekle(satir, fonk, ol, ad, _kisalt(val) if var else "<tanımsız>", uyari)
                kullanilmamis[id(frame)].discard(ad)
                if ad == "student_grades":
                    sozluk_kullanilmamis.clear()
            if satir in analiz.cikislar:
                bekleyen_cikis.append((frame, satir, fonk, len(cikti.getvalue())))
            son_satir[id(frame)] = satir

        elif olay == "return":
            yereller = [ad for ad in KRITIK if ad in frame.f_locals and fonk != "<modül>"]
            if yereller:
                ekle(satir, fonk, "return", ", ".join(yereller), "yerel değişkenler yok olur")
            for ad in sorted(kullanilmamis.pop(id(frame), set())):
                if ad in yereller:
                    ekle(satir, fonk, "return", ad, "",
                         f"DU: {ad} tanımlandı ama hiç kullanılmadan yok oldu")
            if fonk == "<modül>":
                neden = "hata ile sonlandı, " if hata else ""
                ekle(satir, fonk, "program biter", "student_grades",
                     f"{neden}global değişken yok olur")

        elif olay == "exception" and not hata:
            tur, deger_, _ = arg
            hata.append(f"{tur.__name__}: {deger_}")
            ekle(satir, fonk, "HATA", "", "", f"{tur.__name__}: {deger_}")
        return izleyici

    eski_stdin, eski_stdout = sys.stdin, sys.stdout
    sys.stdin, sys.stdout = io.StringIO(girdi), cikti
    sys.settrace(izleyici)
    try:
        exec(compile(kaynak, dosya, "exec"), {"__name__": "__main__"})
    except Exception:  # pylint: disable=broad-exception-caught
        pass
    finally:
        sys.settrace(None)
        sys.stdin, sys.stdout = eski_stdin, eski_stdout
    return kayitlar


def ozet_yazdir(analiz):
    print("STATİK DEF-USE TABLOSU (ast ile otomatik çıkarıldı)")
    print(f"{'Fonksiyon':<22}{'Değişken':<16}{'def':<18}{'c-use':<22}p-use")
    for (fonk, ad), olaylar in sorted(analiz.ozet.items(), key=lambda x: min(
            s for v in x[1].values() for s in v)):
        sutun = lambda tur: ", ".join(map(str, sorted(olaylar.get(tur, [])))) or "-"
        print(f"{fonk:<22}{ad:<16}{sutun('def'):<18}{sutun('c-use'):<22}{sutun('p-use')}")


def senaryo_yazdir(baslik, girdi, kayitlar):
    print("\n" + "=" * 100)
    print(baslik)
    print("Girdi: " + " → ".join(girdi.strip().split("\n")))
    print("-" * 100)
    print(f"{'Satır':>5}  {'Fonksiyon':<21}{'Olay':<15}{'Değişken':<16}Değer")
    for satir, fonk, olay, ad, metin, uyari in kayitlar:
        print(f"{satir:>5}  {fonk:<21}{olay:<15}{ad:<16}{metin}")
        if uyari:
            print(f"{'':>7}{'⚠ ' + uyari}")


def main():
    dosya = sys.argv[1] if len(sys.argv) > 1 else "Student_Grade_Management_System.py"
    with open(dosya, encoding="utf-8") as f:
        kaynak = f.read()
    analiz = DefUseCikarici()
    analiz.visit(ast.parse(kaynak))
    print(f"İncelenen dosya: {dosya}\n")
    ozet_yazdir(analiz)
    for baslik, girdi in SENARYOLAR:
        senaryo_yazdir(baslik, girdi, izle(dosya, kaynak, analiz, girdi))


if __name__ == "__main__":
    main()

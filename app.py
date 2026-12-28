"""Diario di bordo sfogliabile.
Online / in locale:  streamlit run app.py
File HTML offline:   python app.py
"""
import base64, io, json, re, sys, webbrowser
from pathlib import Path
from PIL import Image, ImageOps

BASE = Path(__file__).parent
IMMAGINI = {".jpg", ".jpeg", ".png"}
PAGINA = re.compile(r"^(\d+)([sd])$", re.I)
ALLEGATO = re.compile(r"^(\d+)([sd])_(POL|PIT|IMM|DOC)_(\d+)(?:_(.+))?$", re.I)


def data_uri(img, lato_max=1600):
    img = ImageOps.exif_transpose(img)  # raddrizza le foto del telefono
    img.thumbnail((lato_max, lato_max))
    if img.mode != "RGB":
        rgba = img.convert("RGBA")
        img = Image.new("RGB", rgba.size, "white")
        img.paste(rgba, mask=rgba)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def immagini_di(file):
    if file.suffix.lower() in IMMAGINI:
        with Image.open(file) as img:
            return [data_uri(img)]
    if file.suffix.lower() == ".pdf":
        import pymupdf
        with pymupdf.open(file) as pdf:
            return [data_uri(Image.open(io.BytesIO(p.get_pixmap(dpi=130).tobytes("png")))) for p in pdf]
    return []


def leggi_diario():
    pagine, scartati = {}, []
    for cartella in ("pages", "sources"):
        (BASE / cartella).mkdir(exist_ok=True)

    def pagina(numero):
        return pagine.setdefault(int(numero), {"s": None, "d": None, "extra": []})

    retro = "RETRO"  # retro disegnato, salvo che esista pages/retro.(pdf|jpg|png)
    for f in sorted((BASE / "pages").iterdir()):
        m = PAGINA.match(f.stem)
        if m and f.suffix.lower() in IMMAGINI | {".pdf"}:
            pagina(m[1])[m[2].lower()] = immagini_di(f)[0]
        elif f.stem.lower() == "retro" and f.suffix.lower() in IMMAGINI | {".pdf"}:
            retro = immagini_di(f)[0]
        elif not f.name.startswith("."):
            scartati.append(f"pages/{f.name}")

    for f in sorted((BASE / "sources").iterdir()):
        m = ALLEGATO.match(f.stem)
        voce = None
        if m:
            numero, lato, tipo, n, titolo = m.groups()
            tipo = tipo.upper()
            voce = {"id": f.name, "lato": lato.lower(), "tipo": tipo,
                    "titolo": (titolo or "").replace("-", " ")}
            if f.suffix.lower() == ".txt" and tipo == "PIT":
                voce["testo"] = f.read_text(encoding="utf-8-sig")
            else:
                voce["img"] = immagini_di(f)
                if not voce["img"]:
                    voce = None
        if voce:
            pagina(numero)["extra"].append(voce)
        elif not f.name.startswith("."):
            scartati.append(f"sources/{f.name}")

    libro = [dict(pagine[k], numero=k) for k in sorted(pagine)]
    if libro:  # ultima schermata: il libro chiuso
        libro.append({"numero": -1, "retro": True, "s": retro, "d": None, "extra": []})
    return libro, scartati


def leggi_materiali():
    cartella, voci = BASE / "materiali_didattici", []
    cartella.mkdir(exist_ok=True)
    for f in sorted(cartella.iterdir()):
        if f.name.startswith(".") or not f.is_file():
            continue
        voce = {"nome": f.name, "tipo": f.suffix[1:].upper() or "FILE"}
        if f.suffix.lower() == ".txt":
            voce["testo"] = f.read_text(encoding="utf-8-sig", errors="replace")
        elif f.suffix.lower() in IMMAGINI | {".pdf"}:
            voce["img"] = immagini_di(f)
        else:  # Word, PowerPoint, ecc.: si possono scaricare
            voce["file"] = "data:application/octet-stream;base64," + base64.b64encode(f.read_bytes()).decode()
        voci.append(voce)
    return voci


def crea_html(pagine):
    dati = json.dumps(pagine).replace("<", "\\u003c")
    modello = (BASE / "template.html").read_text(encoding="utf-8")
    cornice = next((f for f in (BASE / "scrivania").glob("cornice.*") if f.suffix.lower() in IMMAGINI), None)
    foto = immagini_di(cornice)[0] if cornice else ""   # foto facoltativa per la cornice
    materiali = json.dumps(leggi_materiali()).replace("<", "\\u003c")
    return modello.replace("__CORNICE__", foto).replace("__MATERIALI__", materiali).replace("__DATI__", dati)


def in_streamlit():
    try:
        from streamlit.runtime import exists
        return exists()
    except ImportError:
        return False


if in_streamlit():
    import streamlit as st
    st.set_page_config(page_title="Diario di bordo", layout="wide")
    pagine, scartati = leggi_diario()
    if scartati:
        st.warning("File ignorati (controlla il nome): " + ", ".join(scartati))
    if pagine:
        st.iframe(crea_html(pagine), height=820)
    else:
        st.info("Aggiungi le scansioni nella cartella pages (01s.jpg, 01d.jpg...).")
elif __name__ == "__main__":
    pagine, scartati = leggi_diario()
    for nome in scartati:
        print("Ignorato (controlla il nome):", nome)
    if not pagine:
        sys.exit("Nessuna pagina: aggiungi 01s.jpg, 01d.jpg... nella cartella pages.")
    uscita = BASE / "diario.html"
    uscita.write_text(crea_html(pagine), encoding="utf-8")
    print("Creato:", uscita)
    if "--no-open" not in sys.argv:
        webbrowser.open(uscita.resolve().as_uri())

# Gera TODOS os ícones do "Command Acesso Remoto" a partir da logo própria (15/11/2026).
# Uso: python3 gerar_icones_v2.py <pasta-marca> <raiz-do-fork|-->
import os, sys, base64, io
import cairosvg
from PIL import Image, ImageDraw

MARCA = sys.argv[1]
ROOT = sys.argv[2] if len(sys.argv) > 2 else None
B = 2048


def render(svg):
    png = cairosvg.svg2png(url=os.path.join(MARCA, svg), output_width=B, output_height=B)
    return Image.open(io.BytesIO(png)).convert("RGBA")


FULL = render("command-acesso-remoto.svg")             # quadrado cheio
SIMB = render("command-acesso-remoto-simbolo.svg")     # símbolo sobre transparente

_txt = open(os.path.join(MARCA, "command-acesso-remoto.svg"), encoding="utf-8").read()
_txt = _txt[:_txt.index("<!-- sinal")] + "</svg>\n"   # só o gradiente de fundo
FUNDO = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=_txt.encode(), output_width=B, output_height=B))).convert("RGBA")


def quadrado(n):
    return FULL.resize((n, n), Image.LANCZOS).convert("RGB")


def mascara(img, forma, raio=0.22):
    m = Image.new("L", (B, B), 0)
    d = ImageDraw.Draw(m)
    if forma == "red":
        d.ellipse([0, 0, B - 1, B - 1], fill=255)
    else:
        d.rounded_rectangle([0, 0, B - 1, B - 1], int(B * raio), fill=255)
    out = img.copy()
    out.putalpha(m)
    return out


def arredondado(n, raio=0.22):
    return mascara(FULL, "arr", raio).resize((n, n), Image.LANCZOS)


def redondo(n):
    # símbolo menor dentro do círculo para não cortar os arcos
    peq = SIMB.resize((int(B * 0.80), int(B * 0.80)), Image.LANCZOS)
    img2 = FUNDO.copy()
    img2.alpha_composite(peq, ((B - peq.size[0]) // 2, (B - peq.size[1]) // 2))
    return mascara(img2, "red").resize((n, n), Image.LANCZOS)


def primeiro_plano(n):
    # 108dp com zona segura de 66dp: símbolo ocupando ~60%
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    s = SIMB.resize((int(n * 0.62), int(n * 0.62)), Image.LANCZOS)
    img.alpha_composite(s, ((n - s.size[0]) // 2, (n - s.size[1]) // 2))
    return img


def silhueta(n):
    a = SIMB.split()[3].point(lambda v: 255 if v > 100 else 0)
    w = Image.new("RGBA", (B, B), (255, 255, 255, 0))
    w.putalpha(a)
    return w.resize((n, n), Image.LANCZOS)


def salvar(img, *partes, base=None):
    p = os.path.join(base or ROOT, *partes)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    print("ok", p)


def salvar_ico(*partes, base=None):
    p = os.path.join(base or ROOT, *partes)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    arredondado(256).save(p, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("ok", p)


# ---------- pacote da marca (~/marca-acesso-remoto) ----------
salvar(quadrado(1024), "ios-appstore-1024.png", base=MARCA)
salvar(arredondado(512), "icone-arredondado-512.png", base=MARCA)
salvar(SIMB.resize((1024, 1024), Image.LANCZOS), "simbolo-transparente-1024.png", base=MARCA)
salvar_ico("windows-icon.ico", base=MARCA)
for n in (16, 32, 48, 64, 128, 180, 192, 256, 512):
    salvar(arredondado(n), "png", f"icone-{n}.png", base=MARCA)

if not ROOT:
    sys.exit(0)

# ---------- Windows / desktop ----------
salvar_ico("res", "icon.ico")
salvar_ico("res", "tray-icon.ico")
salvar_ico("flutter", "windows", "runner", "resources", "app_icon.ico")
for n, nome in [(32, "32x32.png"), (64, "64x64.png"), (128, "128x128.png"), (256, "128x128@2x.png"), (512, "icon.png")]:
    salvar(arredondado(n), "res", nome)
salvar(arredondado(512), "res", "mac-icon.png")

# ---------- logo dentro do app (Flutter) ----------
salvar(arredondado(256), "flutter", "assets", "icon.png")
buf = io.BytesIO(); arredondado(128).save(buf, "PNG")
b64 = base64.b64encode(buf.getvalue()).decode()
with open(os.path.join(ROOT, "flutter/assets/icon.svg"), "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 128 128">'
            f'<image width="128" height="128" xlink:href="data:image/png;base64,{b64}"/></svg>\n')
print("ok flutter/assets/icon.svg")

# ---------- Android ----------
dens = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for d, f in dens.items():
    pasta = ("flutter", "android", "app", "src", "main", "res", "mipmap-" + d)
    salvar(arredondado(int(48 * f), raio=0.18), *pasta, "ic_launcher.png")
    salvar(redondo(int(48 * f)), *pasta, "ic_launcher_round.png")
    salvar(primeiro_plano(int(108 * f)), *pasta, "ic_launcher_foreground.png")
    salvar(silhueta(int(24 * f)), *pasta, "ic_stat_logo.png")
p = os.path.join(ROOT, "flutter/android/app/src/main/res/values/ic_launcher_background.xml")
s = open(p).read()
assert "#0B3A9C" in s
open(p, "w").write(s.replace("#0B3A9C", "#0A7F86"))
print("ok", p)

# ---------- iOS (sem transparência) ----------
ios = ("flutter", "ios", "Runner", "Assets.xcassets", "AppIcon.appiconset")
pasta_ios = os.path.join(ROOT, *ios)
for arq in sorted(os.listdir(pasta_ios)):
    if not arq.endswith(".png"):
        continue
    base = arq[len("Icon-App-"):-len(".png")]
    tam, mult = base.split("@")
    lado = float(tam.split("x")[0]) * int(mult.rstrip("x"))
    salvar(quadrado(int(round(lado))), *ios, arq)

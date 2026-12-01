#!/usr/bin/env python3
"""
Gera o logo do ConectAí e todos os ícones do app a partir de um único desenho em SVG.

O logo são dois anéis entrelaçados: o anel dourado é o objeto coletado em realidade
aumentada, e o entrelaçamento representa a conexão entre os jogadores e com o campus.

Uso (na raiz do app):  python3 scripts/gerar-logo.py
Requer: rsvg-convert (librsvg) e a fonte Montserrat (só para a splash).
Saída:  assets/icon.png, assets/android-icon-*.png, assets/splash-icon.png,
        assets/favicon.png e os SVGs-fonte em assets/logo/.
"""
import math
import pathlib
import subprocess

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
FONTES = ASSETS / "logo"

AZUL_ESCURO = "#1B2B5E"
AZUL_CLARO = "#2A4FA0"

# Geometria dos anéis, numa tela de 1024 x 1024.
R = 190          # raio do centro do traço
TRACO = 64       # espessura do anel
FOLGA = 16       # vão que separa um anel do outro no cruzamento
CX_A, CX_B, CY = 412, 612, 512
MEIO = (CX_A + CX_B) / 2
DY = math.sqrt(R**2 - ((CX_B - CX_A) / 2) ** 2)  # altura dos dois cruzamentos


def aneis(cor_a: str, cor_b: str, prefixo: str) -> str:
    """Os dois anéis entrelaçados: o A passa por cima no cruzamento de baixo, o B no de cima."""
    larg = TRACO + 2 * FOLGA
    caixa = 130  # meia largura da região de cada cruzamento
    return f"""
  <defs>
    <clipPath id="{prefixo}-baixo"><rect x="{MEIO - caixa}" y="{CY + DY - caixa}" width="{2 * caixa}" height="{2 * caixa}"/></clipPath>
    <clipPath id="{prefixo}-cima"><rect x="{MEIO - caixa}" y="{CY - DY - caixa}" width="{2 * caixa}" height="{2 * caixa}"/></clipPath>
    <mask id="{prefixo}-mascara-b" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="1024">
      <rect width="1024" height="1024" fill="white"/>
      <circle cx="{CX_A}" cy="{CY}" r="{R}" fill="none" stroke="black" stroke-width="{larg}" clip-path="url(#{prefixo}-baixo)"/>
    </mask>
    <mask id="{prefixo}-mascara-a" maskUnits="userSpaceOnUse" x="0" y="0" width="1024" height="1024">
      <rect width="1024" height="1024" fill="white"/>
      <circle cx="{CX_B}" cy="{CY}" r="{R}" fill="none" stroke="black" stroke-width="{larg}" clip-path="url(#{prefixo}-cima)"/>
    </mask>
  </defs>
  <circle cx="{CX_A}" cy="{CY}" r="{R}" fill="none" stroke="{cor_a}" stroke-width="{TRACO}" mask="url(#{prefixo}-mascara-a)"/>
  <circle cx="{CX_B}" cy="{CY}" r="{R}" fill="none" stroke="{cor_b}" stroke-width="{TRACO}" mask="url(#{prefixo}-mascara-b)"/>"""


GRADIENTES = """
  <defs>
    <linearGradient id="ouro" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFD866"/>
      <stop offset="1" stop-color="#E39B12"/>
    </linearGradient>
    <linearGradient id="branco" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFFFFF"/>
      <stop offset="1" stop-color="#C9D6F2"/>
    </linearGradient>
    <radialGradient id="fundo" cx="0.5" cy="0.42" r="0.75">
      <stop offset="0" stop-color="#2E57B0"/>
      <stop offset="1" stop-color="#14204A"/>
    </radialGradient>
    <filter id="sombra" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity="0.35"/>
    </filter>
  </defs>"""


def svg(conteudo: str, fundo: bool = False) -> str:
    base = '<rect width="1024" height="1024" fill="url(#fundo)"/>' if fundo else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">{GRADIENTES}
  {base}
  {conteudo}
</svg>
"""


def grupo(conteudo: str, escala: float, cy: float = 512, sombra: bool = True) -> str:
    filtro = ' filter="url(#sombra)"' if sombra else ""
    return f'<g transform="translate(512 {cy}) scale({escala}) translate(-512 -512)"{filtro}>{conteudo}</g>'


COLORIDO = aneis("url(#ouro)", "url(#branco)", "c")
MONO = aneis("#000000", "#000000", "m")

VARIANTES = {
    # Ícone principal (iOS, loja e Android antigo): fundo azul e anéis ocupando ~64% da largura.
    "icon": svg(grupo(COLORIDO, 1.0), fundo=True),
    # Ícone adaptativo do Android: só os anéis, dentro da zona segura (círculo de 66%).
    "android-icon-foreground": svg(grupo(COLORIDO, 0.84)),
    "android-icon-background": svg("", fundo=True),
    # Ícone temático (Android 13+): silhueta em uma cor só.
    "android-icon-monochrome": svg(grupo(MONO, 0.84, sombra=False)),
    # Splash: logo e nome, sobre o azul definido no app.json.
    "splash-icon": svg(
        grupo(COLORIDO, 0.62, cy=430)
        + '<text x="512" y="790" text-anchor="middle" font-family="Montserrat" font-weight="800"'
        ' font-size="128" fill="#FFFFFF" letter-spacing="-2">ConectAí</text>'
    ),
}

TAMANHO = {
    "icon": 1024,
    "android-icon-foreground": 512,
    "android-icon-background": 512,
    "android-icon-monochrome": 512,
    "splash-icon": 1024,
}


def main() -> None:
    FONTES.mkdir(exist_ok=True)
    for nome, conteudo in VARIANTES.items():
        fonte = FONTES / f"{nome}.svg"
        fonte.write_text(conteudo, encoding="utf-8")
        lado = str(TAMANHO[nome])
        subprocess.run(
            ["rsvg-convert", "-w", lado, "-h", lado, "-o", str(ASSETS / f"{nome}.png"), str(fonte)],
            check=True,
        )
        print(f"gerado: assets/{nome}.png ({lado}px)")
    subprocess.run(
        ["rsvg-convert", "-w", "48", "-h", "48", "-o", str(ASSETS / "favicon.png"), str(FONTES / "icon.svg")],
        check=True,
    )
    print("gerado: assets/favicon.png (48px)")


if __name__ == "__main__":
    main()

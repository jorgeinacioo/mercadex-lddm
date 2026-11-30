#!/usr/bin/env python3
"""Builds docs/ti4/Mercadex-TI4.pdf (relatorio.html) and the slide deck
Mercadex-TI4-apresentacao.pdf (apresentacao.html).

Requirements: a Chromium-based browser (Chrome or Brave) and `pypdf`
(used to find the page of each heading for the table of contents).

    python3 docs/ti4/build.py                 # API running locally only
    DEPLOY_URL=https://api.example docs/...   # once the backend is online
"""
import html
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
EVID = HERE / "evidencias"
OUT = HERE / "Mercadex-TI4.pdf"
SLIDES_OUT = HERE / "Mercadex-TI4-apresentacao.pdf"
BROWSERS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

DATA = "Novembro de 2026"
DATA_EVID = "23/11/2026"

TOC = [
    ("1", "Introdução", []),
    ("2", "Apresentação do Mercadex", []),
    ("3", "Requisitos e escopo", ["3.1 Requisitos funcionais", "3.3 Fora do escopo e limitações do protótipo"]),
    ("4", "Arquitetura do sistema", ["4.4 Persistência local e remota", "4.6 Firebase e nuvem"]),
    ("5", "Tecnologias utilizadas", []),
    ("6", "Modelagem e persistência de dados", ["6.1 SQLite: lista de compras", "6.4 PostgreSQL: modelo do servidor"]),
    ("7", "Implementação das funcionalidades", ["7.4 Comparação de supermercados", "7.6 Login e informar preço",
                                                "7.7 Scanner de código de barras"]),
    ("8", "Integrações e Web Services", ["8.2 Endpoints", "8.3 Exemplos reais de JSON"]),
    ("9", "Interface e identidade visual", []),
    ("10", "Testes e validações", ["10.1 Análise estática e testes automatizados", "10.3 Validação da API"]),
    ("11", "Demonstração e resultados", []),
    ("12", "Conclusão e trabalhos futuros", []),
    ("13", "Referências", []),
    ("14", "Apêndices", []),
]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def pretty(value):
    return html.escape(json.dumps(value, ensure_ascii=False, indent=2))


def load(name):
    return json.loads((EVID / f"{name}.json").read_text())


def json_blocks():
    deals = load("deals-before")
    deals["deals"] = deals["deals"][:1]
    return {
        "products-first": pretty(load("products")[0]),
        "barcode": pretty(load("barcode")),
        "deals-first": pretty(deals),
        "login": pretty(load("login")),
        "prices-201": pretty(load("prices-201")),
    }


def text_blocks():
    prefix = str(ROOT / "mobile") + "/"
    test = [l.replace(prefix, "") for l in (EVID / "test.txt").read_text().splitlines() if l.strip()]
    analyze = [l.rstrip() for l in (EVID / "analyze.txt").read_text().splitlines()
               if l.strip() and "pub outdated" not in l]
    smoke = [l.rstrip() for l in (EVID / "smoke.txt").read_text().splitlines() if l.strip()]
    return {
        "analyze": html.escape("\n".join(analyze)),
        "test": html.escape("\n".join(test[-2:])),
        "smoke": html.escape("\n".join(smoke)),
    }


def deploy_values(url):
    if url:
        return {
            "DEPLOY_STATUS": '<span class="status ok">FUNCIONAL</span>',
            "DEPLOY_NOTE": f"API publicada em <code>{url}</code>, numa VPS com Docker Compose e HTTPS (Caddy).",
            "DEPLOY_ARCH": (f"Para a demonstração, o backend foi publicado numa VPS em <code>{url}</code>. "
                            "A configuração de produção em <code>deploy/</code> reutiliza o mesmo Docker Compose, "
                            "deixa o banco inacessível pela internet e coloca o servidor web Caddy na frente da API, "
                            "com certificado HTTPS emitido automaticamente. Nada no código depende do fornecedor."),
            "DEPLOY_TECH": " Em produção, roda numa VPS com o Caddy fazendo o HTTPS.",
            "DEPLOY_DEMO": f", ou a API publicada em <code>{url}</code>",
        }
    return {
        "DEPLOY_STATUS": '<span class="status partial">EM ANDAMENTO</span>',
        "DEPLOY_NOTE": ("A configuração de produção está pronta em <code>deploy/</code>. Nesta versão do "
                        "documento, a API e o banco rodam localmente com Docker Compose."),
        "DEPLOY_ARCH": ("Para publicar o backend, foi preparada uma configuração de produção em <code>deploy/</code>: "
                        "o mesmo Docker Compose, com o banco fechado para a internet e o Caddy na frente da API, "
                        "emitindo o certificado HTTPS. Ela roda em qualquer VPS com Docker."),
        "DEPLOY_TECH": " Em produção, o Caddy faz o HTTPS.",
        "DEPLOY_DEMO": "",
    }


DEPLOY_APPENDIX = """<h3>Publicação numa VPS</h3>
<pre><span class="c"># no servidor, com Docker e as portas 80 e 443 liberadas</span>
cp .env.example .env   <span class="c"># senhas fortes e DOMAIN (ou &lt;ip-com-hífens&gt;.sslip.io)</span>
docker compose -f docker-compose.yml -f deploy/docker-compose.prod.yml up -d --build</pre>
"""


def slide_values(url):
    if url:
        return {"DEPLOY_END": f" API no ar em {html.escape(url)}."}
    return {"DEPLOY_END": ""}


def build_slides(url):
    source = (HERE / "apresentacao.html").read_text()
    for key, value in slide_values(url).items():
        source = source.replace("{{" + key + "}}", value)
    left = re.findall(r"\{\{[^}]+\}\}", source)
    if left:
        raise SystemExit(f"Placeholders sem valor na apresentação: {left}")
    print_pdf(source, SLIDES_OUT)
    print(f"{SLIDES_OUT.relative_to(ROOT)}: {len(PdfReader(SLIDES_OUT).pages)} slides")


def toc_html(pages):
    rows = []
    for number, title, subs in TOC:
        page = pages.get(f"{number} {title}", "00")
        rows.append(f'<li><span class="n">{number}</span><span class="t">{title}</span><span class="p">{page}</span></li>')
        for sub in subs:
            rows.append(f'<li class="sub"><span class="t">{sub}</span><span class="p">{pages.get(sub, "00")}</span></li>')
    return "\n    ".join(rows)


def number_figures(source):
    counter = iter(range(1, 1000))
    return re.sub(r"Figura \d+ —", lambda _: f"Figura {next(counter)} —", source)


def render(source, pages):
    return number_figures(source.replace("{{TOC}}", toc_html(pages)))


def fill(source):
    url = os.environ.get("DEPLOY_URL", "").rstrip("/")
    values = {
        "DATA": DATA,
        "DATA_EVID": DATA_EVID,
        "SHA": git("rev-parse", "--short", "HEAD"),
        "BRANCH": git("branch", "--show-current"),
        "DEPLOY_APPENDIX": DEPLOY_APPENDIX,
        **deploy_values(url),
    }
    for key, value in values.items():
        source = source.replace("{{" + key + "}}", value)
    for key, value in json_blocks().items():
        source = source.replace("{{json:" + key + "}}", value)
    for key, value in text_blocks().items():
        source = source.replace("{{text:" + key + "}}", value)
    left = re.findall(r"\{\{[^}]+\}\}", source.replace("{{TOC}}", ""))
    if left:
        raise SystemExit(f"Placeholders sem valor: {left}")
    return source


def print_pdf(html_text, target):
    browser = next((b for b in BROWSERS if Path(b).exists()), None)
    if not browser:
        raise SystemExit("Chrome/Brave não encontrado.")
    # Written next to relatorio.html so relative paths (img/, fonts) resolve.
    page = HERE / ".build.html"
    page.write_text(html_text)
    try:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--run-all-compositor-stages-before-draw", "--virtual-time-budget=10000",
                        f"--print-to-pdf={target}", page.as_uri()],
                       check=True, capture_output=True)
    finally:
        page.unlink(missing_ok=True)


def heading_pages(pdf):
    texts = [re.sub(r"\s+", "", p.extract_text() or "") for p in PdfReader(pdf).pages]
    # Page 3 must be chapter 1: the cover and a one-page table of contents come first.
    if "1.1Contextodoproblema" not in texts[2]:
        raise SystemExit("O sumário passou de uma página; reduza as entradas em TOC.")
    pages = {}
    wanted = [f"{n} {t}" for n, t, _ in TOC] + [s for _, _, subs in TOC for s in subs]
    for label in wanted:
        key = re.sub(r"\s+", "", label)
        for index, text in enumerate(texts[2:], start=2):  # skip cover and TOC
            if key in text:
                pages[label] = index + 1
                break
    return pages


def main():
    source = fill((HERE / "relatorio.html").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        draft = Path(tmp) / "draft.pdf"
        print_pdf(render(source, {}), draft)
        pages = heading_pages(draft)
    missing = [n for n, t, _ in TOC if f"{n} {t}" not in pages]
    if missing:
        print("Aviso: página não encontrada para as seções", missing)
    print_pdf(render(source, pages), OUT)
    print(f"{OUT.relative_to(ROOT)}: {len(PdfReader(OUT).pages)} páginas")
    build_slides(os.environ.get("DEPLOY_URL", "").rstrip("/"))


if __name__ == "__main__":
    main()

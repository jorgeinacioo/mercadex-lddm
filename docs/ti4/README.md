# Documentação do TI4

`Mercadex-TI4.pdf` é a documentação completa do sistema entregue na Sprint 4, gerada a partir de `relatorio.html`. `Mercadex-TI4-apresentacao.pdf` são os 9 slides da apresentação (16:9), gerados a partir de `apresentacao.html`.

| Arquivo | Conteúdo |
| --- | --- |
| `relatorio.html` | Texto do relatório, com marcadores `{{...}}` preenchidos pelo `build.py` |
| `apresentacao.html` | Slides da apresentação, com as mesmas capturas e o mesmo marcador de publicação |
| `build.py` | Preenche versão, JSON e saídas de teste, calcula o sumário e gera os dois PDFs |
| `img/` | Capturas do simulador usadas na seção 7 |
| `evidencias/` | Respostas reais da API e saídas de `flutter analyze`, `flutter test` e do smoke test |

## Gerar o PDF

Precisa de Chrome ou Brave e do pacote `pypdf`:

```bash
python3 -m venv /tmp/mx-venv && /tmp/mx-venv/bin/pip install pypdf
/tmp/mx-venv/bin/python docs/ti4/build.py
# com o backend publicado:
DEPLOY_URL=https://api.exemplo.com /tmp/mx-venv/bin/python docs/ti4/build.py
```

## Refazer as capturas

Com a API recém-populada (`docker compose down -v && docker compose up --build`), o app desinstalado do simulador e o keychain zerado (`xcrun simctl keychain <id> reset`), rode o roteiro e salve uma captura a cada marcador `MX_SHOT:` impresso no log:

```bash
cd mobile
flutter test integration_test/doc_screenshots_test.dart -d <id-do-simulador> \
  --dart-define=DOC_SHOTS=true --dart-define=USE_MOCK_DATA=false \
  --dart-define=API_URL=http://127.0.0.1:3001
# a cada "MX_SHOT:<nome>": xcrun simctl io <id> screenshot <nome>.png
```

Depois converta para JPEG em `img/`, por exemplo `sips -Z 1400 -s format jpeg -s formatOptions 80 <nome>.png --out docs/ti4/img/<nome>.jpg`.

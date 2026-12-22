
# Byte Gravity Timer

[🇺🇸 English](README.md) | [🇧🇷 Português](README.pt-BR.md)

Um temporizador minimalista em formato de cubo 3D flutuante para desktop, criado para ajudar no foco sem abrir mais uma aba no navegador ou ocupar espaço com janelas cheias de botões.

Este repositório documenta intencionalmente a evolução do projeto **do MVP ao produto final**:

- **`v1-mvp-web/`** — Protótipo web (HTML/CSS 3D + `pywebview`) usado para validar a física, a transição fluida de cores e os modos regressivo/progressivo.
- **`v2-cube-clean/`** — Primeira POC nativa em Python + PySide6 (arquivo único), com transparência real no Windows e opacidade ajustável.
- **`v3-modular/`** — Arquitetura modularizada (`main.py`, `themes.py`, `cube_math.py`, `timer_core.py`, `sound.py`, `widget.py`) trazendo:
  - **Opção A ultra-limpa:** sem pílula externa — a própria face do cubo troca de `30 MIN` para `29:59` quando está rodando.
  - **5 temas configuráveis:** Byte (Padrão), Escritório, Retrô (Windows 1.0 CRT verde no preto), Pixel (8-bit) e Gamer (Neon).
  - **Áudio sintetizado por tema:** engine leve em memória (`winsound`, sem dependências externas) com opção de ligar/desligar.
  - **Menu completo no botão direito:** Iniciar/Pausar, Zerar, Tempo (`5`–`60 min`), Regressivo/Progressivo, Auto-iniciar ao girar, Tema, Som e Opacidade.

## Como rodar (`v3-modular`)

```bash
pip install PySide6
cd v3-modular
python main.py
```

## Controles

- **Clique esquerdo + arrastar:** move o cubo para qualquer canto da tela
- **Scroll do mouse** ou **`Shift` + arrastar** (ou botão do meio): gira as faces com inércia e *snap* magnético
- **Duplo clique:** Iniciar / Pausar
- **Botão direito:** abre o menu (Tempo, Modo, Tema, Som, Opacidade, Fechar)

## Gerar Executável (`.exe`) no Windows

```bash
cd v3-modular
pip install pyinstaller pillow
python make_icon.py
pyinstaller --noconsole --onefile --icon=cube.ico --name="Byte Gravity Timer" main.py
```

O executável final ficará em `v3-modular/dist/Byte Gravity Timer.exe`.

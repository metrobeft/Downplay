# Downplay

Aplicativo desktop em Python para baixar playlists do YouTube com interface gráfica, gerenciamento de projetos e conversão de áudio para MP3.

## Funcionalidades

- Listagem de vídeos de playlists públicas e não listadas
- Download de áudio, vídeo ou ambos
- Organização por projetos em `media/`
- Conversão em lote para MP3
- Interface responsiva em janelas menores

## Requisitos

- Windows 10/11
- Python 3.10+
- FFmpeg (opcional para certos fluxos de vídeo e conversão MP3)

## Instalação

```bash
py -m pip install -r requirements.txt
```

## Como executar

```bash
py main.py
```

## Estrutura do projeto

```text
main.py
modulos/
  core/
  gui/
  services/
media/
```

## Observações

- O status do FFmpeg aparece na barra inferior do app.
- Se o FFmpeg não estiver no PATH, o app tenta localizar automaticamente em caminhos comuns no Windows.

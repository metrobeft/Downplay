"""
Downplay — YouTube Playlist Downloader
Ponto de entrada da aplicação.
Duplo-clique neste arquivo para iniciar o programa.
"""

import os
import sys

# Garantir que o diretório de trabalho é a raiz do projeto
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Adicionar raiz ao sys.path para importações
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Importar e iniciar a aplicação
from modulos.gui.app import App


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()

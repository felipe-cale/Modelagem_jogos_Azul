import os
import sys

sys.path.insert(0, os.path.abspath(".."))

project = "Azul"
copyright = "2026, Carlo Oliveira & Turma 2026.2 - Desenvolvimento de Sistemas Complexos"
author = "Carlo Oliveira & Turma 2026.2 - Desenvolvimento de Sistemas Complexos"
release = "26.12"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.viewcode",
]

# Evita ModuleNotFoundError no Brython ao gerar a doc no terminal
autodoc_mock_imports = ["browser"]

autodoc_default_options = {
    "members": True,
    "undoc-members": True,
    "show-inheritance": True,
}

language = "pt_BR"
html_theme = "alabaster"

rst_prolog = """
.. |br| raw:: html

   <br />
"""

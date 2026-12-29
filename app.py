#!/usr/bin/env python
"""Web server runner.

Classes neste módulo:
    - :py:class:`MyServer` gerencia todas as rotas HTTP da aplicação web.

.. codeauthor:: Carlo Oliveira <carlo@nce.ufrj.br>

Changelog
---------
.. versionadded::    26.11
   |br| Initial server implementation (04).
   |br| Working version with Bottle, Bulma & Brython (11).

.. versionadded::    26.12
   |br| Limpeza de folha de estilo duplicada e suporte à rota de favicon.

|   **Open Source Notification:** This file is part of open source program **Azul**
|   **Copyright © 2026  Carlo Oliveira** <carlo@nce.ufrj.br>,
|   **SPDX-License-Identifier:** `GNU General Public License v3.0 or later <https://is.gd/3Udt>`_.
|   `Labase <https://labase.github.io/>`_ - `NCE <https://portal.nce.ufrj.br>`_ - `UFRJ <https://ufrj.br/>`_.
"""
from bottle import Bottle, run, static_file

#: Template HTML principal com Bulma CSS e inicialização do Brython.
BODY = '''
<!DOCTYPE html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Azul</title>
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bulma@1.0.4/css/bulma.min.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/brython/3.15.0/brython.min.js" integrity="sha512-G0CChqkpHKCjVgLM0se6TLfQ0fqmoFqvr5XCONxzF2GoiQmStnd76lKmMLGo/g32mzP3qmIPalp4z+qICfAPYw==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/brython/3.15.0/brython_stdlib.min.js" integrity="sha512-vUqnWPo3+2xMHld57vH6JZjWcUEAofzKGs4egBxZdPMC+IPyRrwe3usgCdmV3jP1xaEENJnou/M0EnP5npDuig==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <style>
    .bottle-svg { width: 120px; height: auto; }
    .tile-slot {
        width: 40px;
        height: 40px;
        border-radius: 4px;
    }
    body {
        background-color: #d8c3a5;
        padding: 2rem;
    }
    .cor-0 { background-color: #8a9396 !important; } /* Cinza azulado */
    .cor-1 { background-color: #dfc17d !important; } /* Amarelo */
    .cor-2 { background-color: #d38377 !important; } /* Salmão */
    .cor-3 { background-color: #7b7265 !important; } /* Marrom */
    .cor-4 { background-color: #b2beb5 !important; } /* Verde-água */
  </style>
</head>
<body>
<brython-options debug="1" pythonpath="/ libbr"></brython-options>
<script type="text/python" src="gui.py">
</script>
</body>

</html>'''


class MyServer:
    """Servidor HTTP baseado em Bottle para servir a interface e os módulos Python ao Brython."""

    def __init__(self):
        """Inicializa a aplicação Bottle e registra todas as rotas."""
        self.HOME_PAGE = BODY
        self.app = Bottle()
        self.init_routes()

    def init_routes(self):
        """Registra os endpoints da página inicial, módulos Python e favicon."""
        @self.app.route('/')
        def hello():
            return BODY

        @self.app.route('/gui.py')
        def send_static():
            return static_file("gui.py", root=".", mimetype="text/python")

        @self.app.route('/ctl.py')
        def send_ctl():
            return static_file("ctl.py", root=".", mimetype="text/python")

        @self.app.route('/favicon.ico')
        def send_favicon():
            return static_file("favicon.ico", root=".", mimetype="image/x-icon")

    def run(self):
        """Inicia o servidor web local na porta ``8080``."""
        run(self.app, host='0.0.0.0', port=8080)


if __name__ == "__main__":
    server = MyServer()
    server.run()

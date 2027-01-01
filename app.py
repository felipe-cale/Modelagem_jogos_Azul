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
  <link rel="apple-touch-icon" sizes="192x192" href="/brasao-azul-192.png">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bulma@1.0.4/css/bulma.min.css">
  <script src="https://cdnjs.cloudflare.com/ajax/libs/brython/3.15.0/brython.min.js" integrity="sha512-G0CChqkpHKCjVgLM0se6TLfQ0fqmoFqvr5XCONxzF2GoiQmStnd76lKmMLGo/g32mzP3qmIPalp4z+qICfAPYw==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/brython/3.15.0/brython_stdlib.min.js" integrity="sha512-vUqnWPo3+2xMHld57vH6JZjWcUEAofzKGs4egBxZdPMC+IPyRrwe3usgCdmV3jP1xaEENJnou/M0EnP5npDuig==" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
  <script src="https://unpkg.com/peerjs@1.5.4/dist/peerjs.min.js"></script>
  <script>
    (function () {
      var peer = null;
      var guestConn = null;
      var hostConn = null;
      var connectTimer = null;
      var destroyTimer = null;

      function clearTimer() {
        if (connectTimer !== null) {
          clearTimeout(connectTimer);
          connectTimer = null;
        }
      }

      function clearDestroyTimer() {
        if (destroyTimer !== null) {
          clearTimeout(destroyTimer);
          destroyTimer = null;
        }
      }

      function safeDestroy() {
        clearTimer();
        clearDestroyTimer();
        try { if (guestConn) guestConn.close(); } catch (e) {}
        try { if (hostConn) hostConn.close(); } catch (e) {}
        try { if (peer) peer.destroy(); } catch (e) {}
        guestConn = null;
        hostConn = null;
        peer = null;
      }

      function isValidMsg(msg) {
        return msg && typeof msg === "object" && typeof msg.tipo === "string";
      }

      window.AzulP2P = {
        disponivel: function () {
          return typeof window.Peer === "function";
        },
        encerrar: function (atrasoMs) {
          if (typeof atrasoMs === "number" && atrasoMs > 0) {
            clearTimer();
            clearDestroyTimer();
            destroyTimer = setTimeout(function () {
              destroyTimer = null;
              safeDestroy();
            }, atrasoMs);
            return;
          }
          safeDestroy();
        },
        criarSala: function (codigo, peerId, callbacks) {
          safeDestroy();
          if (typeof window.Peer !== "function") {
            callbacks.onErro("sinalizacao", "Biblioteca PeerJS indisponível. Verifique sua conexão com a internet.");
            return;
          }
          try {
            peer = new window.Peer(peerId);
          } catch (e) {
            callbacks.onErro("sinalizacao", "Não foi possível iniciar a conexão P2P.");
            return;
          }

          var finalizado = false;
          connectTimer = setTimeout(function () {
            if (!finalizado) {
              finalizado = true;
              safeDestroy();
              callbacks.onErro(
                "sinalizacao",
                "Tempo esgotado ao criar a sala (15s). Verifique sua conexão e tente novamente."
              );
            }
          }, 15000);

          peer.on("open", function () {
            if (finalizado) return;
            finalizado = true;
            clearTimer();
            callbacks.onSalaCriada(codigo);
          });

          peer.on("connection", function (conn) {
            if (guestConn) {
              conn.on("open", function () {
                try {
                  conn.send({
                    tipo: "erro",
                    codigo: "sala_cheia",
                    mensagem: "Esta sala já está cheia (máximo de 2 jogadores)."
                  });
                } catch (e) {}
                setTimeout(function () {
                  try { conn.close(); } catch (e) {}
                }, 200);
              });
              return;
            }

            guestConn = conn;
            conn.on("open", function () {
              callbacks.onConvidadoConectado();
            });
            conn.on("data", function (data) {
              if (!isValidMsg(data)) return;
              callbacks.onMensagem(JSON.stringify(data));
            });
            conn.on("close", function () {
              if (guestConn === conn) {
                guestConn = null;
                callbacks.onConvidadoDesconectado();
              }
            });
            conn.on("error", function () {
              if (guestConn === conn) {
                guestConn = null;
                callbacks.onConvidadoDesconectado();
              }
            });
          });

          peer.on("error", function (err) {
            var tipo = err && err.type ? err.type : "erro";
            if (tipo === "unavailable-id") {
              finalizado = true;
              safeDestroy();
              callbacks.onIdIndisponivel();
              return;
            }
            if (!finalizado) {
              finalizado = true;
              safeDestroy();
            }
            if (tipo === "network" || tipo === "server-error" || tipo === "socket-error" || tipo === "socket-closed") {
              callbacks.onErro("sinalizacao", "Serviço de sinalização indisponível no momento. Tente novamente.");
              return;
            }
            callbacks.onErro("conexao", "Erro na conexão P2P (" + tipo + ").");
          });
        },
        entrarSala: function (peerId, callbacks) {
          safeDestroy();
          if (typeof window.Peer !== "function") {
            callbacks.onErro("sinalizacao", "Biblioteca PeerJS indisponível. Verifique sua conexão com a internet.");
            return;
          }
          try {
            peer = new window.Peer();
          } catch (e) {
            callbacks.onErro("sinalizacao", "Não foi possível iniciar a conexão P2P.");
            return;
          }

          var finalizado = false;
          connectTimer = setTimeout(function () {
            if (!finalizado) {
              finalizado = true;
              safeDestroy();
              callbacks.onErro(
                "timeout",
                "Tempo esgotado ao conectar à sala (15s). Possível bloqueio de rede, firewall ou NAT."
              );
            }
          }, 15000);

          peer.on("open", function () {
            if (finalizado) return;
            var conn = peer.connect(peerId, { reliable: true });
            hostConn = conn;

            conn.on("open", function () {
              if (finalizado) return;
              finalizado = true;
              clearTimer();
              callbacks.onConectado();
            });

            conn.on("data", function (data) {
              if (!isValidMsg(data)) return;
              callbacks.onMensagem(JSON.stringify(data));
            });

            conn.on("close", function () {
              clearTimer();
              if (!finalizado) {
                finalizado = true;
                callbacks.onErro("inexistente", "Não foi possível completar a conexão com a sala.");
              } else {
                callbacks.onDesconectado();
              }
            });

            conn.on("error", function () {
              clearTimer();
              if (!finalizado) {
                finalizado = true;
                callbacks.onErro("conexao", "Falha na conexão direta com o anfitrião (rede/NAT).");
              } else {
                callbacks.onDesconectado();
              }
            });
          });

          peer.on("error", function (err) {
            clearTimer();
            var tipo = err && err.type ? err.type : "erro";
            if (!finalizado) {
              finalizado = true;
              safeDestroy();
              if (tipo === "peer-unavailable") {
                callbacks.onErro("inexistente", "Sala não encontrada ou já encerrada pelo anfitrião.");
                return;
              }
              if (tipo === "network" || tipo === "server-error" || tipo === "socket-error") {
                callbacks.onErro("sinalizacao", "Sinalização indisponível. Verifique sua conexão e tente de novo.");
                return;
              }
              callbacks.onErro("conexao", "Não foi possível conectar à sala (" + tipo + ").");
            }
          });
        },
        enviar: function (jsonStr) {
          var payload;
          try {
            payload = JSON.parse(jsonStr);
          } catch (e) {
            return false;
          }
          var conn = hostConn || guestConn;
          if (conn && conn.open) {
            try {
              conn.send(payload);
              return true;
            } catch (e) {
              return false;
            }
          }
          return false;
        },
        copiarTexto: function (texto) {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(texto).catch(function () {});
            return true;
          }
          var ta = document.createElement("textarea");
          ta.value = texto;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          var ok = false;
          try { ok = document.execCommand("copy"); } catch (e) {}
          document.body.removeChild(ta);
          return ok;
        }
      };
    })();
  </script>
  <style>
    :root {
      --bg-mesa: #d8c3a5;
      --bg-papel: #f5efe6;
      --bg-slot: #faf6f0;
      --ink: #2e2214;
      --ink-muted: #665238;
      --borda-madeira: #8c6d3f;
      --borda-suave: #bfa582;
      --cor-humano: #0047AB;
      --cor-pc: #008230;
    }

    html, body {
      margin: 0;
      padding: 0;
      background-color: var(--bg-mesa);
      color: var(--ink);
    }

    body {
      padding: 0.75rem 1rem 1rem;
      min-height: 100vh;
    }

    /* Tela de carregamento inicial antes do Brython montar */
    #loading-screen {
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: calc(100vh - 2rem);
    }

    .loading-card {
      background-color: var(--bg-papel);
      border: 1.5px solid var(--borda-suave);
      border-radius: 12px;
      padding: 2rem 2.5rem;
      text-align: center;
      box-shadow: 0 8px 24px rgba(46, 34, 20, 0.14);
    }

    .azul-spinner {
      width: 40px;
      height: 40px;
      margin: 0 auto 1rem;
      border-radius: 50%;
      border: 4px solid #e5d8c3;
      border-top-color: #1565C0;
      border-right-color: #00ACC1;
      animation: azul-spin 0.85s linear infinite;
    }

    @keyframes azul-spin {
      to { transform: rotate(360deg); }
    }

    /* Cores oficiais dos azulejos */
    .cor-0 { background-color: #1565C0 !important; } /* Azul cobalto */
    .cor-1 { background-color: #EAB308 !important; } /* Amarelo ouro */
    .cor-2 { background-color: #D32F2F !important; } /* Vermelho carmesim */
    .cor-3 { background-color: #1E242B !important; } /* Preto carvão */
    .cor-4 { background-color: #00ACC1 !important; } /* Azul-claro / Ciano */

    .azul-app {
      max-width: 1440px;
      margin: 0 auto;
      width: 100%;
    }

    /* Cabeçalho com título, placar e ações */
    .azul-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem 1rem;
      background-color: var(--bg-papel);
      border: 1.5px solid var(--borda-suave);
      border-radius: 10px;
      padding: 0.5rem 0.9rem;
      margin-bottom: 0.5rem;
      box-shadow: 0 2px 6px rgba(46, 34, 20, 0.08);
    }

    .azul-brand {
      display: flex;
      align-items: center;
      gap: 0.55rem;
    }

    .azul-brand-crest {
      width: 30px;
      height: 30px;
      border-radius: 50%;
      object-fit: cover;
      border: 1.5px solid var(--borda-madeira);
      flex-shrink: 0;
    }

    .azul-title {
      font-size: 1.35rem;
      font-weight: 800;
      letter-spacing: 0.08em;
      color: var(--ink);
      line-height: 1.1;
    }

    .azul-subtitle {
      font-size: 0.8rem;
      font-weight: 600;
      color: var(--ink-muted);
    }

    .azul-scoreboard {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .score-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      padding: 0.25rem 0.65rem;
      border-radius: 999px;
      background-color: var(--bg-slot);
      border: 1.5px solid var(--borda-suave);
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--ink);
    }

    .score-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      flex-shrink: 0;
    }

    .azul-btn {
      background-color: var(--bg-slot);
      color: var(--ink);
      border: 1.5px solid var(--borda-madeira);
      border-radius: 6px;
      padding: 0.4rem 0.85rem;
      font-size: 0.85rem;
      font-weight: 700;
      cursor: pointer;
      min-height: 40px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.35rem;
      text-decoration: none;
    }

    .azul-btn:hover {
      background-color: #ece1cf;
    }

    .azul-btn.is-primary {
      background-color: var(--cor-humano);
      border-color: #0b2e66;
      color: #ffffff;
    }

    .azul-btn.is-primary:hover {
      background-color: #003a8c;
    }

    .azul-btn.is-whatsapp {
      background-color: #128c45;
      border-color: #0b5d2d;
      color: #ffffff;
    }

    .azul-btn.is-whatsapp:hover {
      background-color: #0e7037;
    }

    .azul-btn.is-gold {
      background-color: #eab308;
      border-color: #6e542e;
      color: #2e2214;
    }

    .azul-btn:focus-visible {
      outline: 2px solid var(--cor-humano);
      outline-offset: 2px;
    }

    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0, 0, 0, 0);
      white-space: nowrap;
      border: 0;
    }

    /* Tela inicial e sala de espera */
    .home-shell {
      min-height: calc(100vh - 2rem);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 0.5rem 0;
    }

    .home-card {
      width: 100%;
      max-width: 520px;
      background-color: var(--bg-papel);
      border: 1.5px solid var(--borda-suave);
      border-radius: 14px;
      padding: 1.5rem;
      box-shadow: 0 8px 24px rgba(46, 34, 20, 0.14);
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }

    .home-card.is-dark {
      background-color: #030304;
      border: 1.5px solid #4a3a22;
      color: #f0e4ce;
      box-shadow: 0 18px 48px rgba(14, 10, 6, 0.42), inset 0 1px 0 rgba(212, 175, 55, 0.14);
    }

    .home-logo-wrap {
      display: flex;
      justify-content: center;
      align-items: center;
      width: 100%;
    }

    .home-logo {
      display: block;
      width: auto;
      max-width: 100%;
      max-height: 270px;
      height: auto;
      object-fit: contain;
    }

    .home-crest {
      width: 72px;
      height: 72px;
      border-radius: 50%;
      object-fit: cover;
      border: 1.5px solid #6e542e;
      box-shadow: 0 4px 14px rgba(0, 0, 0, 0.65);
    }

    .home-card.is-dark .home-title {
      color: #e6c67c;
    }

    .home-card.is-dark .azul-subtitle,
    .home-card.is-dark .section-label {
      color: #c2b299;
    }

    .home-card.is-dark .home-label {
      color: #f0e4ce;
    }

    .home-card.is-dark .azul-input {
      background-color: #111318;
      border-color: #4f3f26;
      color: #f6eedc;
    }

    .home-card.is-dark .azul-input::placeholder {
      color: #9c8c74;
    }

    .home-card.is-dark .azul-input:focus-visible {
      outline: 2px solid #eab308;
      border-color: #eab308;
    }

    .home-card.is-dark .azul-btn {
      background-color: #171920;
      color: #f0e4ce;
      border-color: #5c4728;
    }

    .home-card.is-dark .azul-btn:hover {
      background-color: #232630;
      border-color: #8a6c3e;
    }

    .home-card.is-dark .azul-btn:focus-visible {
      outline: 2px solid #eab308;
      outline-offset: 2px;
    }

    .home-card.is-dark .azul-btn.is-primary {
      background-color: #1565C0;
      border-color: #3b82f6;
      color: #ffffff;
    }

    .home-card.is-dark .azul-btn.is-primary:hover {
      background-color: #1976D2;
    }

    .home-card.is-dark .azul-btn.is-gold {
      background-color: #eab308;
      border-color: #facc15;
      color: #161108;
    }

    .home-card.is-dark .azul-btn.is-gold:hover {
      background-color: #f59e0b;
    }

    .home-card.is-dark .azul-btn.is-whatsapp {
      background-color: #128c45;
      border-color: #22c55e;
      color: #ffffff;
    }

    .home-card.is-dark .azul-btn.is-whatsapp:hover {
      background-color: #0e7037;
    }

    .home-card.is-dark .home-divider {
      border-top-color: rgba(184, 149, 88, 0.28);
    }

    .home-card.is-dark .home-rules {
      background-color: #101217;
      border-color: #3f321e;
      color: #e6dac3;
    }

    .home-card.is-dark .lobby-code-box {
      background-color: #101217;
      border-color: #6e542e;
    }

    .home-card.is-dark .lobby-code {
      color: #facc15;
    }

    .home-card.is-dark .lobby-link-box {
      background-color: #101217;
      border-color: #3f321e;
      color: #c7b89e;
    }

    .home-card.is-dark .lobby-status {
      color: #f0e4ce;
    }

    .home-card.is-dark .azul-alert {
      background-color: #2b1214;
      border-color: #ef4444;
      color: #fecaca;
    }

    .home-card.is-dark .azul-alert.is-info {
      background-color: #0e1e38;
      border-color: #3b82f6;
      color: #dbeafe;
    }

    @media (max-width: 600px) {
      .home-shell {
        min-height: calc(100vh - 1.5rem);
        padding: 0.25rem 0;
      }

      .home-card.is-dark {
        padding: 1.05rem 1rem;
        gap: 0.75rem;
      }

      .home-logo {
        max-height: 200px;
      }
    }

    .home-header {
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      gap: 0.45rem;
    }

    .home-title {
      font-size: 2.1rem;
      font-weight: 900;
      letter-spacing: 0.12em;
      color: var(--ink);
      line-height: 1;
    }

    .home-tile-strip {
      display: flex;
      gap: 6px;
      margin-top: 0.2rem;
    }

    .home-tile-dot {
      width: 18px;
      height: 18px;
      border-radius: 4px;
      border: 1.5px solid rgba(0, 0, 0, 0.28);
    }

    .home-field {
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
    }

    .home-label {
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--ink);
    }

    .azul-input {
      width: 100%;
      min-height: 44px;
      padding: 0.5rem 0.75rem;
      border-radius: 8px;
      border: 1.5px solid var(--borda-madeira);
      background-color: var(--bg-slot);
      color: var(--ink);
      font-size: 0.95rem;
      font-weight: 600;
      box-sizing: border-box;
    }

    .azul-input:focus-visible {
      outline: 2px solid var(--cor-humano);
      outline-offset: 1px;
    }

    .home-actions {
      display: flex;
      flex-direction: column;
      gap: 0.65rem;
    }

    .home-divider {
      border-top: 1.5px solid #d5c1a3;
      padding-top: 0.85rem;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }

    .home-join-row {
      display: flex;
      gap: 0.5rem;
      align-items: stretch;
    }

    .home-join-row .azul-input {
      flex: 1;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      font-variant-numeric: tabular-nums;
    }

    .azul-alert {
      background-color: #fdecea;
      border: 1.5px solid #c62828;
      color: #6b1414;
      border-radius: 8px;
      padding: 0.6rem 0.8rem;
      font-size: 0.85rem;
      font-weight: 700;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }

    .azul-alert.is-info {
      background-color: #e8f1fb;
      border-color: var(--cor-humano);
      color: #0b2e66;
    }

    .home-rules {
      background-color: var(--bg-slot);
      border: 1.5px solid var(--borda-suave);
      border-radius: 8px;
      padding: 0.75rem 0.9rem;
      font-size: 0.85rem;
      color: var(--ink);
      line-height: 1.45;
    }

    .home-rules ul {
      margin: 0.4rem 0 0 1.1rem;
      list-style: disc;
    }

    .lobby-code-box {
      background-color: var(--bg-slot);
      border: 2px dashed var(--borda-madeira);
      border-radius: 10px;
      padding: 0.9rem;
      text-align: center;
    }

    .lobby-code {
      font-size: 2rem;
      font-weight: 900;
      letter-spacing: 0.22em;
      font-variant-numeric: tabular-nums;
      color: var(--cor-humano);
      margin-top: 0.2rem;
    }

    .lobby-link-box {
      background-color: var(--bg-slot);
      border: 1.5px solid var(--borda-suave);
      border-radius: 8px;
      padding: 0.55rem 0.75rem;
      font-size: 0.8rem;
      color: var(--ink-muted);
      word-break: break-all;
    }

    .lobby-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
    }

    .lobby-actions .azul-btn {
      flex: 1 1 180px;
    }

    .lobby-status {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 0.6rem;
      font-weight: 700;
      color: var(--ink);
      padding: 0.35rem 0;
    }

    /* Trilha de pontuação compacta 0..100 */
    .azul-track-wrap {
      background-color: var(--bg-papel);
      border: 1.5px solid var(--borda-suave);
      border-radius: 10px;
      padding: 0.45rem 0.6rem;
      margin-bottom: 0.5rem;
    }

    .azul-track-wrap.is-collapsed {
      display: none;
    }

    .azul-track-grid {
      display: grid;
      grid-template-columns: repeat(51, minmax(0, 1fr));
      gap: 2px;
    }

    .track-cell {
      height: 22px;
      border: 1px solid #b59a72;
      border-radius: 3px;
      background-color: var(--bg-slot);
      color: var(--ink-muted);
      font-size: 0.68rem;
      font-weight: 700;
      display: flex;
      align-items: center;
      justify-content: center;
      user-select: none;
      line-height: 1;
    }

    .track-cell.is-milestone {
      background-color: #ead8b8;
      border-color: var(--borda-madeira);
      color: var(--ink);
    }

    .track-cell.is-human {
      background-color: var(--cor-humano);
      border-color: #0b2e66;
      color: #ffffff;
    }

    .track-cell.is-pc {
      background-color: var(--cor-pc);
      border-color: #065c24;
      color: #ffffff;
    }

    .track-cell.is-tie {
      background: linear-gradient(135deg, var(--cor-humano) 50%, var(--cor-pc) 50%);
      border-color: #2b2113;
      color: #ffffff;
      text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85);
    }

    /* Barra de status */
    .azul-status-bar {
      background-color: var(--bg-papel);
      border: 1.5px solid var(--borda-madeira);
      border-radius: 8px;
      padding: 0.45rem 0.9rem;
      margin-bottom: 0.65rem;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 0.75rem;
      text-align: center;
      font-weight: 700;
      color: var(--ink);
      font-size: 0.9rem;
    }

    /* Layout principal: arena à esquerda e coluna de tabuleiros à direita */
    .azul-board-grid {
      display: grid;
      grid-template-columns: auto minmax(340px, 540px);
      justify-content: center;
      gap: 1rem;
      align-items: start;
    }

    .board-column {
      display: flex;
      flex-direction: column;
      gap: 0.65rem;
      min-width: 0;
    }

    .turn-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      padding: 0.25rem 0.65rem;
      border-radius: 999px;
      font-size: 0.8rem;
      font-weight: 800;
      background-color: var(--cor-humano);
      color: #ffffff;
    }

    .turn-pill.is-opponent {
      background-color: var(--cor-pc);
    }

    .round-meta {
      font-size: 0.8rem;
      font-weight: 700;
      color: var(--ink-muted);
    }

    .opponent-summary {
      background-color: var(--bg-papel);
      border: 1.5px solid var(--borda-suave);
      border-radius: 10px;
      padding: 0.55rem 0.75rem;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.55rem 0.85rem;
      box-shadow: 0 2px 6px rgba(46, 34, 20, 0.08);
    }

    .opponent-info {
      display: flex;
      flex-direction: column;
      gap: 0.2rem;
    }

    .opponent-name {
      font-size: 0.9rem;
      font-weight: 800;
      color: var(--ink);
    }

    .opponent-stats {
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--ink-muted);
    }

    .mini-wall {
      display: grid;
      grid-template-columns: repeat(5, 13px);
      gap: 2px;
      padding: 3px;
      background-color: var(--bg-slot);
      border: 1px solid var(--borda-suave);
      border-radius: 6px;
    }

    .mini-wall-cell {
      width: 13px;
      height: 13px;
      border-radius: 2px;
      opacity: 0.3;
      border: 1px solid rgba(46, 34, 20, 0.35);
    }

    .mini-wall-cell.is-filled {
      opacity: 1;
      border: 1px solid #2b2113;
    }

    .perspective-banner {
      background-color: #fff6dc;
      border: 1.5px solid var(--borda-madeira);
      border-radius: 8px;
      padding: 0.45rem 0.75rem;
      font-size: 0.82rem;
      font-weight: 800;
      color: var(--ink);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
    }

    .endgame-card {
      background-color: var(--bg-papel);
      border: 2px solid var(--borda-madeira);
      border-radius: 10px;
      padding: 0.85rem 1rem;
      margin-bottom: 0.65rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.55rem;
      text-align: center;
      box-shadow: 0 4px 12px rgba(46, 34, 20, 0.12);
    }

    .endgame-title {
      font-size: 1.1rem;
      font-weight: 900;
      color: var(--ink);
    }

    .endgame-actions {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.5rem;
    }

    /* Arena dos expositores e centro */
    .expositor-wrap {
      display: flex;
      justify-content: center;
      align-items: center;
    }

    .arena-circular {
      position: relative;
      width: 384px;
      height: 384px;
      flex-shrink: 0;
    }

    .centro-mesa {
      position: absolute;
      left: 50%;
      top: 50%;
      transform: translate(-50%, -50%);
      width: 132px;
      height: 132px;
      border-radius: 50%;
      border: 2px dashed var(--borda-madeira);
      background-color: var(--bg-papel);
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: center;
      align-content: center;
      gap: 4px;
      padding: 10px;
      box-shadow: inset 0 2px 6px rgba(46, 34, 20, 0.08);
    }

    .disco-expositor {
      position: absolute;
      transform: translate(-50%, -50%);
      width: 114px;
      height: 114px;
      border-radius: 50%;
      border: 2px solid var(--borda-madeira);
      background-color: #c29b61;
      padding: 8px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 4px;
      box-shadow: 0 3px 8px rgba(46, 34, 20, 0.18);
    }

    .disco-row {
      display: flex;
      gap: 4px;
    }

    .token-primeiro {
      width: 38px;
      height: 38px;
      border-radius: 50%;
      background-color: #ffffff;
      border: 2.5px solid var(--ink);
      box-shadow: 0 2px 5px rgba(46, 34, 20, 0.25);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.9rem;
      font-weight: 800;
      color: var(--ink);
      flex-shrink: 0;
    }

    .tile-expositor {
      width: 32px;
      height: 32px;
      border-radius: 5px;
      border: 1.5px solid rgba(0, 0, 0, 0.28);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.32), 0 1px 3px rgba(0, 0, 0, 0.22);
      cursor: pointer;
      transition: transform 0.12s ease, outline 0.12s ease;
    }

    .tile-centro {
      width: 26px;
      height: 26px;
      border-radius: 4px;
      border: 1.5px solid rgba(0, 0, 0, 0.28);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.32), 0 1px 3px rgba(0, 0, 0, 0.22);
      cursor: pointer;
      transition: transform 0.12s ease;
    }

    .tile-expositor:hover, .tile-centro:hover {
      transform: scale(1.08);
    }

    .tile-expositor:focus-visible,
    .tile-centro:focus-visible,
    .is-clickable:focus-visible {
      outline: 3px solid var(--cor-humano);
      outline-offset: 2px;
    }

    .tile-selecionado {
      outline: 3px solid #111111;
      outline-offset: 1px;
      transform: scale(1.12);
    }

    /* Cartão do tabuleiro individual */
    .board-card {
      background-color: rgba(245, 239, 230, 0.85);
      border: 1.5px solid var(--borda-suave);
      border-radius: 10px;
      padding: 0.65rem 0.75rem;
      box-shadow: 0 3px 10px rgba(46, 34, 20, 0.08);
    }

    .board-card.is-active {
      border-color: var(--cor-humano);
      box-shadow: 0 3px 12px rgba(0, 71, 171, 0.14);
    }

    .board-title {
      font-weight: 800;
      font-size: 0.95rem;
      color: var(--ink);
      text-align: center;
      margin-bottom: 0.45rem;
    }

    .board-sections {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.5rem;
      align-items: start;
    }

    .board-half {
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .board-half.with-divider {
      border-right: 1.5px solid #cbb696;
      padding-right: 0.5rem;
    }

    .section-label {
      font-size: 0.72rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--ink-muted);
      margin-bottom: 0.35rem;
    }

    .ladrilho-cols {
      display: flex;
      gap: 4px;
      justify-content: center;
    }

    .ladrilho-col {
      display: flex;
      flex-direction: column-reverse;
      align-items: center;
      gap: 4px;
    }

    .board-slot {
      width: 30px;
      height: 30px;
      border-radius: 4px;
      box-sizing: border-box;
    }

    .tile-empty {
      background-color: var(--bg-slot);
      border: 1.5px solid #9c825c;
      box-shadow: inset 0 1px 2px rgba(92, 73, 44, 0.14);
    }

    .tile-placed {
      border: 1.5px solid rgba(0, 0, 0, 0.32);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35), 0 1px 3px rgba(0, 0, 0, 0.25);
    }

    .parede-fantasma {
      opacity: 0.45;
      border: 1.5px dashed rgba(46, 34, 20, 0.55);
    }

    .parede-assentada {
      opacity: 1;
      border: 2px solid #2b2113;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.4), 0 2px 4px rgba(0, 0, 0, 0.32);
    }

    .is-clickable {
      cursor: pointer;
    }

    .is-clickable:hover {
      filter: brightness(0.95);
      outline: 2px solid var(--cor-humano);
    }

    /* Linha do piso / penalidades */
    .piso-wrap {
      border-top: 1.5px solid #cbb696;
      padding-top: 0.45rem;
      margin-top: 0.55rem;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .piso-slots {
      display: flex;
      justify-content: center;
      gap: 5px;
      flex-wrap: wrap;
    }

    .piso-col {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 2px;
    }

    .piso-label {
      font-size: 0.7rem;
      font-weight: 800;
      color: var(--ink-muted);
    }

    .piso-slot {
      width: 30px;
      height: 30px;
      border-radius: 4px;
      border: 1.5px dashed #b95a4e;
      background-color: var(--bg-slot);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 0.75rem;
      font-weight: 800;
      color: var(--ink);
    }

    .piso-slot.is-primeiro {
      background-color: #ffffff;
      border: 2px solid var(--ink);
    }

    /* Tablet / desktop estreito */
    @media (max-width: 1279px) {
      .azul-track-grid {
        grid-template-columns: repeat(26, minmax(0, 1fr));
      }
    }

    @media (max-width: 1024px) {
      .azul-board-grid {
        grid-template-columns: 1fr;
      }
    }

    @media (max-width: 840px) {
      .board-card {
        padding: 0.5rem;
      }

      .board-sections {
        gap: 0.35rem;
      }

      .board-half.with-divider {
        padding-right: 0.35rem;
      }

      .ladrilho-cols {
        gap: 2px;
      }

      .board-slot {
        width: 24px;
        height: 24px;
      }

      .piso-slot {
        width: 26px;
        height: 26px;
      }
    }

    /* Mobile (ex.: 390x844) */
    @media (max-width: 640px) {
      body {
        padding: 0.5rem 0.35rem 1.25rem;
      }

      .azul-header {
        padding: 0.5rem 0.65rem;
      }

      .azul-btn {
        min-height: 40px;
        padding: 0.35rem 0.75rem;
      }

      .azul-track-grid {
        grid-template-columns: repeat(11, minmax(0, 1fr));
      }

      .azul-board-grid {
        grid-template-columns: 1fr;
        gap: 0.75rem;
      }

      .arena-circular {
        width: 100%;
        height: auto;
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 0.6rem;
      }

      .centro-mesa {
        position: static;
        transform: none;
        order: 6;
        width: 100%;
        max-width: 360px;
        min-height: 96px;
        height: auto;
        border-radius: 16px;
        padding: 10px;
      }

      .disco-expositor {
        position: static;
        transform: none;
        width: 132px;
        height: 132px;
        padding: 8px;
      }

      .tile-expositor, .tile-centro, .token-primeiro {
        width: 40px;
        height: 40px;
      }

      .board-card {
        padding: 0.55rem 0.35rem;
      }

      .board-sections {
        grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
        gap: 0.25rem;
      }

      .board-half.with-divider {
        padding-right: 0.25rem;
      }

      .ladrilho-cols {
        gap: 2px;
      }

      .ladrilho-col {
        gap: 3px;
      }

      /* Alvos de toque >= 40px de altura e largura máxima sem estourar 390px */
      .board-slot {
        width: 33px;
        height: 40px;
      }

      .piso-slot {
        width: 40px;
        height: 40px;
      }
    }

    @media (prefers-reduced-motion: reduce) {
      .azul-spinner {
        animation: none;
        border-top-color: #1565C0;
        border-right-color: #1565C0;
      }

      .tile-expositor, .tile-centro {
        transition: none;
      }
    }
  </style>
</head>
<body>
<div id="loading-screen">
  <div class="loading-card">
    <div class="azul-spinner" aria-hidden="true"></div>
    <div class="azul-title">AZUL</div>
    <p class="azul-subtitle" style="margin-top: 0.35rem;">Carregando tabuleiro...</p>
  </div>
</div>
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

        @self.app.route('/logo-azul.webp')
        def send_logo():
            return static_file("logo-azul.webp", root=".", mimetype="image/webp")

        @self.app.route('/brasao-azul.webp')
        def send_brasao():
            return static_file("brasao-azul.webp", root=".", mimetype="image/webp")

        @self.app.route('/brasao-azul-192.png')
        def send_brasao_png():
            return static_file("brasao-azul-192.png", root=".", mimetype="image/png")

    def run(self):
        """Inicia o servidor web local na porta ``8080``."""
        run(self.app, host='0.0.0.0', port=8080)


if __name__ == "__main__":
    server = MyServer()
    server.run()

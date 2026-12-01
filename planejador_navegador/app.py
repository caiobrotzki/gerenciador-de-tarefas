"""Entrega a interface; tarefas ficam exclusivamente no navegador."""
import os
from pathlib import Path
from flask import Flask, send_from_directory

PASTA = Path(__file__).resolve().parent
app = Flask(__name__, static_folder=None)


@app.get('/')
def inicio():
    return send_from_directory(PASTA, 'index.html')


@app.get('/<arquivo>')
def recurso(arquivo):
    if arquivo not in {'estilo.css', 'agenda.js'}:
        return 'Não encontrado', 404
    return send_from_directory(PASTA, arquivo)


@app.get('/healthz')
def saude():
    return 'ok'


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', '8000')))

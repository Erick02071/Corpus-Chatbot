"""Memoria local de conversaciones, datos enseñados y respuestas útiles."""
import json
import os
import sqlite3
from pathlib import Path
from uuid import uuid4


class Memoria:
    def __init__(self, usuario='local', ruta=None):
        self.usuario = usuario
        ruta = ruta or os.environ.get('MINECRAFT_MEMORIA_DB') or str(Path(__file__).parent / 'data' / 'memoria.sqlite3')
        if ruta != ':memory:':
            Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        self.conexion = sqlite3.connect(ruta, timeout=15, check_same_thread=False)
        self.conexion.row_factory = sqlite3.Row
        self.conexion.executescript('''
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY, usuario TEXT NOT NULL, titulo TEXT NOT NULL,
                actualizado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS turnos (
                id INTEGER PRIMARY KEY, chat TEXT NOT NULL, usuario TEXT NOT NULL,
                pregunta TEXT NOT NULL, resultado TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS conocimientos (
                id INTEGER PRIMARY KEY, usuario TEXT NOT NULL, texto TEXT NOT NULL,
                palabras TEXT NOT NULL, UNIQUE(usuario, texto)
            );
            CREATE TABLE IF NOT EXISTS expresiones (
                usuario TEXT NOT NULL, pregunta TEXT NOT NULL, respuesta TEXT NOT NULL,
                usos INTEGER NOT NULL DEFAULT 1, PRIMARY KEY(usuario, pregunta)
            );
        ''')
        self.conexion.commit()

    def crear_chat(self):
        identificador = uuid4().hex
        with self.conexion:
            self.conexion.execute('INSERT INTO chats(id, usuario, titulo) VALUES (?, ?, ?)',
                                  (identificador, self.usuario, 'Nueva conversación'))
        return identificador

    def guardar_turno(self, chat, pregunta, resultado):
        with self.conexion:
            existe = self.conexion.execute('SELECT 1 FROM chats WHERE id=? AND usuario=?',
                                          (chat, self.usuario)).fetchone()
            if not existe:
                raise ValueError('La conversación no pertenece a este espacio de memoria.')
            primero = not self.conexion.execute('SELECT 1 FROM turnos WHERE chat=?', (chat,)).fetchone()
            self.conexion.execute('INSERT INTO turnos(chat, usuario, pregunta, resultado) VALUES (?, ?, ?, ?)',
                                  (chat, self.usuario, pregunta, json.dumps(resultado, ensure_ascii=False)))
            if primero:
                self.conexion.execute('UPDATE chats SET titulo=? WHERE id=?', (pregunta[:55], chat))
            self.conexion.execute('UPDATE chats SET actualizado=CURRENT_TIMESTAMP WHERE id=?', (chat,))

    def chats(self):
        return list(map(dict, self.conexion.execute(
            '''SELECT c.id, c.titulo, c.actualizado,
                (SELECT count(*) FROM turnos t WHERE t.chat=c.id AND t.usuario=c.usuario) AS cantidad_turnos,
                (SELECT max(id) FROM turnos t WHERE t.chat=c.id AND t.usuario=c.usuario) AS ultimo_turno
               FROM chats c WHERE c.usuario=? ORDER BY c.actualizado DESC, ultimo_turno DESC, c.rowid DESC''', (self.usuario,))))

    def turnos(self, chat):
        filas = self.conexion.execute('SELECT pregunta, resultado FROM turnos WHERE chat=? AND usuario=? ORDER BY id',
                                      (chat, self.usuario))
        return [{'pregunta': f['pregunta'], 'resultado': json.loads(f['resultado'])} for f in filas]

    def aprender(self, texto, palabras):
        with self.conexion:
            self.conexion.execute('INSERT OR IGNORE INTO conocimientos(usuario, texto, palabras) VALUES (?, ?, ?)',
                                  (self.usuario, texto, palabras))

    def conocimientos(self):
        return list(map(dict, self.conexion.execute('SELECT id, texto, palabras FROM conocimientos WHERE usuario=? ORDER BY id DESC',
                                                   (self.usuario,))))

    def reforzar(self, pregunta, respuesta):
        with self.conexion:
            self.conexion.execute('''INSERT INTO expresiones(usuario, pregunta, respuesta) VALUES (?, ?, ?)
                ON CONFLICT(usuario, pregunta) DO UPDATE SET respuesta=excluded.respuesta, usos=usos+1''',
                (self.usuario, pregunta, respuesta))

    def expresion(self, pregunta):
        fila = self.conexion.execute('SELECT respuesta FROM expresiones WHERE usuario=? AND pregunta=?',
                                     (self.usuario, pregunta)).fetchone()
        return fila['respuesta'] if fila else ''

    def retirar_expresion(self, pregunta):
        with self.conexion:
            self.conexion.execute('DELETE FROM expresiones WHERE usuario=? AND pregunta=?', (self.usuario, pregunta))

    def resumen(self):
        return {nombre: self.conexion.execute(f'SELECT count(*) FROM {tabla} WHERE usuario=?',
                                             (self.usuario,)).fetchone()[0]
                for nombre, tabla in [('turnos', 'turnos'), ('datos', 'conocimientos'), ('expresiones', 'expresiones')]}

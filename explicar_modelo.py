"""Muestra el árbol aprendido para exponer el proyecto en clase."""
from sklearn.tree import export_text

from chatbot import Chatbot


def main():
    bot = Chatbot(ruta_memoria=':memory:')
    print(f'Registros cargados: {len(bot.filas)}')
    print(f'Intenciones: {len(bot.arbol.classes_)}')
    print('Clases:', ', '.join(bot.arbol.classes_))
    print('Extracto del árbol hasta profundidad 4:')
    print(export_text(bot.arbol, feature_names=list(bot.palabras.get_feature_names_out()), max_depth=4))
    bot.memoria.conexion.close()


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Лабораторная работа: Алгоритм Дейкстры для поиска кратчайшего пути
Автор: [Ваше имя]
Дата: [Текущая дата]

Программа реализует алгоритм Дейкстры для поиска кратчайшего пути
между вершинами ориентированного графа с использованием PyQt5.
"""

import sys
from PyQt5.QtWidgets import QApplication
from graph_gui import GraphGUI


def main():
    """Главная функция приложения"""
    app = QApplication(sys.argv)
    
    # Создаём и показываем главное окно
    window = GraphGUI()
    window.show()
    
    # Запускаем приложение
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

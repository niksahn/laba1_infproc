#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы приложения
"""

import sys
from PyQt5.QtWidgets import QApplication
from graph_gui import GraphGUI


def test_basic_functionality():
    """Тестирует базовую функциональность"""
    app = QApplication(sys.argv)
    window = GraphGUI()
    
    # Проверяем, что граф инициализирован
    assert window.graph_logic.vertex_count == 3, "Граф должен быть инициализирован с 3 вершинами"
    
    # Проверяем матрицу смежности
    matrix = window.graph_logic.get_adjacency_matrix()
    assert len(matrix) == 3, "Матрица должна иметь 3 строки"
    assert all(len(row) == 3 for row in matrix), "Все строки матрицы должны иметь 3 элемента"
    
    print("✓ Базовая инициализация работает корректно")
    
    # Тестируем алгоритм Дейкстры
    # Добавляем рёбра для тестирования
    window.graph_logic.add_edge(0, 1, 5.0)
    window.graph_logic.add_edge(1, 2, 3.0)
    window.graph_logic.add_edge(0, 2, 10.0)
    
    # Ищем кратчайший путь от 0 до 2
    distance, path = window.graph_logic.dijkstra(0, 2)
    assert distance == 8.0, f"Ожидалось расстояние 8.0, получено {distance}"
    assert path == [0, 1, 2], f"Ожидался путь [0, 1, 2], получен {path}"
    
    print("✓ Алгоритм Дейкстры работает корректно")
    
    # Тестируем проверку отрицательных циклов
    has_negative = window.graph_logic.has_negative_cycles()
    assert not has_negative, "В тестовом графе не должно быть отрицательных циклов"
    
    print("✓ Проверка отрицательных циклов работает корректно")
    
    print("\n🎉 Все тесты пройдены успешно!")
    
    # Показываем окно для визуальной проверки
    window.show()
    return app, window


if __name__ == "__main__":
    try:
        app, window = test_basic_functionality()
        print("\nПриложение запущено. Закройте окно для завершения тестирования.")
        sys.exit(app.exec_())
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        sys.exit(1)


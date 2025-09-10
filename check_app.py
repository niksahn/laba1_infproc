#!/usr/bin/env python3
"""
Простая проверка работы приложения
"""

def test_imports():
    """Проверяем импорты"""
    try:
        from graph_logic import GraphLogic
        from graph_gui import GraphGUI
        print("✓ Импорты работают корректно")
        return True
    except Exception as e:
        print(f"❌ Ошибка импорта: {e}")
        return False

def test_graph_logic():
    """Проверяем логику графа"""
    try:
        from graph_logic import GraphLogic
        
        graph = GraphLogic()
        graph.set_vertex_count(3)
        
        # Добавляем рёбра
        graph.add_edge(0, 1, 5.0)
        graph.add_edge(1, 2, 3.0)
        graph.add_edge(0, 2, 10.0)
        
        # Тестируем алгоритм Дейкстры
        distance, path = graph.dijkstra(0, 2)
        
        if distance == 8.0 and path == [0, 1, 2]:
            print("✓ Алгоритм Дейкстры работает корректно")
            return True
        else:
            print(f"❌ Неверный результат: distance={distance}, path={path}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка в логике графа: {e}")
        return False

def main():
    """Главная функция проверки"""
    print("Проверка приложения...")
    print("=" * 40)
    
    success = True
    
    if not test_imports():
        success = False
        
    if not test_graph_logic():
        success = False
    
    print("=" * 40)
    if success:
        print("🎉 Все проверки пройдены успешно!")
        print("Приложение готово к использованию.")
    else:
        print("❌ Обнаружены ошибки!")
    
    return success

if __name__ == "__main__":
    main()


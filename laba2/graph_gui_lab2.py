import sys
import math
from typing import List, Tuple, Optional, Dict
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QGridLayout, QLabel, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, 
                             QMessageBox, QMenu, QAction, QSpinBox, QTextEdit,
                             QSplitter, QGroupBox, QFrame, QDoubleSpinBox,
                             QStyledItemDelegate, QDialog, QDialogButtonBox,
                             QComboBox, QFormLayout, QTabWidget, QScrollArea)
from PyQt5.QtCore import Qt, QPoint, pyqtSignal
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPolygonF, QDoubleValidator
from graph_logic_lab2 import GraphLogicLab2
from common import BaseGraphCanvas, DoubleValidatorDelegate


class GraphCanvas(BaseGraphCanvas):
    """Виджет для отображения и редактирования графа для лабораторной работы 2"""
    
    def __init__(self, parent=None):
        super().__init__(parent)


class GraphGUILab2(QMainWindow):
    """Главное окно приложения для лабораторной работы 2"""
    
    def __init__(self):
        super().__init__()
        self.graph_canvas = None
        self.graph_logic = GraphLogicLab2()
        self.init_ui()
        
    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        self.setWindowTitle("Лабораторная работа 2: Алгоритмы Дейкстры и Флойда - Сравнение алгоритмов")
        self.setGeometry(100, 100, 1200, 800)
        
        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Основной layout
        main_layout = QHBoxLayout(central_widget)
        
        # Создаём разделитель
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Левая панель - управление
        left_panel = self.create_control_panel()
        splitter.addWidget(left_panel)
        
        # Правая панель - визуализация графа
        self.graph_canvas = GraphCanvas()
        self.graph_canvas.set_graph_logic(self.graph_logic)
        self.graph_canvas.vertex_clicked.connect(self.on_vertex_clicked)
        self.graph_canvas.graph_changed.connect(self.on_graph_changed)
        self.graph_canvas.start_vertex_selected.connect(self.on_start_vertex_selected)
        self.graph_canvas.end_vertex_selected.connect(self.on_end_vertex_selected)
        splitter.addWidget(self.graph_canvas)
        
        # Устанавливаем пропорции
        splitter.setSizes([400, 800])
        
    def create_control_panel(self) -> QWidget:
        """Создаёт панель управления"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Создаём вкладки
        tab_widget = QTabWidget()
        
        # Вкладка настроек графа
        graph_tab = self.create_graph_tab()
        tab_widget.addTab(graph_tab, "Настройки графа")
        
        # Вкладка поиска пути
        path_tab = self.create_path_tab()
        tab_widget.addTab(path_tab, "Поиск пути")
        
        # Вкладка сравнения алгоритмов
        comparison_tab = self.create_comparison_tab()
        tab_widget.addTab(comparison_tab, "Сравнение алгоритмов")
        
        layout.addWidget(tab_widget)
        
        return panel
        
    def create_graph_tab(self) -> QWidget:
        """Создаёт вкладку настроек графа"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Группа настроек графа
        graph_group = QGroupBox("Настройки графа")
        graph_layout = QVBoxLayout(graph_group)
        
        # Количество вершин
        vertex_layout = QHBoxLayout()
        vertex_layout.addWidget(QLabel("Количество вершин:"))
        self.vertex_count_spin = QSpinBox()
        self.vertex_count_spin.setRange(1, 10)
        self.vertex_count_spin.setValue(3)
        self.vertex_count_spin.valueChanged.connect(self.on_vertex_count_changed)
        vertex_layout.addWidget(self.vertex_count_spin)
        graph_layout.addLayout(vertex_layout)
        
        # Кнопка обновления
        update_btn = QPushButton("Обновить граф")
        update_btn.clicked.connect(self.update_graph)
        graph_layout.addWidget(update_btn)
        
        layout.addWidget(graph_group)
        
        # Группа матрицы смежности
        matrix_group = QGroupBox("Матрица смежности")
        matrix_layout = QVBoxLayout(matrix_group)
        
        self.matrix_table = QTableWidget()
        self.matrix_table.setMaximumHeight(200)
        self.matrix_table.setItemDelegate(DoubleValidatorDelegate())
        matrix_layout.addWidget(self.matrix_table)
        
        # Кнопки управления матрицей
        button_layout = QHBoxLayout()
        
        apply_matrix_btn = QPushButton("Применить матрицу")
        apply_matrix_btn.clicked.connect(self.apply_matrix)
        button_layout.addWidget(apply_matrix_btn)
        
        random_matrix_btn = QPushButton("Случайное заполнение")
        random_matrix_btn.clicked.connect(self.fill_random_matrix)
        button_layout.addWidget(random_matrix_btn)
        
        matrix_layout.addLayout(button_layout)
        
        layout.addWidget(matrix_group)
        
        # Группа информации
        info_group = QGroupBox("Информация")
        info_layout = QVBoxLayout(info_group)
        
        self.info_text = QTextEdit()
        self.info_text.setMaximumHeight(150)
        self.info_text.setReadOnly(True)
        info_layout.addWidget(self.info_text)
        
        layout.addWidget(info_group)
        
        # Инициализируем граф и таблицу
        self.graph_logic.set_vertex_count(3)  # Начальное количество вершин
        self.update_matrix_table()
        self.update_info()
        
        return tab
        
    def create_path_tab(self) -> QWidget:
        """Создаёт вкладку поиска пути"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Группа поиска пути
        path_group = QGroupBox("Поиск кратчайшего пути")
        path_layout = QVBoxLayout(path_group)
        
        # Выбор вершин
        start_layout = QHBoxLayout()
        start_layout.addWidget(QLabel("Начальная вершина:"))
        self.start_vertex_spin = QSpinBox()
        self.start_vertex_spin.setRange(0, 9)
        self.start_vertex_spin.valueChanged.connect(self.on_start_vertex_changed)
        start_layout.addWidget(self.start_vertex_spin)
        path_layout.addLayout(start_layout)
        
        end_layout = QHBoxLayout()
        end_layout.addWidget(QLabel("Конечная вершина:"))
        self.end_vertex_spin = QSpinBox()
        self.end_vertex_spin.setRange(0, 9)
        self.end_vertex_spin.valueChanged.connect(self.on_end_vertex_changed)
        end_layout.addWidget(self.end_vertex_spin)
        path_layout.addLayout(end_layout)
        
        # Кнопки поиска
        button_layout = QHBoxLayout()
        
        find_path_dijkstra_btn = QPushButton("Дейкстра")
        find_path_dijkstra_btn.clicked.connect(self.find_shortest_path_dijkstra)
        button_layout.addWidget(find_path_dijkstra_btn)
        
        find_path_floyd_btn = QPushButton("Флойд")
        find_path_floyd_btn.clicked.connect(self.find_shortest_path_floyd)
        button_layout.addWidget(find_path_floyd_btn)
        
        path_layout.addLayout(button_layout)
        
        # Результат
        self.result_text = QTextEdit()
        self.result_text.setMaximumHeight(150)
        self.result_text.setReadOnly(True)
        path_layout.addWidget(self.result_text)
        
        layout.addWidget(path_group)
        
        return tab
        
    def create_comparison_tab(self) -> QWidget:
        """Создаёт вкладку сравнения алгоритмов"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Группа сравнения алгоритмов
        comparison_group = QGroupBox("Сравнение алгоритмов")
        comparison_layout = QVBoxLayout(comparison_group)
        
        # Кнопка сравнения
        compare_btn = QPushButton("Сравнить алгоритмы")
        compare_btn.clicked.connect(self.compare_algorithms)
        comparison_layout.addWidget(compare_btn)
        
        # Результаты сравнения
        self.comparison_text = QTextEdit()
        self.comparison_text.setReadOnly(True)
        comparison_layout.addWidget(self.comparison_text)
        
        layout.addWidget(comparison_group)
        
        # Группа результатов алгоритма Дейкстры
        dijkstra_group = QGroupBox("Результаты алгоритма Дейкстры")
        dijkstra_layout = QVBoxLayout(dijkstra_group)
        
        self.dijkstra_results_text = QTextEdit()
        self.dijkstra_results_text.setMaximumHeight(200)
        self.dijkstra_results_text.setReadOnly(True)
        dijkstra_layout.addWidget(self.dijkstra_results_text)
        
        layout.addWidget(dijkstra_group)
        
        # Группа результатов алгоритма Флойда
        floyd_group = QGroupBox("Результаты алгоритма Флойда")
        floyd_layout = QVBoxLayout(floyd_group)
        
        self.floyd_results_text = QTextEdit()
        self.floyd_results_text.setMaximumHeight(200)
        self.floyd_results_text.setReadOnly(True)
        floyd_layout.addWidget(self.floyd_results_text)
        
        layout.addWidget(floyd_group)
        
        return tab
        
    def on_vertex_count_changed(self, count: int):
        """Обработка изменения количества вершин"""
        self.graph_logic.set_vertex_count(count)
        self.update_matrix_table()
        self.update_vertex_spinners()
        self.graph_canvas.update_vertex_positions()
        self.graph_canvas.update()
        
    def update_graph(self):
        """Обновляет граф"""
        count = self.vertex_count_spin.value()
        self.graph_logic.set_vertex_count(count)
        self.update_matrix_table()
        self.update_vertex_spinners()
        self.graph_canvas.update_vertex_positions()
        self.graph_canvas.update()
        self.update_info()
        
    def update_matrix_table(self):
        """Обновляет таблицу матрицы смежности"""
        count = self.graph_logic.vertex_count
        self.matrix_table.setRowCount(count)
        self.matrix_table.setColumnCount(count)
        
        # Заголовки
        self.matrix_table.setHorizontalHeaderLabels([str(i) for i in range(count)])
        self.matrix_table.setVerticalHeaderLabels([str(i) for i in range(count)])
        
        # Заполняем таблицу
        for i in range(count):
            for j in range(count):
                value = self.graph_logic.adjacency_matrix[i][j]
                item = QTableWidgetItem(str(int(value)) if value == int(value) else str(value))
                self.matrix_table.setItem(i, j, item)
                
    def apply_matrix(self):
        """Применяет матрицу из таблицы"""
        try:
            count = self.graph_logic.vertex_count
            if count == 0:
                QMessageBox.warning(self, "Ошибка", "Сначала установите количество вершин!")
                return
                
            matrix = []
            for i in range(count):
                row = []
                for j in range(count):
                    item = self.matrix_table.item(i, j)
                    if item is None or item.text().strip() == "":
                        value = 0.0
                    else:
                        text = item.text().strip()
                        if text == "":
                            value = 0.0
                        else:
                            value = float(text)
                    row.append(value)
                matrix.append(row)
            
            self.graph_logic.set_adjacency_matrix(matrix)
            self.graph_canvas.update()
            self.update_info()
            QMessageBox.information(self, "Успех", "Матрица успешно применена!")
            
        except ValueError as e:
            QMessageBox.warning(self, "Ошибка", f"Неверный формат числа в матрице: {e}")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при применении матрицы: {e}")
            
    def fill_random_matrix(self):
        """Заполняет матрицу случайными значениями"""
        if self.graph_logic.vertex_count == 0:
            QMessageBox.warning(self, "Ошибка", "Сначала установите количество вершин!")
            return
            
        # Заполняем матрицу случайными значениями
        self.graph_logic.fill_random_matrix()
        
        # Обновляем таблицу
        self.update_matrix_table()
        
        # Обновляем визуализацию
        self.graph_canvas.update()
        self.update_info()
        
        QMessageBox.information(self, "Успех", "Матрица заполнена случайными значениями!")
            
    def update_vertex_spinners(self):
        """Обновляет спиннеры выбора вершин"""
        count = self.graph_logic.vertex_count
        self.start_vertex_spin.setRange(0, count - 1)
        self.end_vertex_spin.setRange(0, count - 1)
        
    def on_vertex_clicked(self, vertex: int):
        """Обработка клика по вершине"""
        # Если вершина уже выбрана как начальная, снимаем выбор
        if self.graph_canvas.start_vertex == vertex:
            self.graph_canvas.set_start_vertex(None)
            self.start_vertex_spin.setValue(0)
        # Если вершина уже выбрана как конечная, снимаем выбор
        elif self.graph_canvas.end_vertex == vertex:
            self.graph_canvas.set_end_vertex(None)
            self.end_vertex_spin.setValue(0)
        # Иначе выбираем как начальную вершину
        else:
            self.graph_canvas.set_start_vertex(vertex)
            self.start_vertex_spin.setValue(vertex)
            
    def on_graph_changed(self):
        """Обработка изменений в графе"""
        self.update_matrix_table()
        self.update_vertex_spinners()
        self.update_info()
        
    def on_start_vertex_changed(self, vertex: int):
        """Обработка изменения начальной вершины в спиннере"""
        self.graph_canvas.set_start_vertex(vertex)
        
    def on_end_vertex_changed(self, vertex: int):
        """Обработка изменения конечной вершины в спиннере"""
        self.graph_canvas.set_end_vertex(vertex)
        
    def on_start_vertex_selected(self, vertex: int):
        """Обработка выбора начальной вершины через контекстное меню"""
        self.start_vertex_spin.setValue(vertex)
        
    def on_end_vertex_selected(self, vertex: int):
        """Обработка выбора конечной вершины через контекстное меню"""
        self.end_vertex_spin.setValue(vertex)
            
    def find_shortest_path_dijkstra(self):
        """Находит кратчайший путь используя алгоритм Дейкстры"""
        start = self.start_vertex_spin.value()
        end = self.end_vertex_spin.value()
        
        if start == end:
            self.result_text.setText("Начальная и конечная вершины одинаковы!")
            return
            
        # Проверяем наличие отрицательных циклов
        if self.graph_logic.has_negative_cycles():
            self.result_text.setText("В графе есть циклы с отрицательным весом!")
            return
            
        # Ищем кратчайший путь
        distance, path = self.graph_logic.dijkstra(start, end)
        
        if distance is None:
            self.result_text.setText("Путь между вершинами не существует!")
            self.graph_canvas.set_shortest_path([])
        else:
            result = f"Алгоритм Дейкстры:\nКратчайший путь: {path}\nДлина пути: {distance}"
            self.result_text.setText(result)
            self.graph_canvas.set_shortest_path(path)
            
        self.graph_canvas.update()
        
    def find_shortest_path_floyd(self):
        """Находит кратчайший путь используя алгоритм Флойда"""
        start = self.start_vertex_spin.value()
        end = self.end_vertex_spin.value()
        
        if start == end:
            self.result_text.setText("Начальная и конечная вершины одинаковы!")
            return
            
        # Проверяем наличие отрицательных циклов
        if self.graph_logic.has_negative_cycles():
            self.result_text.setText("В графе есть циклы с отрицательным весом!")
            return
            
        # Ищем кратчайший путь
        dist, next_vertex = self.graph_logic.floyd_warshall()
        path = self.graph_logic.reconstruct_path_floyd(start, end, next_vertex)
        
        if path is None or dist[start][end] == math.inf:
            self.result_text.setText("Путь между вершинами не существует!")
            self.graph_canvas.set_shortest_path([])
        else:
            result = f"Алгоритм Флойда:\nКратчайший путь: {path}\nДлина пути: {dist[start][end]}"
            self.result_text.setText(result)
            self.graph_canvas.set_shortest_path(path)
            
        self.graph_canvas.update()
        
    def compare_algorithms(self):
        """Сравнивает алгоритмы Дейкстры и Флойда"""
        # Проверяем наличие отрицательных циклов
        if self.graph_logic.has_negative_cycles():
            self.comparison_text.setText("В графе есть циклы с отрицательным весом!")
            return
            
        # Выполняем сравнение
        comparison_result = self.graph_logic.compare_algorithms()
        
        # Формируем текст результатов
        comparison_text = f"Сравнение алгоритмов:\n\n"
        comparison_text += f"Время выполнения алгоритма Дейкстры: {comparison_result['dijkstra_time']:.6f} секунд\n"
        comparison_text += f"Время выполнения алгоритма Флойда: {comparison_result['floyd_time']:.6f} секунд\n"
        comparison_text += f"Разница во времени: {comparison_result['time_difference']:.6f} секунд\n"
        comparison_text += f"Быстрее: {comparison_result['faster_algorithm']}\n\n"
        
        self.comparison_text.setText(comparison_text)
        
        # Обновляем результаты алгоритма Дейкстры
        dijkstra_text = "Результаты алгоритма Дейкстры:\n\n"
        for result in comparison_result['dijkstra_results']:
            if result['distance'] is not None:
                dijkstra_text += f"{result['start']} -> {result['end']}: {result['path']} (длина: {result['distance']})\n"
            else:
                dijkstra_text += f"{result['start']} -> {result['end']}: путь не существует\n"
        
        self.dijkstra_results_text.setText(dijkstra_text)
        
        # Обновляем результаты алгоритма Флойда
        floyd_text = "Результаты алгоритма Флойда:\n\n"
        for result in comparison_result['floyd_results']:
            if result['distance'] is not None:
                floyd_text += f"{result['start']} -> {result['end']}: {result['path']} (длина: {result['distance']})\n"
            else:
                floyd_text += f"{result['start']} -> {result['end']}: путь не существует\n"
        
        self.floyd_results_text.setText(floyd_text)
        
    def update_info(self):
        """Обновляет информацию о графе"""
        info = self.graph_logic.get_graph_info()
        info_text = f"Количество вершин: {info['vertex_count']}\n"
        info_text += f"Отрицательные циклы: {'Да' if info['has_negative_cycles'] else 'Нет'}\n"
        info_text += f"Матрица смежности:\n"
        
        for i, row in enumerate(info['adjacency_matrix']):
            info_text += f"  {i}: {row}\n"
            
        self.info_text.setText(info_text)


def main():
    app = QApplication(sys.argv)
    window = GraphGUILab2()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

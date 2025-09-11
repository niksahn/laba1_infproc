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


class DoubleValidatorDelegate(QStyledItemDelegate):
    """Делегат для валидации ввода чисел в таблице"""
    
    def createEditor(self, parent, option, index):
        editor = QLineEdit(parent)
        validator = QDoubleValidator(-999.0, 999.0, 2)
        validator.setNotation(QDoubleValidator.StandardNotation)
        editor.setValidator(validator)
        return editor


class AddEdgeDialog(QDialog):
    """Диалог добавления ребра"""
    
    def __init__(self, vertex_count, parent=None):
        super().__init__(parent)
        self.vertex_count = vertex_count
        self.setWindowTitle("Добавить ребро")
        self.setModal(True)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout(self)
        
        self.from_vertex = QComboBox()
        self.from_vertex.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("От вершины:", self.from_vertex)
        
        self.to_vertex = QComboBox()
        self.to_vertex.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("К вершине:", self.to_vertex)
        
        self.weight_input = QLineEdit()
        self.weight_input.setText("1.0")
        validator = QDoubleValidator(0.01, 999.0, 2)
        self.weight_input.setValidator(validator)
        layout.addRow("Вес:", self.weight_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_data(self):
        return (int(self.from_vertex.currentText()), 
                int(self.to_vertex.currentText()), 
                float(self.weight_input.text()))


class RemoveVertexDialog(QDialog):
    """Диалог удаления вершины"""
    
    def __init__(self, vertex_count, parent=None):
        super().__init__(parent)
        self.vertex_count = vertex_count
        self.setWindowTitle("Удалить вершину")
        self.setModal(True)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout(self)
        
        self.vertex_combo = QComboBox()
        self.vertex_combo.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("Вершина для удаления:", self.vertex_combo)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_vertex(self):
        return int(self.vertex_combo.currentText())


class RemoveEdgeDialog(QDialog):
    """Диалог удаления ребра"""
    
    def __init__(self, vertex_count, parent=None):
        super().__init__(parent)
        self.vertex_count = vertex_count
        self.setWindowTitle("Удалить ребро")
        self.setModal(True)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout(self)
        
        self.from_vertex = QComboBox()
        self.from_vertex.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("От вершины:", self.from_vertex)
        
        self.to_vertex = QComboBox()
        self.to_vertex.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("К вершине:", self.to_vertex)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_data(self):
        return (int(self.from_vertex.currentText()), 
                int(self.to_vertex.currentText()))


class ChangeWeightDialog(QDialog):
    """Диалог изменения веса ребра"""
    
    def __init__(self, vertex_count, parent=None):
        super().__init__(parent)
        self.vertex_count = vertex_count
        self.setWindowTitle("Изменить вес ребра")
        self.setModal(True)
        self.init_ui()
        
    def init_ui(self):
        layout = QFormLayout(self)
        
        self.from_vertex = QComboBox()
        self.from_vertex.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("От вершины:", self.from_vertex)
        
        self.to_vertex = QComboBox()
        self.to_vertex.addItems([str(i) for i in range(self.vertex_count)])
        layout.addRow("К вершине:", self.to_vertex)
        
        self.weight_input = QLineEdit()
        self.weight_input.setText("1.0")
        validator = QDoubleValidator(0.01, 999.0, 2)
        self.weight_input.setValidator(validator)
        layout.addRow("Новый вес:", self.weight_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_data(self):
        return (int(self.from_vertex.currentText()), 
                int(self.to_vertex.currentText()), 
                float(self.weight_input.text()))


class GraphCanvas(QWidget):
    """Виджет для отображения и редактирования графа"""
    
    vertex_clicked = pyqtSignal(int)
    edge_clicked = pyqtSignal(int, int)
    graph_changed = pyqtSignal()  # Сигнал об изменении графа
    start_vertex_selected = pyqtSignal(int)  # Сигнал выбора начальной вершины
    end_vertex_selected = pyqtSignal(int)  # Сигнал выбора конечной вершины
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.graph_logic = None
        self.vertex_positions = {}  # Позиции вершин на экране
        self.selected_vertices = []  # Выбранные вершины
        self.start_vertex = None
        self.end_vertex = None
        self.shortest_path = []
        self.dragged_vertex = None
        self.vertex_radius = 20
        self.setMinimumSize(400, 300)
        self.setMouseTracking(True)
        
    def set_graph_logic(self, graph_logic: GraphLogicLab2):
        """Устанавливает объект логики графа"""
        self.graph_logic = graph_logic
        self.update_vertex_positions()
        self.update()
        
    def update_vertex_positions(self):
        """Обновляет позиции вершин в круговом расположении"""
        if not self.graph_logic or self.graph_logic.vertex_count == 0:
            return
            
        center_x = self.width() // 2
        center_y = self.height() // 2
        radius = min(center_x, center_y) - 50
        
        for i in range(self.graph_logic.vertex_count):
            angle = 2 * math.pi * i / self.graph_logic.vertex_count
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            self.vertex_positions[i] = QPoint(int(x), int(y))
            
    def paintEvent(self, event):
        """Отрисовка графа"""
        if not self.graph_logic:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Рисуем рёбра
        self.draw_edges(painter)
        
        # Рисуем вершины
        self.draw_vertices(painter)
        
    def draw_edges(self, painter: QPainter):
        """Отрисовка рёбер графа"""
        if not self.graph_logic:
            return
            
        for i in range(self.graph_logic.vertex_count):
            for j in range(self.graph_logic.vertex_count):
                weight = self.graph_logic.adjacency_matrix[i][j]
                if weight > 0:
                    pos1 = self.vertex_positions.get(i)
                    pos2 = self.vertex_positions.get(j)
                    
                    if pos1 and pos2:
                        # Определяем цвет ребра
                        pen_color = QColor(100, 100, 100)
                        if (i, j) in [(self.shortest_path[k], self.shortest_path[k+1]) 
                                    for k in range(len(self.shortest_path)-1)]:
                            pen_color = QColor(255, 0, 0)  # Красный для кратчайшего пути
                            
                        painter.setPen(QPen(pen_color, 2))
                        
                        # Рисуем стрелку
                        self.draw_arrow(painter, pos1, pos2)
                        
                        # Рисуем вес ребра
                        mid_x = (pos1.x() + pos2.x()) // 2
                        mid_y = (pos1.y() + pos2.y()) // 2
                        painter.setPen(QPen(QColor(0, 0, 0), 1))
                        painter.drawText(mid_x, mid_y, str(int(weight)))
                        
    def draw_arrow(self, painter: QPainter, start: QPoint, end: QPoint):
        """Отрисовка стрелки между вершинами"""
        # Вычисляем направление
        dx = end.x() - start.x()
        dy = end.y() - start.y()
        length = math.sqrt(dx*dx + dy*dy)
        
        if length == 0:
            return
            
        # Нормализуем
        dx /= length
        dy /= length
        
        # Учитываем радиус вершины
        start_x = start.x() + dx * self.vertex_radius
        start_y = start.y() + dy * self.vertex_radius
        end_x = end.x() - dx * self.vertex_radius
        end_y = end.y() - dy * self.vertex_radius
        
        # Рисуем линию
        painter.drawLine(int(start_x), int(start_y), int(end_x), int(end_y))
        
        # Рисуем наконечник стрелки
        arrow_length = 10
        arrow_angle = math.pi / 6
        
        # Вычисляем точки наконечника
        angle1 = math.atan2(dy, dx) + arrow_angle
        angle2 = math.atan2(dy, dx) - arrow_angle
        
        x1 = end_x - arrow_length * math.cos(angle1)
        y1 = end_y - arrow_length * math.sin(angle1)
        x2 = end_x - arrow_length * math.cos(angle2)
        y2 = end_y - arrow_length * math.sin(angle2)
        
        # Рисуем наконечник
        arrow_points = QPolygonF([
            QPoint(end_x, end_y),
            QPoint(x1, y1),
            QPoint(x2, y2)
        ])
        painter.drawPolygon(arrow_points)
        
    def draw_vertices(self, painter: QPainter):
        """Отрисовка вершин графа"""
        if not self.graph_logic:
            return
            
        for i in range(self.graph_logic.vertex_count):
            pos = self.vertex_positions.get(i)
            if not pos:
                continue
                
            # Определяем цвет вершины
            if i == self.start_vertex:
                color = QColor(0, 255, 0)  # Зелёный для начальной
            elif i == self.end_vertex:
                color = QColor(255, 0, 0)  # Красный для конечной
            elif i in self.selected_vertices:
                color = QColor(255, 255, 0)  # Жёлтый для выбранных
            else:
                color = QColor(100, 150, 255)  # Синий по умолчанию
                
            # Рисуем круг
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor(0, 0, 0), 2))
            painter.drawEllipse(pos.x() - self.vertex_radius, 
                              pos.y() - self.vertex_radius,
                              2 * self.vertex_radius, 
                              2 * self.vertex_radius)
            
            # Рисуем номер вершины
            painter.setPen(QPen(QColor(0, 0, 0), 1))
            painter.setFont(QFont("Arial", 12, QFont.Bold))
            painter.drawText(pos.x() - 5, pos.y() + 5, str(i))
            
    def mousePressEvent(self, event):
        """Обработка нажатий мыши"""
        if event.button() == Qt.LeftButton:
            vertex = self.get_vertex_at_position(event.pos())
            if vertex is not None:
                self.dragged_vertex = vertex
                self.vertex_clicked.emit(vertex)
                
        elif event.button() == Qt.RightButton:
            self.show_context_menu(event.pos())
            
    def mouseMoveEvent(self, event):
        """Обработка движения мыши для перетаскивания"""
        if event.buttons() & Qt.LeftButton and self.dragged_vertex is not None:
            self.vertex_positions[self.dragged_vertex] = event.pos()
            self.update()
            
    def mouseReleaseEvent(self, event):
        """Обработка отпускания мыши"""
        self.dragged_vertex = None
        
    def get_vertex_at_position(self, pos: QPoint) -> Optional[int]:
        """Возвращает номер вершины в указанной позиции"""
        for vertex, vertex_pos in self.vertex_positions.items():
            distance = math.sqrt((pos.x() - vertex_pos.x())**2 + 
                               (pos.y() - vertex_pos.y())**2)
            if distance <= self.vertex_radius:
                return vertex
        return None
        
    def show_context_menu(self, pos: QPoint):
        """Показывает контекстное меню"""
        menu = QMenu(self)
        
        # Проверяем, кликнули ли по вершине
        vertex = self.get_vertex_at_position(pos)
        
        if vertex is not None:
            # Меню для вершины
            if self.start_vertex != vertex and self.end_vertex != vertex:
                set_start_action = QAction("Установить как начальную вершину", self)
                set_start_action.triggered.connect(lambda: self.set_as_start_vertex(vertex))
                menu.addAction(set_start_action)
                
                set_end_action = QAction("Установить как конечную вершину", self)
                set_end_action.triggered.connect(lambda: self.set_as_end_vertex(vertex))
                menu.addAction(set_end_action)
                
            menu.addSeparator()
        
        # Общие операции с графом
        add_vertex_action = QAction("Добавить вершину", self)
        add_vertex_action.triggered.connect(lambda: self.add_vertex())
        menu.addAction(add_vertex_action)
        
        if self.graph_logic and self.graph_logic.vertex_count > 0:
            add_edge_action = QAction("Добавить ребро", self)
            add_edge_action.triggered.connect(lambda: self.add_edge_dialog())
            menu.addAction(add_edge_action)
            
            remove_vertex_action = QAction("Удалить вершину", self)
            remove_vertex_action.triggered.connect(lambda: self.remove_vertex_dialog())
            menu.addAction(remove_vertex_action)
            
            remove_edge_action = QAction("Удалить ребро", self)
            remove_edge_action.triggered.connect(lambda: self.remove_edge_dialog())
            menu.addAction(remove_edge_action)
            
            change_weight_action = QAction("Изменить вес ребра", self)
            change_weight_action.triggered.connect(lambda: self.change_weight_dialog())
            menu.addAction(change_weight_action)
            
        menu.exec_(self.mapToGlobal(pos))
        
    def set_as_start_vertex(self, vertex: int):
        """Устанавливает вершину как начальную"""
        self.start_vertex = vertex
        self.start_vertex_selected.emit(vertex)
        self.update()
        
    def set_as_end_vertex(self, vertex: int):
        """Устанавливает вершину как конечную"""
        self.end_vertex = vertex
        self.end_vertex_selected.emit(vertex)
        self.update()
        
    def add_vertex(self):
        """Добавляет новую вершину"""
        if self.graph_logic and self.graph_logic.vertex_count < 10:
            self.graph_logic.set_vertex_count(self.graph_logic.vertex_count + 1)
            self.update_vertex_positions()
            self.graph_changed.emit()
            self.update()
            
    def add_edge_dialog(self):
        """Диалог добавления ребра"""
        if not self.graph_logic or self.graph_logic.vertex_count == 0:
            return
            
        dialog = AddEdgeDialog(self.graph_logic.vertex_count, self)
        if dialog.exec_() == QDialog.Accepted:
            from_vertex, to_vertex, weight = dialog.get_data()
            if from_vertex != to_vertex:
                self.graph_logic.add_edge(from_vertex, to_vertex, weight)
                self.graph_changed.emit()
                self.update()
            else:
                QMessageBox.warning(self, "Ошибка", "Нельзя создать ребро от вершины к самой себе!")
        
    def remove_vertex_dialog(self):
        """Диалог удаления вершины"""
        if not self.graph_logic or self.graph_logic.vertex_count <= 1:
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить вершину! Должна остаться хотя бы одна вершина.")
            return
            
        dialog = RemoveVertexDialog(self.graph_logic.vertex_count, self)
        if dialog.exec_() == QDialog.Accepted:
            vertex_to_remove = dialog.get_vertex()
            # Создаём новую матрицу без удаляемой вершины
            new_count = self.graph_logic.vertex_count - 1
            new_matrix = []
            
            for i in range(self.graph_logic.vertex_count):
                if i == vertex_to_remove:
                    continue
                row = []
                for j in range(self.graph_logic.vertex_count):
                    if j == vertex_to_remove:
                        continue
                    row.append(self.graph_logic.adjacency_matrix[i][j])
                new_matrix.append(row)
            
            # Обновляем граф
            self.graph_logic.set_vertex_count(new_count)
            self.graph_logic.set_adjacency_matrix(new_matrix)
            
            # Обновляем позиции вершин
            self.update_vertex_positions()
            self.graph_changed.emit()
            self.update()
        
    def remove_edge_dialog(self):
        """Диалог удаления ребра"""
        if not self.graph_logic or self.graph_logic.vertex_count == 0:
            return
            
        dialog = RemoveEdgeDialog(self.graph_logic.vertex_count, self)
        if dialog.exec_() == QDialog.Accepted:
            from_vertex, to_vertex = dialog.get_data()
            self.graph_logic.remove_edge(from_vertex, to_vertex)
            self.graph_changed.emit()
            self.update()
        
    def change_weight_dialog(self):
        """Диалог изменения веса ребра"""
        if not self.graph_logic or self.graph_logic.vertex_count == 0:
            return
            
        dialog = ChangeWeightDialog(self.graph_logic.vertex_count, self)
        if dialog.exec_() == QDialog.Accepted:
            from_vertex, to_vertex, weight = dialog.get_data()
            if from_vertex != to_vertex:
                self.graph_logic.update_edge_weight(from_vertex, to_vertex, weight)
                self.graph_changed.emit()
                self.update()
            else:
                QMessageBox.warning(self, "Ошибка", "Нельзя изменить вес ребра от вершины к самой себе!")
        
    def set_start_vertex(self, vertex: Optional[int]):
        """Устанавливает начальную вершину"""
        self.start_vertex = vertex
        self.update()
        
    def set_end_vertex(self, vertex: Optional[int]):
        """Устанавливает конечную вершину"""
        self.end_vertex = vertex
        self.update()
        
    def set_shortest_path(self, path: List[int]):
        """Устанавливает кратчайший путь для выделения"""
        self.shortest_path = path
        self.update()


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
        
        # Кнопка применения матрицы
        apply_matrix_btn = QPushButton("Применить матрицу")
        apply_matrix_btn.clicked.connect(self.apply_matrix)
        matrix_layout.addWidget(apply_matrix_btn)
        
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

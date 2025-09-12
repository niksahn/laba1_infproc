import json
import sys
import math
import time
import random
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


class BaseGraphLogic:


    def __init__(self):
        self.vertices = []
        self.incidence_matrix = []
        self.adjacency_matrix = []
        self.vertex_count = 0

    """Базовый класс для работы с графом"""

    def a(self, i, m, count):
        # Проверяем, существует ли элемент в текущей матрице
        if m < len(self.adjacency_matrix) and i < len(self.adjacency_matrix[m]):
            return self.adjacency_matrix[m][i]
        else:
            return 0  # Возвращаем 0 для новых элементов

    def set_vertex_count(self, count: int) -> None:
        """Устанавливает количество вершин и инициализирует матрицы"""
        if count < 1 or count > 10:
            raise ValueError("Количество вершин должно быть от 1 до 10")

        currentCount = self.vertex_count
        self.vertex_count = count
        self.vertices = list(range(count))

        # Создаем новую матрицу нужного размера
        new_matrix = []

        # Копируем существующие строки
        for m in range(count):
            new_row = []
            # Копируем существующие значения
            for i in range(count):
                if m < currentCount and i < currentCount:
                    new_row.append(self.adjacency_matrix[m][i])
                else:
                    new_row.append(0)  # Заполняем новые позиции нулями
            new_matrix.append(new_row)

        self.adjacency_matrix = new_matrix

    def add_edge(self, from_vertex: int, to_vertex: int, weight: float) -> None:
        """Добавляет ребро в граф"""
        if 0 <= from_vertex < self.vertex_count and 0 <= to_vertex < self.vertex_count:
            self.adjacency_matrix[from_vertex][to_vertex] = weight

    def remove_edge(self, from_vertex: int, to_vertex: int) -> None:
        """Удаляет ребро из графа"""
        if 0 <= from_vertex < self.vertex_count and 0 <= to_vertex < self.vertex_count:
            self.adjacency_matrix[from_vertex][to_vertex] = 0

    def update_edge_weight(self, from_vertex: int, to_vertex: int, weight: float) -> None:
        """Обновляет вес ребра"""
        if 0 <= from_vertex < self.vertex_count and 0 <= to_vertex < self.vertex_count:
            self.adjacency_matrix[from_vertex][to_vertex] = weight

    def get_adjacency_matrix(self) -> List[List[float]]:
        """Возвращает матрицу смежности"""
        return self.adjacency_matrix

    def set_adjacency_matrix(self, matrix: List[List[float]]) -> None:
        """Устанавливает матрицу смежности"""
        if not matrix:
            raise ValueError("Матрица не может быть пустой")
        if len(matrix) != self.vertex_count:
            raise ValueError(
                f"Количество строк матрицы ({len(matrix)}) должно соответствовать количеству вершин ({self.vertex_count})")
        for i, row in enumerate(matrix):
            if len(row) != self.vertex_count:
                raise ValueError(
                    f"Количество элементов в строке {i} ({len(row)}) должно соответствовать количеству вершин ({self.vertex_count})")
        self.adjacency_matrix = matrix

    def dijkstra(self, start: int, end: int) -> Tuple[Optional[float], Optional[List[int]]]:
        """
        Алгоритм Дейкстры для поиска кратчайшего пути
        
        Args:
            start: начальная вершина
            end: конечная вершина
            
        Returns:
            Tuple[длина_пути, список_вершин] или (None, None) если путь не найден
        """
        if start < 0 or start >= self.vertex_count or end < 0 or end >= self.vertex_count:
            return None, None

        if start == end:
            return 0, [start]

        # Инициализация
        distances = [math.inf] * self.vertex_count
        distances[start] = 0
        previous = [-1] * self.vertex_count
        visited = [False] * self.vertex_count

        # Основной цикл алгоритма Дейкстры
        for _ in range(self.vertex_count):
            # Находим вершину с минимальным расстоянием
            min_dist = math.inf
            current = -1

            for v in range(self.vertex_count):
                if not visited[v] and distances[v] < min_dist:
                    min_dist = distances[v]
                    current = v

            if current == -1 or current == end:
                break

            visited[current] = True

            # Обновляем расстояния до соседних вершин
            for neighbor in range(self.vertex_count):
                if (not visited[neighbor] and
                        self.adjacency_matrix[current][neighbor] > 0):

                    new_dist = distances[current] + self.adjacency_matrix[current][neighbor]
                    if new_dist < distances[neighbor]:
                        distances[neighbor] = new_dist
                        previous[neighbor] = current

        # Восстанавливаем путь
        if distances[end] == math.inf:
            return None, None

        path = []
        current = end
        while current != -1:
            path.append(current)
            current = previous[current]
        path.reverse()

        return distances[end], path

    def has_negative_cycles(self) -> bool:
        """Проверяет наличие циклов с отрицательным весом (алгоритм Флойда-Уоршелла)"""
        dist = [[math.inf] * self.vertex_count for _ in range(self.vertex_count)]

        # Инициализация
        for i in range(self.vertex_count):
            for j in range(self.vertex_count):
                if i == j:
                    dist[i][j] = 0
                elif self.adjacency_matrix[i][j] != 0:
                    dist[i][j] = self.adjacency_matrix[i][j]

        # Алгоритм Флойда-Уоршелла
        for k in range(self.vertex_count):
            for i in range(self.vertex_count):
                for j in range(self.vertex_count):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]

        # Проверяем наличие отрицательных циклов
        for i in range(self.vertex_count):
            if dist[i][i] < 0:
                return True

        return False

    def fill_random_matrix(self, min_weight: float = 0.1, max_weight: float = 10.0,
                           edge_probability: float = 0.3) -> None:
        """
        Заполняет матрицу смежности случайными значениями
        
        Args:
            min_weight: минимальный вес ребра
            max_weight: максимальный вес ребра
            edge_probability: вероятность существования ребра между вершинами (0.0 - 1.0)
        """
        if self.vertex_count == 0:
            return

        # Очищаем матрицу
        self.adjacency_matrix = [[0 for _ in range(self.vertex_count)] for _ in range(self.vertex_count)]

        # Заполняем случайными значениями
        for i in range(self.vertex_count):
            for j in range(self.vertex_count):
                if i != j:  # Не создаём петли (ребро от вершины к самой себе)
                    if random.random() < edge_probability:
                        weight = round(random.uniform(min_weight, max_weight), 2)
                        self.adjacency_matrix[i][j] = weight

    def get_graph_info(self) -> Dict:
        """Возвращает информацию о графе"""
        return {
            'vertex_count': self.vertex_count,
            'adjacency_matrix': self.adjacency_matrix,
            'has_negative_cycles': self.has_negative_cycles()
        }

    def matrixToFile(self):
        with open('data.json', 'w') as f:
            json.dump(self.adjacency_matrix, f, indent=4)

    def matrixFromFile(self) -> None:
        with open('data.json', 'r') as f:
            mas = json.load(f)
            count = len(mas[0])
            """Устанавливает количество вершин и инициализирует матрицы"""
            if count < 1 or count > 10:
                raise ValueError("Количество вершин должно быть от 1 до 10")
            self.vertex_count = count
            self.vertices = list(range(count))
            # Инициализируем матрицу инцидентности (вершины x рёбра)
            # Для простоты будем использовать матрицу смежности
            self.adjacency_matrix = mas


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


class BaseGraphCanvas(QWidget):
    """Базовый виджет для отображения и редактирования графа"""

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

    def set_graph_logic(self, graph_logic):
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
                        if (i, j) in [(self.shortest_path[k], self.shortest_path[k + 1])
                                      for k in range(len(self.shortest_path) - 1)]:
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
        length = math.sqrt(dx * dx + dy * dy)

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
            distance = math.sqrt((pos.x() - vertex_pos.x()) ** 2 +
                                 (pos.y() - vertex_pos.y()) ** 2)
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

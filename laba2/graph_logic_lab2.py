import sys
from typing import List, Tuple, Optional, Dict
import math
import time


class GraphLogicLab2:
    """Класс для реализации алгоритмов Дейкстры и Флойда (Лабораторная работа 2)"""
    
    def __init__(self):
        self.vertices = []
        self.incidence_matrix = []
        self.adjacency_matrix = []
        self.vertex_count = 0
        
    def set_vertex_count(self, count: int) -> None:
        """Устанавливает количество вершин и инициализирует матрицы"""
        if count < 1 or count > 10:
            raise ValueError("Количество вершин должно быть от 1 до 10")
        
        self.vertex_count = count
        self.vertices = list(range(count))
        
        # Инициализируем матрицу инцидентности (вершины x рёбра)
        # Для простоты будем использовать матрицу смежности
        self.adjacency_matrix = [[0 for _ in range(count)] for _ in range(count)]
        self.incidence_matrix = [[0 for _ in range(count * (count - 1))] for _ in range(count)]
        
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
            raise ValueError(f"Количество строк матрицы ({len(matrix)}) должно соответствовать количеству вершин ({self.vertex_count})")
        for i, row in enumerate(matrix):
            if len(row) != self.vertex_count:
                raise ValueError(f"Количество элементов в строке {i} ({len(row)}) должно соответствовать количеству вершин ({self.vertex_count})")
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
        
    def floyd_warshall(self) -> Tuple[List[List[float]], List[List[int]]]:
        """
        Алгоритм Флойда-Уоршелла для поиска кратчайших путей между всеми парами вершин
        
        Returns:
            Tuple[матрица_расстояний, матрица_предшественников]
        """
        # Инициализация матрицы расстояний
        dist = [[math.inf] * self.vertex_count for _ in range(self.vertex_count)]
        next_vertex = [[-1] * self.vertex_count for _ in range(self.vertex_count)]
        
        # Заполняем начальные значения
        for i in range(self.vertex_count):
            for j in range(self.vertex_count):
                if i == j:
                    dist[i][j] = 0
                elif self.adjacency_matrix[i][j] != 0:
                    dist[i][j] = self.adjacency_matrix[i][j]
                    next_vertex[i][j] = j
        
        # Основной алгоритм Флойда-Уоршелла
        for k in range(self.vertex_count):
            for i in range(self.vertex_count):
                for j in range(self.vertex_count):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_vertex[i][j] = next_vertex[i][k]
        
        return dist, next_vertex
        
    def reconstruct_path_floyd(self, start: int, end: int, next_vertex: List[List[int]]) -> Optional[List[int]]:
        """
        Восстанавливает путь между вершинами start и end используя матрицу next_vertex
        
        Args:
            start: начальная вершина
            end: конечная вершина
            next_vertex: матрица предшественников из алгоритма Флойда
            
        Returns:
            Список вершин пути или None если путь не существует
        """
        if next_vertex[start][end] == -1:
            return None
            
        path = [start]
        current = start
        while current != end:
            current = next_vertex[current][end]
            path.append(current)
            
        return path
        
    def find_all_pairs_dijkstra(self) -> List[Dict]:
        """
        Находит кратчайшие пути между всеми парами вершин используя n-кратное применение алгоритма Дейкстры
        
        Returns:
            Список словарей с информацией о путях
        """
        results = []
        
        for start in range(self.vertex_count):
            for end in range(self.vertex_count):
                if start != end:
                    distance, path = self.dijkstra(start, end)
                    if distance is not None:
                        results.append({
                            'start': start,
                            'end': end,
                            'distance': distance,
                            'path': path
                        })
                    else:
                        results.append({
                            'start': start,
                            'end': end,
                            'distance': None,
                            'path': None
                        })
        
        return results
        
    def find_all_pairs_floyd(self) -> List[Dict]:
        """
        Находит кратчайшие пути между всеми парами вершин используя алгоритм Флойда
        
        Returns:
            Список словарей с информацией о путях
        """
        dist, next_vertex = self.floyd_warshall()
        results = []
        
        for start in range(self.vertex_count):
            for end in range(self.vertex_count):
                if start != end:
                    if dist[start][end] != math.inf:
                        path = self.reconstruct_path_floyd(start, end, next_vertex)
                        results.append({
                            'start': start,
                            'end': end,
                            'distance': dist[start][end],
                            'path': path
                        })
                    else:
                        results.append({
                            'start': start,
                            'end': end,
                            'distance': None,
                            'path': None
                        })
        
        return results
        
    def compare_algorithms(self) -> Dict:
        """
        Сравнивает время выполнения алгоритмов Дейкстры и Флойда
        
        Returns:
            Словарь с результатами сравнения
        """
        # Измеряем время выполнения алгоритма Дейкстры
        start_time = time.time()
        dijkstra_results = self.find_all_pairs_dijkstra()
        dijkstra_time = time.time() - start_time
        
        # Измеряем время выполнения алгоритма Флойда
        start_time = time.time()
        floyd_results = self.find_all_pairs_floyd()
        floyd_time = time.time() - start_time
        
        return {
            'dijkstra_results': dijkstra_results,
            'floyd_results': floyd_results,
            'dijkstra_time': dijkstra_time,
            'floyd_time': floyd_time,
            'time_difference': abs(dijkstra_time - floyd_time),
            'faster_algorithm': 'Дейкстра' if dijkstra_time < floyd_time else 'Флойд'
        }
        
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
        
    def get_graph_info(self) -> Dict:
        """Возвращает информацию о графе"""
        return {
            'vertex_count': self.vertex_count,
            'adjacency_matrix': self.adjacency_matrix,
            'has_negative_cycles': self.has_negative_cycles()
        }

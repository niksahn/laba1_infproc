import math
import time
from typing import List, Tuple, Optional, Dict
from common import BaseGraphLogic


class GraphLogicLab2(BaseGraphLogic):
    """Класс для реализации алгоритмов Дейкстры и Флойда (Лабораторная работа 2)"""
    
    def __init__(self):
        super().__init__()
        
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

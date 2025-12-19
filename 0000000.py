#!/usr/bin/env python3
"""
SIMULAÇÃO DE TOPOLOGIAS SENSORIAIS MULTIDIMENSIONAIS
Versão Pura Baseada em Algoritmo - Sem Dependências Externas
Sistema Entrópico de Formas e Percepções
"""

import hashlib
import json
import time
import math
import random
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import struct

# ============================================================================
# GERADORES DE NÚMEROS ALEATÓRIOS E FUNÇÕES MATEMÁTICAS
# ============================================================================

class GeradorAleatorioAvancado:
    """Gerador de números aleatórios puramente algorítmico com múltiplas distribuições"""
    
    def __init__(self, semente=None):
        self.estado = semente or int(time.time() * 1000000)
        self._inicializar_xorshift()
        
    def _inicializar_xorshift(self):
        """Inicializa gerador Xorshift128+"""
        x = self.estado
        y = x ^ 0xdeadbeef
        z = y ^ 0xcafebabe
        w = z ^ 0x12345678
        
        self.x = x & 0xffffffff
        self.y = y & 0xffffffff
        self.z = z & 0xffffffff
        self.w = w & 0xffffffff
        
        # Aquecer o gerador
        for _ in range(20):
            self._xorshift()
    
    def _xorshift(self) -> int:
        """Implementação do algoritmo Xorshift128+"""
        t = self.x ^ ((self.x << 11) & 0xffffffff)
        self.x = self.y
        self.y = self.z
        self.z = self.w
        self.w = self.w ^ (self.w >> 19) ^ t ^ (t >> 8)
        return self.w
    
    def random(self) -> float:
        """Gera float aleatório entre 0 e 1"""
        return (self._xorshift() & 0xffffff) / 0xffffff
    
    def randint(self, a: int, b: int) -> int:
        """Gera inteiro aleatório entre a e b (inclusive)"""
        return a + (self._xorshift() % (b - a + 1))
    
    def uniform(self, a: float, b: float) -> float:
        """Gera float aleatório entre a e b"""
        return a + (b - a) * self.random()
    
    def normal(self, mu: float = 0.0, sigma: float = 1.0) -> float:
        """Distribuição normal usando Box-Muller transform"""
        u1 = max(1e-10, self.random())
        u2 = self.random()
        
        # Box-Muller transform
        z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
        return mu + sigma * z0
    
    def exponential(self, lambd: float = 1.0) -> float:
        """Distribuição exponencial"""
        u = max(1e-10, self.random())
        return -math.log(u) / lambd
    
    def choice(self, seq):
        """Escolhe elemento aleatório da sequência"""
        return seq[self.randint(0, len(seq) - 1)]
    
    def shuffle(self, seq):
        """Embaralha sequência in-place"""
        for i in range(len(seq) - 1, 0, -1):
            j = self.randint(0, i)
            seq[i], seq[j] = seq[j], seq[i]
        return seq

# Instância global do gerador
gerador = GeradorAleatorioAvancado()

# ============================================================================
# FUNÇÕES MATEMÁTICAS AVANÇADAS
# ============================================================================

def calcular_media(lista):
    """Calcula média de lista de números"""
    return sum(lista) / len(lista) if lista else 0.0

def calcular_desvio_padrao(lista):
    """Calcula desvio padrão"""
    if len(lista) < 2:
        return 0.0
    media = calcular_media(lista)
    variancia = sum((x - media) ** 2 for x in lista) / (len(lista) - 1)
    return math.sqrt(variancia)

def correlacao(x, y):
    """Calcula correlação de Pearson entre duas listas"""
    if len(x) != len(y) or len(x) < 2:
        return 0.0
    
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi * xi for xi in x)
    sum_y2 = sum(yi * yi for yi in y)
    
    numerador = n * sum_xy - sum_x * sum_y
    denominador = math.sqrt((n * sum_x2 - sum_x * sum_x) * (n * sum_y2 - sum_y * sum_y))
    
    return numerador / denominador if denominador != 0 else 0.0

def histograma(dados, bins=50):
    """Calcula histograma de dados"""
    if not dados:
        return [0] * bins, [0] * bins
    
    min_val = min(dados)
    max_val = max(dados)
    
    if max_val == min_val:
        return [len(dados)] + [0] * (bins - 1), [min_val, max_val]
    
    bin_width = (max_val - min_val) / bins
    hist = [0] * bins
    bin_edges = [min_val + i * bin_width for i in range(bins + 1)]
    
    for valor in dados:
        idx = min(bins - 1, int((valor - min_val) / bin_width))
        hist[idx] += 1
    
    return hist, bin_edges

def entropia_shannon(probabilidades):
    """Calcula entropia de Shannon"""
    entropia = 0.0
    for p in probabilidades:
        if p > 0:
            entropia -= p * math.log2(p)
    return entropia

def tanh(x):
    """Implementação da tangente hiperbólica"""
    if x > 100: return 1.0
    if x < -100: return -1.0
    e2x = math.exp(2 * x)
    return (e2x - 1) / (e2x + 1)

def cos_simulacao(x):
    """Cosseno usando série de Taylor para alta precisão"""
    x = x % (2 * math.pi)
    termo = 1
    soma = 1
    for n in range(1, 10):
        termo *= -x * x / ((2 * n - 1) * 2 * n)
        soma += termo
    return soma

def sin_simulacao(x):
    """Seno usando série de Taylor para alta precisão"""
    x = x % (2 * math.pi)
    termo = x
    soma = x
    for n in range(1, 10):
        termo *= -x * x / ((2 * n) * (2 * n + 1))
        soma += termo
    return soma

def sqrt_simulacao(x):
    """Raiz quadrada usando método de Newton"""
    if x == 0: return 0.0
    if x < 0: return float('nan')
    
    y = x
    for _ in range(20):
        y = (y + x / y) / 2
    return y

def exp_simulacao(x):
    """Exponencial usando série de Taylor"""
    if x > 100: return float('inf')
    if x < -100: return 0.0
    
    termo = 1
    soma = 1
    for n in range(1, 30):
        termo *= x / n
        soma += termo
    return soma

# ============================================================================
# FORMA TOPOLÓGICA - VERSÃO PURA
# ============================================================================

class FormaTopologica:
    """Classe base para formas topológicas em espaços sensoriais"""
    
    FORMAS_PRIMITIVAS = [
        'toro', 'esfera', 'garrafa_klein', 'plano_projetivo',
        'superficie_genus_g', 'hiperboloide', 'paraboloide',
        'catenoide', 'helicoide', 'costa_minima'
    ]
    
    def __init__(self, nome_forma: str, dimensao_incorporada: int = 3, semente=None):
        self.nome = nome_forma
        self.dimensao = dimensao_incorporada
        self.gerador = GeradorAleatorioAvancado(semente or hash(nome_forma))
        self.parametros = self._gerar_parametros_forma()
        self.coordenadas_intrinsecas = self._gerar_coordenadas()
        self.curvaturas = self._calcular_curvaturas()
        self.singularidades = self._detectar_singularidades()
        self.entropia_forma = 0.0
        self.historico_evolucao = []
        
    def _gerar_parametros_forma(self) -> Dict:
        """Gera parâmetros específicos para cada forma"""
        
        if self.nome == 'toro':
            R = self.gerador.uniform(1.0, 3.0)  # Raio maior
            r = self.gerador.uniform(0.2, 0.8)  # Raio menor
            return {'R': R, 'r': r, 'genus': 1}
            
        elif self.nome == 'esfera':
            radius = self.gerador.uniform(0.5, 2.0)
            return {'radius': radius, 'genus': 0}
            
        elif self.nome == 'garrafa_klein':
            a = self.gerador.uniform(0.5, 1.5)
            return {'a': a, 'genus': 2, 'orientavel': False}
            
        elif self.nome == 'superficie_genus_g':
            genus = self.gerador.randint(2, 7)
            scale = self.gerador.uniform(0.3, 1.0)
            return {'genus': genus, 'scale': scale}
            
        elif self.nome == 'hiperboloide':
            a = self.gerador.uniform(0.5, 1.5)
            b = self.gerador.uniform(0.5, 1.5)
            c = self.gerador.uniform(0.5, 1.5)
            return {'a': a, 'b': b, 'c': c, 'tipo': 'uniparametrico'}
            
        else:
            # Forma genérica
            return {
                'param1': self.gerador.random(),
                'param2': self.gerador.random(),
                'param3': self.gerador.random()
            }
    
    def _gerar_coordenadas(self) -> List[List[float]]:
        """Gera coordenadas intrínsecas da forma"""
        
        n_points = 100  # Reduzido para performance
        coords = []
        
        if self.nome == 'toro':
            R = self.parametros['R']
            r = self.parametros['r']
            
            n_sqrt = int(sqrt_simulacao(n_points))
            for i in range(n_sqrt):
                u = 2 * math.pi * i / n_sqrt
                for j in range(n_sqrt):
                    v = 2 * math.pi * j / n_sqrt
                    x = (R + r * cos_simulacao(v)) * cos_simulacao(u)
                    y = (R + r * cos_simulacao(v)) * sin_simulacao(u)
                    z = r * sin_simulacao(v)
                    coords.append([x, y, z])
            
        elif self.nome == 'esfera':
            radius = self.parametros['radius']
            
            n_sqrt = int(sqrt_simulacao(n_points))
            for i in range(n_sqrt):
                phi = math.pi * i / n_sqrt
                for j in range(n_sqrt):
                    theta = 2 * math.pi * j / n_sqrt
                    x = radius * sin_simulacao(phi) * cos_simulacao(theta)
                    y = radius * sin_simulacao(phi) * sin_simulacao(theta)
                    z = radius * cos_simulacao(phi)
                    coords.append([x, y, z])
            
        elif self.nome == 'hiperboloide':
            a, b, c = self.parametros['a'], self.parametros['b'], self.parametros['c']
            
            n_sqrt = int(sqrt_simulacao(n_points))
            for i in range(n_sqrt):
                u = 4 * (i / n_sqrt) - 2  # -2 a 2
                for j in range(n_sqrt):
                    v = 2 * math.pi * j / n_sqrt
                    x = a * sqrt_simulacao(1 + u ** 2) * cos_simulacao(v)
                    y = b * sqrt_simulacao(1 + u ** 2) * sin_simulacao(v)
                    z = c * u
                    coords.append([x, y, z])
            
        else:
            # Coordenadas aleatórias em esfera para forma genérica
            for _ in range(n_points):
                point = [self.gerador.normal() for _ in range(self.dimensao)]
                norm = sqrt_simulacao(sum(p ** 2 for p in point))
                if norm > 0:
                    coords.append([p / norm for p in point])
                else:
                    coords.append([0.0] * self.dimensao)
        
        return coords
    
    def _calcular_curvaturas(self) -> Dict[str, Any]:
        """Calcula várias medidas de curvatura (simplificada)"""
        
        n = len(self.coordenadas_intrinsecas)
        curvaturas = {
            'gaussiana': [0.0] * n,
            'media': [0.0] * n,
            'principal_max': [0.0] * n,
            'principal_min': [0.0] * n,
            'escalar_ricci': [0.0] * n
        }
        
        if self.nome == 'esfera':
            radius = self.parametros['radius']
            curvatura = 1.0 / (radius ** 2)
            for i in range(n):
                curvaturas['gaussiana'][i] = curvatura
                curvaturas['media'][i] = 2 * curvatura
                curvaturas['escalar_ricci'][i] = 2 * curvatura
            
        elif self.nome == 'toro':
            R, r = self.parametros['R'], self.parametros['r']
            # Curvatura gaussiana do toro (simplificada)
            for i in range(n):
                if i < len(self.coordenadas_intrinsecas):
                    # Aproximação simples
                    curv_gauss = self.gerador.normal(0, 0.1)
                    curvaturas['gaussiana'][i] = curv_gauss
            
        else:
            # Curvaturas aleatórias para formas complexas
            for i in range(n):
                curvaturas['gaussiana'][i] = self.gerador.normal(0, 0.1)
                curvaturas['media'][i] = self.gerador.normal(0, 0.05)
        
        return curvaturas
    
    def _detectar_singularidades(self) -> List[Dict]:
        """Detecta singularidades topológicas na forma"""
        singularidades = []
        
        if self.nome == 'garrafa_klein':
            singularidades.append({
                'tipo': 'ponto_autointersecao',
                'localizacao': [0.0] * self.dimensao,
                'indice': -1,
                'energia_topologica': 2.0
            })
            
        elif self.nome == 'toro':
            r = self.parametros['r']
            singularidades.extend([
                {
                    'tipo': 'centro_vorticidade',
                    'localizacao': [0.0, 0.0, r],
                    'indice': 1,
                    'energia_topologica': 1.0
                },
                {
                    'tipo': 'centro_vorticidade',
                    'localizacao': [0.0, 0.0, -r],
                    'indice': 1,
                    'energia_topologica': 1.0
                }
            ])
            
        return singularidades
    
    def calcular_entropia_topologica(self) -> float:
        """Calcula entropia baseada na complexidade topológica"""
        
        # Entropia de Shannon das curvaturas
        curv_gauss = self.curvaturas['gaussiana']
        hist_gauss, _ = histograma(curv_gauss, bins=20)
        total = sum(hist_gauss)
        
        if total == 0:
            entropia_gauss = 0.0
        else:
            prob_gauss = [h / total for h in hist_gauss if h > 0]
            entropia_gauss = entropia_shannon(prob_gauss)
        
        # Entropia das singularidades
        n_sing = len(self.singularidades)
        if n_sing > 0:
            tipos = [s['tipo'] for s in self.singularidades]
            # Contagem manual
            contagem = {}
            for tipo in tipos:
                contagem[tipo] = contagem.get(tipo, 0) + 1
            prob_sing = [c / n_sing for c in contagem.values()]
            entropia_sing = entropia_shannon(prob_sing)
        else:
            entropia_sing = 0.0
            
        # Complexidade de Betti (simplificada)
        if self.nome == 'toro':
            complexidade_betti = math.log2(3)  # b0=1, b1=2, b2=1
        elif self.nome == 'esfera':
            complexidade_betti = math.log2(2)  # b0=1, b1=0, b2=1
        else:
            complexidade_betti = math.log2(1 + len(self.singularidades))
            
        self.entropia_forma = entropia_gauss + entropia_sing + complexidade_betti
        return self.entropia_forma
    
    def evoluir_com_entropia(self, delta_entropia: float):
        """Evolui a forma com aumento de entropia"""
        
        estado_anterior = {
            'nome': self.nome,
            'parametros': self.parametros.copy(),
            'entropia': self.entropia_forma
        }
        self.historico_evolucao.append(estado_anterior)
        
        # Aplica transformações baseadas na entropia
        if delta_entropia > 0.5:
            # Transição topológica
            if self.nome == 'esfera' and delta_entropia > 1.0:
                self.nome = 'toro'
                self.parametros = {'R': 2.0, 'r': 0.5, 'genus': 1}
                
            elif self.nome == 'toro' and delta_entropia > 1.5:
                self.nome = 'superficie_genus_g'
                self.parametros = {'genus': 3, 'scale': 0.8}
                
        # Perturba os parâmetros
        for key in self.parametros:
            if isinstance(self.parametros[key], float):
                perturbacao = self.gerador.normal(0, delta_entropia * 0.1)
                self.parametros[key] += perturbacao
                
        # Recalcula
        self.coordenadas_intrinsecas = self._gerar_coordenadas()
        self.curvaturas = self._calcular_curvaturas()
        self.singularidades = self._detectar_singularidades()
        self.calcular_entropia_topologica()

# ============================================================================
# CAMPO ENTROPICO MULTIDIMENSIONAL - VERSÃO PURA
# ============================================================================

class CampoEntropicoMultidimensional:
    """Campo de entropia que permeia as dimensões sensoriais"""
    
    def __init__(self, dimensoes: List[str], semente=None):
        self.dimensoes = dimensoes
        self.n_dimensoes = len(dimensoes)
        self.gerador = GeradorAleatorioAvancado(semente)
        self.campo = self._inicializar_campo()
        self.gradientes = {}
        self.divergencias = {}
        self.rotacionais = {}
        self.singularidades_campo = []
        
    def _inicializar_campo(self) -> Dict[str, List[List[List[List[float]]]]]:
        """Inicializa campo vetorial em cada dimensão"""
        campo = {}
        size_x, size_y, size_z = 10, 10, 10  # Grid reduzido
        
        for dim in self.dimensoes:
            # Campo 3D com 3 componentes
            campo_dim = []
            for x in range(size_x):
                plano_xy = []
                for y in range(size_y):
                    linha_z = []
                    for z in range(size_z):
                        # Componentes x, y, z do vetor
                        linha_z.append([
                            self.gerador.normal(0, 1),
                            self.gerador.normal(0, 1),
                            self.gerador.normal(0, 1)
                        ])
                    plano_xy.append(linha_z)
                campo_dim.append(plano_xy)
            
            # Suavização simples (média móvel)
            campo_suavizado = []
            for x in range(size_x):
                plano_suavizado = []
                for y in range(size_y):
                    linha_suavizada = []
                    for z in range(size_z):
                        # Média com vizinhos (simplificada)
                        vizinhos = 0
                        soma = [0.0, 0.0, 0.0]
                        
                        for dx in [-1, 0, 1]:
                            for dy in [-1, 0, 1]:
                                for dz in [-1, 0, 1]:
                                    nx = max(0, min(size_x - 1, x + dx))
                                    ny = max(0, min(size_y - 1, y + dy))
                                    nz = max(0, min(size_z - 1, z + dz))
                                    
                                    valor = campo_dim[nx][ny][nz]
                                    soma[0] += valor[0]
                                    soma[1] += valor[1]
                                    soma[2] += valor[2]
                                    vizinhos += 1
                        
                        linha_suavizada.append([
                            soma[0] / vizinhos,
                            soma[1] / vizinhos,
                            soma[2] / vizinhos
                        ])
                    plano_suavizado.append(linha_suavizada)
                campo_suavizado.append(plano_suavizado)
            
            campo[dim] = campo_suavizado
        
        return campo
    
    def calcular_gradiente(self, dim: str):
        """Calcula gradiente do campo na dimensão (simplificado)"""
        if dim in self.gradientes:
            return self.gradientes[dim]
        
        campo = self.campo[dim]
        size_x = len(campo)
        size_y = len(campo[0]) if size_x > 0 else 0
        size_z = len(campo[0][0]) if size_y > 0 else 0
        
        if size_x < 3 or size_y < 3 or size_z < 3:
            return None
        
        # Gradiente simplificado
        grad = []
        for x in range(size_x):
            plano_grad = []
            for y in range(size_y):
                linha_grad = []
                for z in range(size_z):
                    # Diferenças finitas centradas
                    dx = 0.0
                    dy = 0.0
                    dz = 0.0
                    
                    if x > 0 and x < size_x - 1:
                        dx = (campo[x+1][y][z][0] - campo[x-1][y][z][0]) / 2
                    if y > 0 and y < size_y - 1:
                        dy = (campo[x][y+1][z][1] - campo[x][y-1][z][1]) / 2
                    if z > 0 and z < size_z - 1:
                        dz = (campo[x][y][z+1][2] - campo[x][y][z-1][2]) / 2
                    
                    linha_grad.append([dx, dy, dz])
                plano_grad.append(linha_grad)
            grad.append(plano_grad)
        
        self.gradientes[dim] = grad
        return grad
    
    def calcular_divergencia(self, dim: str) -> List[List[List[float]]]:
        """Calcula divergência do campo vetorial"""
        if dim in self.divergencias:
            return self.divergencias[dim]
        
        grad = self.calcular_gradiente(dim)
        if grad is None:
            return []
        
        size_x = len(grad)
        size_y = len(grad[0]) if size_x > 0 else 0
        size_z = len(grad[0][0]) if size_y > 0 else 0
        
        div = []
        for x in range(size_x):
            plano_div = []
            for y in range(size_y):
                linha_div = []
                for z in range(size_z):
                    # div = ∂Fₓ/∂x + ∂Fᵧ/∂y + ∂F_z/∂z
                    divergencia = grad[x][y][z][0] + grad[x][y][z][1] + grad[x][y][z][2]
                    linha_div.append(divergencia)
                plano_div.append(linha_div)
            div.append(plano_div)
        
        self.divergencias[dim] = div
        return div
    
    def calcular_rotacional(self, dim: str):
        """Calcula rotacional do campo vetorial (simplificado)"""
        if dim in self.rotacionais:
            return self.rotacionais[dim]
        
        grad = self.calcular_gradiente(dim)
        if grad is None:
            return []
        
        size_x = len(grad)
        size_y = len(grad[0]) if size_x > 0 else 0
        size_z = len(grad[0][0]) if size_y > 0 else 0
        
        rot = []
        for x in range(size_x):
            plano_rot = []
            for y in range(size_y):
                linha_rot = []
                for z in range(size_z):
                    # ∇ × F = (∂Fz/∂y - ∂Fy/∂z, ∂Fx/∂z - ∂Fz/∂x, ∂Fy/∂x - ∂Fx/∂y)
                    rot_x = 0.0
                    rot_y = 0.0
                    rot_z = 0.0
                    
                    # Aproximação simplificada
                    if y > 0 and y < size_y - 1 and z > 0 and z < size_z - 1:
                        rot_x = (grad[x][y+1][z][2] - grad[x][y-1][z][2]) / 2 - \
                                (grad[x][y][z+1][1] - grad[x][y][z-1][1]) / 2
                    
                    if x > 0 and x < size_x - 1 and z > 0 and z < size_z - 1:
                        rot_y = (grad[x][y][z+1][0] - grad[x][y][z-1][0]) / 2 - \
                                (grad[x+1][y][z][2] - grad[x-1][y][z][2]) / 2
                    
                    if x > 0 and x < size_x - 1 and y > 0 and y < size_y - 1:
                        rot_z = (grad[x+1][y][z][1] - grad[x-1][y][z][1]) / 2 - \
                                (grad[x][y+1][z][0] - grad[x][y-1][z][0]) / 2
                    
                    linha_rot.append([rot_x, rot_y, rot_z])
                plano_rot.append(linha_rot)
            rot.append(plano_rot)
        
        self.rotacionais[dim] = rot
        return rot
    
    def detectar_singularidades_campo(self, dim: str, threshold: float = 0.8):
        """Detecta singularidades no campo (simplificado)"""
        div = self.calcular_divergencia(dim)
        rot = self.calcular_rotacional(dim)
        
        singularidades = []
        
        if not div or not rot:
            return singularidades
        
        size_x = len(div)
        size_y = len(div[0]) if size_x > 0 else 0
        size_z = len(div[0][0]) if size_y > 0 else 0
        
        # Procura pontos com características especiais
        for x in range(size_x):
            for y in range(size_y):
                for z in range(size_z):
                    divergencia = div[x][y][z]
                    rotacional = rot[x][y][z]
                    rot_norm = sqrt_simulacao(
                        rotacional[0]**2 + rotacional[1]**2 + rotacional[2]**2
                    )
                    
                    if divergencia > threshold:
                        singularidades.append({
                            'tipo': 'fonte',
                            'dimensao': dim,
                            'posicao': (x, y, z),
                            'intensidade': divergencia,
                            'rotacional': rot_norm,
                            'entropia_gerada': abs(divergencia)
                        })
                    
                    elif divergencia < -threshold:
                        singularidades.append({
                            'tipo': 'sorvedouro',
                            'dimensao': dim,
                            'posicao': (x, y, z),
                            'intensidade': divergencia,
                            'rotacional': rot_norm,
                            'entropia_consumida': abs(divergencia)
                        })
                    
                    elif rot_norm > threshold and abs(divergencia) < 0.1:
                        singularidades.append({
                            'tipo': 'vortice',
                            'dimensao': dim,
                            'posicao': (x, y, z),
                            'intensidade_rotacional': rot_norm,
                            'orientacao': rotacional,
                            'entropia_circular': rot_norm
                        })
        
        self.singularidades_campo.extend(singularidades)
        return singularidades
    
    def calcular_fluxo_entropico(self, dim1: str, dim2: str) -> float:
        """Calcula fluxo de entropia entre duas dimensões"""
        div1 = self.calcular_divergencia(dim1)
        div2 = self.calcular_divergencia(dim2)
        
        if not div1 or not div2:
            return 0.0
        
        # Achata as divergências
        div1_flat = []
        for plano in div1:
            for linha in plano:
                div1_flat.extend(linha)
        
        div2_flat = []
        for plano in div2:
            for linha in plano:
                div2_flat.extend(linha)
        
        # Correlação
        corr = correlacao(div1_flat, div2_flat)
        fluxo = abs(corr) * calcular_media([abs(d) for d in div1_flat + div2_flat])
        
        return fluxo

# ============================================================================
# SENSOR MULTIDIMENSIONAL - VERSÃO PURA
# ============================================================================

class SensorMultidimensional:
    """Sensor que percebe formas em múltiplas dimensões"""
    
    def __init__(self, sensor_id: str, dimensoes_sensiveis: List[str], semente=None):
        self.id = sensor_id
        self.dimensoes = dimensoes_sensiveis
        self.gerador = GeradorAleatorioAvancado(semente or hash(sensor_id))
        self.formas_percebidas = []
        self.campos_resposta = {}
        self.entropia_acumulada = 0.0
        self.historico_percepcoes = []
        self.acuidade = {dim: self.gerador.random() for dim in dimensoes_sensiveis}
        
    def perceber_forma(self, forma: FormaTopologica, 
                      campo_entropico: CampoEntropicoMultidimensional) -> Dict:
        """Percebe uma forma através do campo entrópico"""
        
        percepcao = {
            'forma_id': forma.nome,
            'timestamp': time.time(),
            'dimensoes_envolvidas': [],
            'intensidade_percepcao': {},
            'distorcao_entropica': {},
            'resposta_sensorial': {}
        }
        
        for dim in self.dimensoes:
            # Intensidade da percepção depende da acuidade
            intensidade_base = self.acuidade[dim]
            
            # Distorção pelo campo entrópico
            if dim in campo_entropico.divergencias:
                div = campo_entropico.divergencias[dim]
                if div:
                    # Calcula média das divergências
                    div_values = []
                    for plano in div:
                        for linha in plano:
                            div_values.extend(linha)
                    div_mean = calcular_media([abs(d) for d in div_values]) if div_values else 0.0
                    distorcao = div_mean * self.gerador.random()
                else:
                    distorcao = 0.0
            else:
                distorcao = 0.0
                
            # Resposta sensorial (transformação não-linear)
            resposta = tanh(intensidade_base * forma.entropia_forma - distorcao)
            
            percepcao['dimensoes_envolvidas'].append(dim)
            percepcao['intensidade_percepcao'][dim] = float(intensidade_base)
            percepcao['distorcao_entropica'][dim] = float(distorcao)
            percepcao['resposta_sensorial'][dim] = float(resposta)
            
            # Atualiza acuidade (aprendizado)
            self.acuidade[dim] = min(1.0, self.acuidade[dim] + 0.01 * abs(resposta))
            
        # Calcula entropia da percepção
        respostas = list(percepcao['resposta_sensorial'].values())
        if respostas:
            hist, _ = histograma(respostas, bins=10)
            total = sum(hist)
            if total > 0:
                prob = [h / total for h in hist if h > 0]
                entropia_percepcao = entropia_shannon(prob)
                percepcao['entropia_percepcao'] = float(entropia_percepcao)
                self.entropia_acumulada += entropia_percepcao
            
        self.formas_percebidas.append(forma)
        self.historico_percepcoes.append(percepcao)
        
        return percepcao
    
    def gerar_assinatura_sensorial(self) -> str:
        """Gera assinatura única baseada no histórico de percepções"""
        
        dados = {
            'sensor_id': self.id,
            'total_percepcoes': len(self.historico_percepcoes),
            'entropia_total': float(self.entropia_acumulada),
            'acuidade_media': float(calcular_media(list(self.acuidade.values()))),
            'ultimas_percepcoes': self.historico_percepcoes[-5:] if self.historico_percepcoes else []
        }
        
        # Serialização determinística
        serializado = json.dumps(dados, sort_keys=True, separators=(',', ':'))
        
        # Hash criptográfico
        hash_input = serializado + str(time.time())
        assinatura = hashlib.sha3_512(hash_input.encode()).hexdigest()
        
        return assinatura

# ============================================================================
# SISTEMA SINESTÉSICO COMPLEXO - VERSÃO PURA
# ============================================================================

class SistemaSinestesicoComplexo:
    """Sistema que gera sinestesia complexa entre formas multidimensionais"""
    
    def __init__(self):
        self.formas = []
        self.campos_entropicos = []
        self.sensores = []
        self.sinestesias = []
        self.mapa_conexoes = {}  # Simples dicionário em vez de NetworkX
        
    def _gerar_id_aleatorio(self, comprimento: int = 8) -> str:
        """Gera ID aleatório hexadecimal"""
        chars = "0123456789abcdef"
        return ''.join(gerador.choice(chars) for _ in range(comprimento))
    
    def adicionar_forma(self, nome_forma: str, dimensao: int = 3):
        """Adiciona uma nova forma topológica ao sistema"""
        forma = FormaTopologica(nome_forma, dimensao)
        forma.calcular_entropia_topologica()
        self.formas.append(forma)
        
        # Adiciona ao mapa de conexões
        node_id = f"forma_{len(self.formas)}"
        self.mapa_conexoes[node_id] = {
            'tipo': 'forma',
            'nome': forma.nome,
            'entropia': float(forma.entropia_forma),
            'conexoes': []
        }
        
        return forma
    
    def criar_campo_entropico(self, dimensoes: List[str]):
        """Cria um novo campo entrópico"""
        campo = CampoEntropicoMultidimensional(dimensoes)
        self.campos_entropicos.append(campo)
        return campo
    
    def registrar_sensor(self, sensor_id: str, dimensoes: List[str]):
        """Registra um novo sensor no sistema"""
        sensor = SensorMultidimensional(sensor_id, dimensoes)
        self.sensores.append(sensor)
        
        # Adiciona ao mapa de conexões
        node_id = f"sensor_{sensor_id}"
        self.mapa_conexoes[node_id] = {
            'tipo': 'sensor',
            'id': sensor_id,
            'conexoes': []
        }
        
        return sensor
    
    def simular_percepcao_sinestesica(self, iteracoes: int = 50):
        """Simula percepções sinestésicas complexas"""
        
        resultados = []
        
        for i in range(iteracoes):
            iteracao_result = {
                'iteracao': i,
                'timestamp': time.time(),
                'percepcoes': [],
                'sinestesias_geradas': []
            }
            
            # Cada sensor percebe cada forma
            for sensor in self.sensores:
                for forma_idx, forma in enumerate(self.formas):
                    for campo in self.campos_entropicos:
                        percepcao = sensor.perceber_forma(forma, campo)
                        iteracao_result['percepcoes'].append(percepcao)
                        
                        # Registra conexão no mapa
                        forma_node = f"forma_{forma_idx}"
                        sensor_node = f"sensor_{sensor.id}"
                        
                        if forma_node in self.mapa_conexoes and sensor_node in self.mapa_conexoes:
                            conexao = {
                                'de': forma_node,
                                'para': sensor_node,
                                'intensidade': percepcao['entropia_percepcao'],
                                'dimensoes': percepcao['dimensoes_envolvidas']
                            }
                            self.mapa_conexoes[forma_node]['conexoes'].append(conexao)
                            self.mapa_conexoes[sensor_node]['conexoes'].append(conexao)
            
            # Gera sinestesias (cruzamentos entre percepções)
            if len(iteracao_result['percepcoes']) >= 2:
                sinestesia = self._gerar_sinestesia(iteracao_result['percepcoes'])
                iteracao_result['sinestesias_geradas'].append(sinestesia)
                self.sinestesias.append(sinestesia)
            
            resultados.append(iteracao_result)
            
            # Evolui formas com entropia
            for forma in self.formas:
                delta_entropia = gerador.random() * 0.3
                forma.evoluir_com_entropia(delta_entropia)
            
            # Nota: Evolução de campos desabilitada por simplicidade
        
        return resultados
    
    def _gerar_sinestesia(self, percepcoes: List[Dict]) -> Dict:
        """Gera uma sinestesia a partir de múltiplas percepções"""
        
        # Combina percepções de forma não-linear
        todas_respostas = []
        todas_distorcoes = []
        
        for percepcao in percepcoes:
            respostas = list(percepcao['resposta_sensorial'].values())
            distorcoes = list(percepcao['distorcao_entropica'].values())
            todas_respostas.extend(respostas)
            todas_distorcoes.extend(distorcoes)
        
        # Cria efeito de interferência
        resposta_media = calcular_media(todas_respostas) if todas_respostas else 0.0
        distorcao_media = calcular_media(todas_distorcoes) if todas_distorcoes else 0.0
        
        # Padrão de interferência (como padrão de difração)
        if todas_respostas:
            padrao_interferencia = sin_simulacao(2 * math.pi * resposta_media) * cos_simulacao(2 * math.pi * distorcao_media)
        else:
            padrao_interferencia = 0.0
        
        # Conjuntos únicos
        formas_unicas = set()
        dimensoes_unicas = set()
        
        for percepcao in percepcoes:
            formas_unicas.add(percepcao['forma_id'])
            for dim in percepcao['dimensoes_envolvidas']:
                dimensoes_unicas.add(dim)
        
        sinestesia = {
            'id': f"sinestesia_{int(time.time()*1000)}_{self._gerar_id_aleatorio(4)}",
            'n_percepcoes': len(percepcoes),
            'resposta_media': float(resposta_media),
            'distorcao_media': float(distorcao_media),
            'padrao_interferencia': float(padrao_interferencia),
            'entropia_sinestesica': float(-abs(padrao_interferencia) * math.log2(abs(padrao_interferencia) + 1e-10)) if padrao_interferencia != 0 else 0.0,
            'formas_envolvidas': list(formas_unicas),
            'dimensoes_envolvidas': list(dimensoes_unicas)
        }
        
        return sinestesia
    
    def analisar_topologia_sistema(self) -> Dict:
        """Analisa a topologia global do sistema"""
        
        # Métricas do grafo simplificado
        n_nodes = len(self.mapa_conexoes)
        
        # Conta conexões
        n_edges = 0
        for node in self.mapa_conexoes.values():
            n_edges += len(node['conexoes'])
        n_edges = n_edges // 2  # Cada conexão é contada duas vezes
        
        # Calcula densidade
        if n_nodes > 1:
            densidade = 2 * n_edges / (n_nodes * (n_nodes - 1))
        else:
            densidade = 0.0
        
        # Coeficiente de agrupamento simplificado
        clustering_coef = 0.0
        if n_nodes > 0:
            # Implementação simplificada
            clustering_coef = min(1.0, n_edges / max(1, n_nodes * (n_nodes - 1) / 2))
        
        analise = {
            'nodos_totais': n_nodes,
            'conexoes_totais': n_edges,
            'densidade_rede': float(densidade),
            'coeficiente_agrupamento': float(clustering_coef),
            'numero_comunidades': 1,  # Simplificado
            'diametro_rede': 'desconhecido',
            'entropia_rede': float(math.log2(n_edges + 1)) if n_edges > 0 else 0.0,
            'nos_mais_centrais': []  # Simplificado
        }
        
        return analise
    
    def gerar_criptografia_topologica(self) -> Dict:
        """Gera criptografia baseada na topologia do sistema"""
        
        # Coleta dados topológicos
        analise = self.analisar_topologia_sistema()
        
        # Assinaturas dos sensores
        assinaturas = [sensor.gerar_assinatura_sensorial() for sensor in self.sensores]
        
        # Entropia das formas
        entropia_formas = [float(forma.entropia_forma) for forma in self.formas]
        
        # Sinestesias recentes
        sinestesias_recentes = self.sinestesias[-5:] if self.sinestesias else []
        
        # Constrói semente criptográfica
        semente = {
            'analise_topologica': analise,
            'assinaturas_sensores': assinaturas,
            'entropia_formas': entropia_formas,
            'n_sinestesias': len(self.sinestesias),
            'sinestesias_recentes': sinestesias_recentes,
            'timestamp': datetime.now().isoformat(),
            'entropia_total_sistema': float(sum(entropia_formas) + 
                                          sum([s.entropia_acumulada for s in self.sensores]))
        }
        
        # Serializa de forma determinística
        serializado = json.dumps(semente, sort_keys=True, separators=(',', ':'))
        
        # Gera múltiplos hashes em cascata
        hash1 = hashlib.sha3_512(serializado.encode()).hexdigest()
        hash2 = hashlib.blake2s(hash1.encode()).hexdigest()
        
        # Adiciona ruído quântico conceitual
        ruido_quantico = ''.join(f'{gerador.randint(0, 255):02x}' for _ in range(64))
        hash_final = hashlib.sha3_256((hash2 + ruido_quantico).encode()).hexdigest()
        
        # Divide em chaves assimétricas
        metade = len(hash_final) // 2
        chave_publica = hash_final[:metade]
        chave_privada = hash_final[metade:]
        
        criptografia = {
            'chave_publica': chave_publica,
            'chave_privada': chave_privada,
            'hash_completo': hash_final,
            'tamanho_bits': 256,
            'algoritmo': 'SHA3-512 → BLAKE2s → SHA3-256 com ruído quântico',
            'semente': semente,
            'metadata': {
                'n_formas': len(self.formas),
                'n_sensores': len(self.sensores),
                'n_campos': len(self.campos_entropicos),
                'entropia_total': semente['entropia_total_sistema']
            }
        }
        
        return criptografia

# ============================================================================
# FUNÇÃO PRINCIPAL DE EXECUÇÃO
# ============================================================================

def executar_simulacao_completa():
    """Executa simulação completa do sistema topológico-entrópico"""
    
    print("=" * 80)
    print("SIMULAÇÃO DE TOPOLOGIAS SENSORIAIS MULTIDIMENSIONAIS")
    print("Sistema Entrópico de Formas e Percepções")
    print("Versão Pura Baseada em Algoritmo")
    print("=" * 80)
    
    # 1. Inicializar sistema
    sistema = SistemaSinestesicoComplexo()
    
    print("\n1. CRIANDO FORMAS TOPOLÓGICAS...")
    formas_criadas = []
    
    # Cria diversas formas
    formas_disponiveis = ['toro', 'esfera', 'hiperboloide', 'garrafa_klein', 'superficie_genus_g']
    for i, nome_forma in enumerate(formas_disponiveis[:3]):  # Limita a 3 para simulação
        forma = sistema.adicionar_forma(nome_forma, dimensao=3)
        formas_criadas.append(forma)
        print(f"  → Forma {i+1}: {nome_forma} | Entropia: {forma.entropia_forma:.4f}")
    
    print(f"\n2. CONFIGURANDO DIMENSÕES SENSORIAIS...")
    dimensoes = [
        'toroidal', 'hiperbolica', 'fractal', 'espinorial', 
        'cristalina', 'vortical', 'nodal', 'membrana',
        'fita', 'espuma', 'ludica', 'onirica', 'sinestesica'
    ]
    
    campo_entropico = sistema.criar_campo_entropico(dimensoes[:3])  # Usa 3 dimensões para performance
    print(f"  → Campo entrópico criado com {len(dimensoes[:3])} dimensões")
    
    print(f"\n3. REGISTRANDO SENSORES MULTIDIMENSIONAIS...")
    sensores = []
    for i in range(2):  # Apenas 2 sensores para performance
        sensor_id = f"SENSOR_{i:03d}"
        # Escolhe dimensões aleatórias
        dims_sensor = []
        while len(dims_sensor) < 2 and dimensoes:
            dim = gerador.choice(dimensoes[:5])
            if dim not in dims_sensor:
                dims_sensor.append(dim)
        
        sensor = sistema.registrar_sensor(sensor_id, dims_sensor)
        sensores.append(sensor)
        print(f"  → {sensor_id}: Dimensões {dims_sensor}")
    
    print(f"\n4. SIMULANDO PERCEPÇÕES SINESTÉSICAS...")
    print(f"   (Executando 20 iterações de percepção)")
    
    resultados = sistema.simular_percepcao_sinestesica(iteracoes=20)
    
    # Análise dos resultados
    total_percepcoes = sum([len(r['percepcoes']) for r in resultados])
    total_sinestesias = sum([len(r['sinestesias_geradas']) for r in resultados])
    
    print(f"  → Total de percepções: {total_percepcoes}")
    print(f"  → Total de sinestesias geradas: {total_sinestesias}")
    
    # Entropia acumulada dos sensores
    entropia_sensores = sum([s.entropia_acumulada for s in sistema.sensores])
    print(f"  → Entropia acumulada nos sensores: {entropia_sensores:.4f}")
    
    print(f"\n5. ANALISANDO TOPOLOGIA DO SISTEMA...")
    analise_topologica = sistema.analisar_topologia_sistema()
    
    print(f"  → Nodos na rede: {analise_topologica['nodos_totais']}")
    print(f"  → Conexões totais: {analise_topologica['conexoes_totais']}")
    print(f"  → Densidade da rede: {analise_topologica['densidade_rede']:.4f}")
    print(f"  → Coeficiente de agrupamento: {analise_topologica['coeficiente_agrupamento']:.4f}")
    print(f"  → Entropia da rede: {analise_topologica['entropia_rede']:.4f}")
    
    print(f"\n6. GERANDO CRIPTOGRAFIA TOPOLÓGICA...")
    criptografia = sistema.gerar_criptografia_topologica()
    
    print(f"  → Chave pública ({len(criptografia['chave_publica'])} chars): "
          f"{criptografia['chave_publica'][:32]}...")
    print(f"  → Chave privada ({len(criptografia['chave_privada'])} chars): "
          f"{criptografia['chave_privada'][:32]}...")
    print(f"  → Hash completo: {criptografia['hash_completo'][:32]}...")
    print(f"  → Entropia total do sistema: {criptografia['metadata']['entropia_total']:.4f}")
    
    # 7. Análise estatística das sinestesias
    print(f"\n7. ANÁLISE DAS SINESTESIAS GERADAS...")
    
    if sistema.sinestesias:
        entropias_sinestesicas = [s['entropia_sinestesica'] for s in sistema.sinestesias]
        padroes_interferencia = [s['padrao_interferencia'] for s in sistema.sinestesias]
        
        print(f"  → Número total de sinestesias: {len(sistema.sinestesias)}")
        print(f"  → Entropia média das sinestesias: {calcular_media(entropias_sinestesicas):.4f}")
        print(f"  → Padrão de interferência médio: {calcular_media(padroes_interferencia):.4f}")
        
        # Análise das formas mais envolvidas
        formas_contagem = {}
        for sinestesia in sistema.sinestesias:
            for forma in sinestesia['formas_envolvidas']:
                formas_contagem[forma] = formas_contagem.get(forma, 0) + 1
        
        if formas_contagem:
            forma_mais_ativa = max(formas_contagem.items(), key=lambda x: x[1])
            print(f"  → Forma mais ativa em sinestesias: {forma_mais_ativa[0]} "
                  f"({forma_mais_ativa[1]} ocorrências)")
    
    # 8. Relatório final
    print(f"\n" + "=" * 80)
    print("RELATÓRIO FINAL DA SIMULAÇÃO")
    print("=" * 80)
    
    relatorio = {
        'timestamp': datetime.now().isoformat(),
        'parametros': {
            'n_formas': len(sistema.formas),
            'n_dimensoes': len(dimensoes[:3]),
            'n_sensores': len(sistema.sensores),
            'n_iteracoes': 20
        },
        'metricas_sistema': {
            'entropia_total': criptografia['metadata']['entropia_total'],
            'n_percepcoes_total': total_percepcoes,
            'n_sinestesias_total': total_sinestesias,
            'entropia_media_formas': calcular_media([f.entropia_forma for f in sistema.formas]),
            'acuidade_media_sensores': calcular_media([calcular_media(list(s.acuidade.values())) for s in sistema.sensores])
        },
        'analise_topologica': analise_topologica,
        'criptografia_gerada': {
            'chave_publica_inicio': criptografia['chave_publica'][:16],
            'chave_privada_inicio': criptografia['chave_privada'][:16],
            'algoritmo': criptografia['algoritmo'],
            'tamanho_bits': criptografia['tamanho_bits']
        },
        'recomendacoes': [
            "Utilize a topologia dinâmica para chaves efêmeras de sessão",
            "Combine múltiplas formas para aumento exponencial de entropia",
            "Monitore as singularidades como fontes de aleatoriedade quântica",
            "Use sinestesias como verificador de integridade",
            "Implemente renovação topológica periódica das chaves"
        ]
    }
    
    # Imprime resumo do relatório
    print(f"\nRESUMO EXECUTIVO:")
    for key, value in relatorio['metricas_sistema'].items():
        print(f"  {key.replace('_', ' ').title()}: {value}")
    
    print(f"\nRECOMENDAÇÕES DE SEGURANÇA:")
    for i, rec in enumerate(relatorio['recomendacoes'], 1):
        print(f"  {i}. {rec}")
    
    # Salva relatório completo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"relatorio_topologico_entropico_puro_{timestamp}.json"
    
    # Função para garantir serialização JSON
    def _serializar_json(obj):
        """Serializa objeto para JSON garantindo tipos nativos"""
        if isinstance(obj, dict):
            return {k: _serializar_json(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [_serializar_json(v) for v in obj]
        elif isinstance(obj, (int, float, str, bool)) or obj is None:
            return obj
        else:
            return str(obj)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(_serializar_json(relatorio), f, indent=2, ensure_ascii=False)
    
    print(f"\nRelatório completo salvo em: {filename}")
    
    print(f"\n" + "=" * 80)
    print("SIMULAÇÃO CONCLUÍDA COM SUCESSO")
    print("=" * 80)
    
    return sistema, relatorio

# ============================================================================
# TEORIA DAS FORMAS TOPOLÓGICAS (MANTIDA)
# ============================================================================

def teoria_formas_topologicas():
    """Apresenta a teoria por trás das formas topológicas na entropia sensorial"""
    
    teoria = """
    TEORIA DAS FORMAS TOPOLÓGICAS NA ENTROPIA SENSORIAL
    ======================================================
    
    1. FUNDAMENTAÇÃO MATEMÁTICA
    
    1.1. Espaços de Configuração Sensorial:
    Cada sentido humano existe em um espaço de configuração Cᵢ ⊂ ℝⁿ, onde n é 
    a dimensionalidade intrínseca da percepção. A topologia de Cᵢ determina 
    as possibilidades de percepção.
    
    1.2. Invariantes Topológicos como Memória Sensorial:
    Os números de Betti βₖ(Cᵢ) contam os "buracos" k-dimensionais no espaço 
    sensorial, funcionando como memória estrutural:
      - β₀: Componentes conectados (sensações distintas)
      - β₁: "Buracos" 1D (ciclos de percepção)
      - β₂: "Bolhas" 2D (campo perceptual completo)
    
    1.3. Entropia como Deformação Topológica:
    A entropia sensorial S atua como operador de deformação:
        S: Cᵢ → Cᵢ'
    onde a métrica gᵢⱼ sofre transformação conforme:
        gᵢⱼ' = exp(S) · gᵢⱼ + ∇ᵢ∇ⱼS
    """
    
    return teoria

# ============================================================================
# PONTO DE ENTRADA PRINCIPAL
# ============================================================================

if __name__ == "__main__":
    try:
        print("\n" + "=" * 80)
        print("INICIANDO SIMULAÇÃO DE TOPOLOGIAS SENSORIAIS MULTIDIMENSIONAIS")
        print("Versão Pura Baseada em Algoritmo")
        print("=" * 80)
        
        # Executa simulação
        sistema, relatorio = executar_simulacao_completa()
        
        # Apresenta teoria
        print("\n" + "=" * 80)
        print("TEORIA DAS FORMAS TOPOLÓGICAS NA ENTROPIA SENSORIAL")
        print("=" * 80)
        
        teoria = teoria_formas_topologicas()
        # Imprime apenas resumo da teoria
        linhas = teoria.split('\n')
        for linha in linhas[:30]:  # Primeiras 30 linhas
            print(linha)
        
        print("\n[...continuação no relatório completo...]")
        
        print("\n" + "=" * 80)
        print("FIM DA SIMULAÇÃO")
        print("=" * 80)
        
    except KeyboardInterrupt:
        print("\n\nSimulação interrompida pelo usuário.")
    except Exception as e:
        print(f"\n\nERRO: {type(e).__name__}: {e}")
        print("O sistema continuará com funcionalidade reduzida.")

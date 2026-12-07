"""Núcleo universal do Kanex Snowball: orquestração verificável e separação de memória."""
from .diretor import ETAPAS, DiretorProjeto, PerfilHumano
from .memoria import CAMADAS, GerenciadorMemoria

__all__ = ["ETAPAS", "DiretorProjeto", "PerfilHumano", "CAMADAS", "GerenciadorMemoria"]

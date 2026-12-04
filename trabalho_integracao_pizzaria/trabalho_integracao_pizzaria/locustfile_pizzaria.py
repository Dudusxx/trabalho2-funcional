
import os
import sqlite3
import time
import uuid
from pathlib import Path

from locust import User, between, task, events, LoadTestShape

from pizzaria import PedidoRepository, PizzariaService


# Banco de dados exclusivo para os testes de desempenho.
PASTA = Path(__file__).resolve().parent
BANCO = PASTA / "pizzaria_locust.db"


def preparar_banco():
    """Cria e limpa o banco antes de cada cenário."""

    conexao = sqlite3.connect(BANCO, timeout=30)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome VARCHAR(255)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER REFERENCES clientes(id),
            sabor VARCHAR(255),
            preco DECIMAL,
            status VARCHAR(50)
        )
    """)

    conexao.execute("DELETE FROM pedidos")
    conexao.execute("DELETE FROM clientes")

    conexao.commit()
    conexao.close()


@events.test_start.add_listener
def iniciar_teste(environment, **kwargs):
    preparar_banco()


class UsuarioPizzaria(User):

    wait_time = between(0.2, 0.8)

    def on_start(self):
        self.conexao = sqlite3.connect(
            BANCO,
            timeout=30,
            check_same_thread=False
        )

        self.conexao.execute("PRAGMA busy_timeout=30000")

        repositorio = PedidoRepository(self.conexao)
        self.servico = PizzariaService(repositorio)

    def on_stop(self):
        self.conexao.close()

    @task
    def criar_pedido(self):

        inicio = time.perf_counter()
        erro = None

        try:
            nome = "Cliente_" + uuid.uuid4().hex[:10]

            self.servico.criar_pedido(
                nome,
                "Calabresa",
                39.90
            )

        except Exception as erro_ocorrido:
            erro = erro_ocorrido

        tempo_ms = (time.perf_counter() - inicio) * 1000

        self.environment.events.request.fire(
            request_type="PYTHON",
            name="criar_pedido",
            response_time=tempo_ms,
            response_length=0,
            context={},
            exception=erro
        )


class PerfilPizzaria(LoadTestShape):

    def tick(self):

        tipo = os.getenv("TIPO_TESTE", "carga").lower()
        tempo = self.get_run_time()

        # CARGA: 20 usuários durante 30 segundos.
        if tipo == "carga":
            if tempo < 30:
                return (20, 5)
            return None

        # PICO: sobe para 40 usuários e depois encerra.
        if tipo == "pico":
            if tempo < 20:
                return (40, 10)
            return (0, 40) if tempo < 21 else None

        # ESTRESSE: aumento gradual.
        if tipo == "estresse":
            if tempo < 10:
                return (10, 5)
            if tempo < 20:
                return (20, 5)
            if tempo < 40:
                return (40, 10)
            return None

        # RECUPERAÇÃO: carga alta e posterior redução.
        if tipo == "recuperacao":
            if tempo < 10:
                return (10, 5)
            if tempo < 20:
                return (40, 10)
            if tempo < 40:
                return (10, 5)
            return None

        raise ValueError("Tipo de teste inválido.")

"""
DESAFIO A - Trabalho 2: portal de Matrícula Acadêmica (Selenium + pytest)

Complete conforme o Guia do Aluno (Trabalho 2 > Desafio A): pelo menos 10 casos
especificados (R1 a R7) e pelo menos 8 automatizados aqui.

Sistema: python ../../../app/app.py   (http://localhost:5000/matricula/login)
Executar: pytest -v --html=relatorio.html     ($env:HEADLESS="1" para rodar sem janela)
"""


"""
Testes funcionais do Portal de Matrícula Acadêmica.
Ferramentas: Selenium + pytest.
"""

import json
import urllib.request

import pytest

from pages.matricula_pages import (
    LoginMatriculaPage,
    DisciplinasPage,
    ComprovantePage
)


@pytest.fixture(autouse=True)
def sistema_zerado(base_url):
    """
    Restaura as vagas e apaga as matrículas
    antes de cada teste.
    """
    endereco = f"{base_url}/api/admin/reset"

    requisicao = urllib.request.Request(
        endereco,
        data=b"",
        method="POST"
    )

    with urllib.request.urlopen(requisicao, timeout=10) as resposta:
        assert resposta.status == 200


def fazer_login(driver, base_url, matricula="20260001"):
    """Realiza o login e abre a tela de disciplinas."""
    LoginMatriculaPage(driver, base_url).abrir().entrar(
        matricula,
        "senha123"
    )

    return DisciplinasPage(driver).aguardar_abertura()


# CT01 - Login com dados válidos
def test_ct01_login_valido(driver, base_url):
    disciplinas = fazer_login(driver, base_url)

    assert "/matricula/disciplinas" in driver.current_url
    assert disciplinas is not None


# CT02 - Login com dados inválidos
def test_ct02_login_invalido(driver, base_url):
    login = LoginMatriculaPage(driver, base_url)
    login.abrir()
    login.entrar("20260001", "senha_errada")

    assert "inválidas" in login.mensagem_erro()


# CT03 - Acesso às disciplinas sem login
def test_ct03_acesso_sem_login(driver, base_url):
    driver.get(f"{base_url}/matricula/disciplinas")

    assert driver.current_url.endswith("/matricula/login")


# CT04 - Matrícula sem selecionar disciplinas
def test_ct04_matricula_sem_disciplina(driver, base_url):
    disciplinas = fazer_login(driver, base_url)
    disciplinas.confirmar()

    assert disciplinas.mensagem_erro() == (
        "Selecione ao menos uma disciplina."
    )


# CT05 - Matrícula com uma disciplina
def test_ct05_matricula_com_uma_disciplina(driver, base_url):
    disciplinas = fazer_login(driver, base_url)
    disciplinas.selecionar("ES3")
    disciplinas.confirmar()

    comprovante = ComprovantePage(driver)

    assert "sucesso" in comprovante.mensagem_sucesso().lower()
    assert "ES3" in comprovante.disciplinas_matriculadas()
    assert comprovante.numero_comprovante().startswith("COMP-")


# CT06 - Matrícula com cinco disciplinas
def test_ct06_matricula_com_cinco_disciplinas(driver, base_url):
    disciplinas = fazer_login(driver, base_url)

    disciplinas.selecionar("ES3", "BD2", "IHC", "EMP", "MOB")
    disciplinas.confirmar()

    comprovante = ComprovantePage(driver)

    resultado = comprovante.disciplinas_matriculadas()

    assert "ES3" in resultado
    assert "BD2" in resultado
    assert "IHC" in resultado
    assert "EMP" in resultado
    assert "MOB" in resultado


# CT07 - Tentativa de matrícula com seis disciplinas
def test_ct07_matricula_com_seis_disciplinas(driver, base_url):
    disciplinas = fazer_login(driver, base_url)

    disciplinas.selecionar(
        "ES3", "BD2", "PW2", "IHC", "EMP", "MOB"
    )
    disciplinas.confirmar()

    assert "Máximo de 5 disciplinas" in disciplinas.mensagem_erro()


# CT08 - Tentativa de matrícula com choque de horário
def test_ct08_choque_de_horario(driver, base_url):
    disciplinas = fazer_login(driver, base_url)

    # ES3 e RED ocorrem na segunda-feira às 19h.
    disciplinas.selecionar("ES3", "RED")
    disciplinas.confirmar()

    assert "Choque de horário" in disciplinas.mensagem_erro()


# CT09 - Tentativa de matrícula repetida
def test_ct09_matricula_repetida(driver, base_url):
    disciplinas = fazer_login(driver, base_url)

    # Primeira matrícula
    disciplinas.selecionar("ES3")
    disciplinas.confirmar()

    comprovante = ComprovantePage(driver)
    assert "sucesso" in comprovante.mensagem_sucesso().lower()

    # Tenta fazer uma segunda matrícula com o mesmo aluno
    disciplinas = DisciplinasPage(driver)
    driver.get(f"{base_url}/matricula/disciplinas")
    disciplinas.aguardar_abertura()

    disciplinas.selecionar("BD2")
    disciplinas.confirmar()

    assert "já possui matrícula" in disciplinas.mensagem_erro()


# CT10 - Tentativa de matrícula em disciplina sem vagas
def test_ct10_disciplina_sem_vagas(driver, base_url):
    # Cinco alunos ocupam as cinco vagas de MOB pela API.
    for numero in range(1, 6):
        dados = {
            "aluno": f"2026{numero:04d}",
            "disciplinas": ["MOB"]
        }

        corpo = json.dumps(dados).encode("utf-8")

        requisicao = urllib.request.Request(
            f"{base_url}/api/matriculas",
            data=corpo,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(requisicao, timeout=10) as resposta:
            assert resposta.status == 201

    # O sexto aluno tenta se matricular pela interface.
    disciplinas = fazer_login(
        driver,
        base_url,
        matricula="20260006"
    )

    disciplinas.selecionar("MOB")
    disciplinas.confirmar()

    assert "Vagas esgotadas" in disciplinas.mensagem_erro()
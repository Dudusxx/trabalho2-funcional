"""Page Objects do portal de Matrícula Acadêmica - DESAFIO A (complete).

Telas: /matricula/login, /matricula/disciplinas e o comprovante.
Localizadores disponíveis (inspecione com F12 para confirmar):
  login:        #matricula, #senha, #btn-entrar, #mensagem-erro
  disciplinas:  #tabela-disciplinas, #chk-<CODIGO> (ex.: #chk-ES3), #btn-confirmar,
                #mensagem-erro, [data-testid='disc-<CODIGO>'] .vagas
  comprovante:  #mensagem-sucesso, #comprovante, #disciplinas-matriculadas
Modelo: ../../../solucao-professor/python/pages/
"""


from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginMatriculaPage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 5)

    def abrir(self):
        self.driver.get(f"{self.base_url}/matricula/login")
        return self

    def entrar(self, matricula, senha):
        campo_matricula = self.wait.until(
            EC.visibility_of_element_located((By.ID, "matricula"))
        )
        campo_senha = self.driver.find_element(By.ID, "senha")

        campo_matricula.clear()
        campo_matricula.send_keys(matricula)

        campo_senha.clear()
        campo_senha.send_keys(senha)

        self.driver.find_element(By.ID, "btn-entrar").click()
        return self

    def mensagem_erro(self):
        elemento = self.wait.until(
            EC.visibility_of_element_located((By.ID, "mensagem-erro"))
        )
        return elemento.text


class DisciplinasPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def aguardar_abertura(self):
        self.wait.until(
            EC.visibility_of_element_located((By.ID, "tabela-disciplinas"))
        )
        return self

    def selecionar(self, *codigos):
        for codigo in codigos:
            seletor = f"chk-{codigo}"
            checkbox = self.wait.until(
                EC.element_to_be_clickable((By.ID, seletor))
            )

            if not checkbox.is_selected():
                checkbox.click()

        return self

    def confirmar(self):
        botao = self.wait.until(
            EC.element_to_be_clickable((By.ID, "btn-confirmar"))
        )
        botao.click()
        return self

    def mensagem_erro(self):
        elemento = self.wait.until(
            EC.visibility_of_element_located((By.ID, "mensagem-erro"))
        )
        return elemento.text

    def vagas(self, codigo):
        seletor = f"[data-testid='disc-{codigo}'] .vagas"
        elemento = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, seletor))
        )
        return int(elemento.text)


class ComprovantePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def mensagem_sucesso(self):
        elemento = self.wait.until(
            EC.visibility_of_element_located((By.ID, "mensagem-sucesso"))
        )
        return elemento.text

    def numero_comprovante(self):
        elemento = self.wait.until(
            EC.visibility_of_element_located((By.ID, "comprovante"))
        )
        return elemento.text

    def disciplinas_matriculadas(self):
        elemento = self.wait.until(
            EC.visibility_of_element_located(
                (By.ID, "disciplinas-matriculadas")
            )
        )
        return elemento.text
"""Calculadora de Percentual de Remoção (Química Analítica) - Versão 1.3"""
import csv
import math
import os
import sys
from datetime import datetime

LARGURA = 78  # largura única de todas as molduras (cabe no cmd padrão)

VERDE, AMARELO, VERMELHO, CIANO = "92", "93", "91", "96"


# ----------------------------------------------------------------------------
# Aparência
# ----------------------------------------------------------------------------
def cor(texto, codigo):
    return f"\033[{codigo}m{texto}\033[0m"


def limpar_tela():
    os.system("cls" if os.name == "nt" else "clear")


def caixa(*linhas):
    print(cor("╔" + "═" * (LARGURA - 2) + "╗", CIANO))
    for linha in linhas:
        print(cor("║", CIANO) + linha.center(LARGURA - 2) + cor("║", CIANO))
    print(cor("╚" + "═" * (LARGURA - 2) + "╝", CIANO))


def secao(titulo):
    print("\n" + cor(f"── {titulo} ".ljust(LARGURA, "─"), CIANO))


def erro(msg):
    print(cor(f"  [ERRO] {msg}", VERMELHO))


def aviso(msg):
    print(cor(f"  [AVISO] {msg}", AMARELO))


def pausar():
    input("\n  Pressione ENTER para voltar ao menu...")


# ----------------------------------------------------------------------------
# Entradas
# ----------------------------------------------------------------------------
def ler_numero_valido(mensagem):
    """Aceita vírgula ou ponto e recusa texto, 'nan' e 'inf'."""
    while True:
        try:
            valor = float(input(f"  {mensagem}: ").strip().replace(",", "."))
        except ValueError:
            erro("Digite apenas números.")
            continue
        if math.isfinite(valor):
            return valor
        erro("Digite um número finito.")


def confirmar(pergunta):
    while True:
        resposta = input(f"  {pergunta} (S/N): ").strip().upper()
        if resposta in ("S", "N"):
            return resposta == "S"
        erro("Responda com S ou N.")

def ler_nome():
    while True:
        nome = input(" Nome da amostra: ").strip()
        if nome:
            return nome
        erro("O nome não pode ficar vazio.")

def ler_tempo(tempos_de_coleta):
    """Retorna o tempo em minutos, ou None se o usuário só apertar ENTER."""
    while True:
        texto = input("  Tempo de reação em min (ENTER encerra): ").strip()
        if not texto:
            return None
        try:
            tempo = float(texto.replace(",", "."))
        except ValueError:
            erro("Digite apenas números.")
            continue
        if not math.isfinite(tempo) or tempo <= 0:
            erro("O tempo deve ser maior que zero.")
        elif tempo in tempos_de_coleta:
            erro("Esse tempo já foi registrado.")
        else:
            return tempo


# ----------------------------------------------------------------------------
# Cálculos
# ----------------------------------------------------------------------------
def concentracao(area, a, b):
    return (area - b) / a


def equacao(a, b):
    sinal = "+" if b >= 0 else "-"
    return f"A = {a:.6g} · C {sinal} {abs(b):.6g}"


def calcular_ponto(tempo, ci, cx, marcado):
    """Monta o dicionário de uma coleta."""
    return {
        "tempo": tempo,
        "cx": cx,
        "razao": cx / ci,
        "remocao": (1 - cx / ci) * 100,
        "marcado": marcado,
    }


def ler_curva():
    secao("CURVA DE CALIBRAÇÃO  (A = a · C + b)")
    while True:
        a = ler_numero_valido("Coeficiente angular (a / inclinação)")
        if a == 0:
            erro("O coeficiente angular não pode ser zero.")
            continue
        if a < 0:
            aviso("Inclinação negativa é incomum em curvas de área de pico.")
            if not confirmar("Manter este valor?"):
                continue
        break
    b = ler_numero_valido("Coeficiente linear  (b / intercepto)")
    return a, b


def ler_inicial(a, b):
    """Valida a área inicial antes de pedir a final."""
    while True:
        area = ler_numero_valido("Área do pico no tempo inicial (ti)")
        if area <= 0:
            erro("A área inicial deve ser maior que zero.")
            continue
        ci = concentracao(area, a, b)
        if ci <= 0:
            erro(f"Ci calculada = {ci:.4f} mg/L. Confira a área e a curva.")
            continue
        return ci


def ler_final(a, b):
    """Retorna (cx, abaixo_da_curva)."""
    while True:
        area = ler_numero_valido("Área do pico no tempo arbitrário   (tx)  [0 = sem pico]")
        if area < 0:
            erro("A área não pode ser negativa.")
            continue
        if area == 0:
            aviso("Pico não detectado: Cx será registrado como 0 (*).")
            if confirmar("Confirmar?"):
                return 0.0, True
            continue
        cx = concentracao(area, a, b)
        if cx < 0:
            aviso(f"Área abaixo do intercepto (Cx calculada = {cx:.4f} mg/L).")
            if confirmar("Registrar Cx = 0? (N para digitar novamente)"):
                return 0.0, True
            continue
        return cx, False


# ----------------------------------------------------------------------------
# Telas
# ----------------------------------------------------------------------------
def novo_ensaio(a, b, numero):
    """Uma amostra: uma concentração inicial e várias coletas no tempo."""
    secao(f"ENSAIO {numero}")
    nome = ler_nome()
    obs = input(" Observação (ENTER para pular): ").strip()
    ci = ler_inicial(a, b)
    print(cor(f"  Ci = {ci:.4f} mg/L", VERDE))

    pontos = []
    while True:
        print()
        tempo = ler_tempo([p["tempo"] for p in pontos])
        if tempo is None:
            if pontos:
                break
            erro("Registre ao menos uma coleta.")
            continue
        cx, marcado = ler_final(a, b)
        ponto = calcular_ponto(tempo, ci, cx, marcado)
        pontos.append(ponto)
        print(cor(f"  Cx = {cx:.4f} mg/L   Remoção = {ponto['remocao']:.2f}%", VERDE))
        if cx > ci:
            aviso("Cx maior que Ci: remoção negativa. Confira a área.")

    pontos.sort(key=lambda p: p["tempo"])
    ensaio = {"numero": numero, "nome": nome, "obs":obs, "ci": ci, "pontos": pontos}
    mostrar_ensaio(ensaio)
    return ensaio

def mostrar_ensaio(ensaio):
    larguras = (12, 14, 12, 14)
    titulos = ("t (min)", "C (mg/L)", "C/Ci", "Remoção (%)")

    def borda(esq, meio, dir_):
        print(esq + meio.join("─" * w for w in larguras) + dir_)

    def linha(valores):
        print("│" + "│".join(f"{v:^{w}}" for v, w in zip(valores, larguras)) + "│")

    ci = ensaio["ci"]
    print(f"\n  Ensaio {ensaio['numero']}: {ensaio['nome']}")
    if ensaio["obs"]:
        print(f"  Observação: {ensaio['obs']}")
    borda("┌", "┬", "┐")
    linha(titulos)
    borda("├", "┼", "┤")
    linha((0, f"{ci:.4f}", f"{1:.4f}", f"{0:.2f}"))
    for p in ensaio["pontos"]:
        marca = "*" if p["marcado"] else ""
        linha((f"{p['tempo']:g}", f"{p['cx']:.4f}{marca}",
               f"{p['razao']:.4f}", f"{p['remocao']:.2f}"))
    borda("└", "┴", "┘")
    if any(p["marcado"] for p in ensaio["pontos"]):
        print("  * Sem pico ou abaixo da curva: C considerada igual a zero.")

def mostrar_resumo(historico, a, b):
    secao("RESUMO DOS ENSAIOS")
    if not historico:
        aviso("Nenhum ensaio registrado com esta curva. Realize um e faça o registro.")
        return
    print(f"  Curva: {equacao(a, b)}")
    for ensaio in historico:
        mostrar_ensaio(ensaio)

# ----------------------------------------------------------------------------
# Exportação
# ----------------------------------------------------------------------------
def numero_br(valor, casas=4):
    """Formata com vírgula decimal, como o Excel em português espera."""
    return f"{valor:.{casas}f}".replace(".", ",")


def exportar_csv(historico, a, b):
    """Grava o CSV na pasta do programa. Retorna True se deu certo."""
    if not historico:
        aviso("Não há ensaios para exportar.")
        return False

    pasta = os.path.dirname(os.path.abspath(__file__))
    nome = f"remocao_{datetime.now():%Y-%m-%d_%H-%M-%S}.csv"
    caminho = os.path.join(pasta, nome)

    try:
        with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(["Curva", equacao(a, b).replace(".", ",")])
            escritor.writerow(["Ensaio", "Amostra", "t (min)", "C (mg/L)",
                               "C/Ci", "Remoção (%)", "Observação"])
            for e in historico:
                escritor.writerow([e["numero"], e["nome"], 0, numero_br(e["ci"]),
                                   numero_br(1), numero_br(0, 2), e["obs"]])
                for p in e["pontos"]:
                    obs = "C considerada zero" if p["marcado"] else ""
                    escritor.writerow([
                        e["numero"], e["nome"], f"{p['tempo']:g}".replace(".", ","),
                        numero_br(p["cx"]), numero_br(p["razao"]),
                        numero_br(p["remocao"], 2), obs])
    except OSError as falha:
        erro(f"Não foi possível salvar: {falha}")
        return False

    print(cor(f"  Arquivo salvo em: {caminho}", VERDE))
    return True


def apresentacao():
       secao("TUTORIAL")
       print("""
  Este programa calcula o percentual de remoção de um composto, comparando 
  a sua concentração no tempo inicial (ti) e no tempo arbitrário (tx) 
  do experimento. Ele se baseia na Lei de Lambert-Beer que relaciona a
  absorção de luz por uma substância com a concentração dessa substância
  e o caminho que a luz percorre nela, dada por:

                       A = ε · l · c

    Onde:
        
        • A = Absorbância (adimensional);
        • ε = Coeficiente de Absortividade Molar (L · mol⁻¹ · cm⁻¹);
        • l = Caminho óptico (cm);
        • c = Concentração (mol/L, mg/L, μg/L, ng/L, etc.).               
   
  Como funciona:

    1. Você informa a curva de calibração do composto: 
    
                       A = a · C + b

    Onde:
        
        • A = Área do pico (adimensional);
        • C = Concentração (mol/L, mg/L, μg/L, ng/L, etc.);
        • a = Coeficiente Angular da Curva Analítica;
        • b = Coeficiente Linear da Curva Analítica.

    2. Para cada ensaio, informa as áreas do pico em ti e tx.

    3. O programa converte as áreas em concentrações: C = (A - b) / a.

    4. E calcula a remoção com base na relação: 

           Percentual de Remoção (%) = (1 - Cx / Ci) x 100.

    5. Por fim, os dados são alocados numa tabela gerada pelo próprio programa 
       que pode ser exportada em CSV e aberta em programas de planilhas 
       eletrônicas como o Microsoft Excel e o LibreCalc para análise posterior.

  IMPORTANTE: Use SEMPRE a mesma unidade e as mesmas condições de análise na 
  curva e nas amostras para evitar possíveis erros de cálculo e bugs.
""")

def menu(a, b, total):
    limpar_tela()
    caixa("CALCULADORA DE PERCENTUAL DE REMOÇÃO", "Química Analítica  ·  Versão 1.3")
    print(f"\n  Curva ativa : {equacao(a, b)}")
    print(f"  Ensaios     : {total}\n")
    print("  [1] Novo ensaio")
    print("  [2] Ver resumo")
    print("  [3] Trocar curva de calibração")
    print("  [4] Sobre")
    print("  [5] Exportar para o formato compatível com o Excel (Comma-Separated Values; CSV)")
    print("  [0] Sair do programa\n")
    return input("  Opção > ").strip()

def calcular_remocao():
    limpar_tela()
    caixa("CALCULADORA DE PERCENTUAL DE REMOÇÃO", "Química Analítica  ·  Versão 1.3")
    apresentacao()
    a, b = ler_curva()
    historico = []
    salvo = True  # False quando há ensaios ainda não exportados

    while True:
        opcao = menu(a, b, len(historico))
        if opcao == "1":
            while True:
                historico.append(novo_ensaio(a, b, len(historico) + 1))
                salvo = False
                print()
                if not confirmar("Calcular outra amostra com esta curva?"):
                    break
        elif opcao == "2":
            mostrar_resumo(historico, a, b)
            pausar()
        elif opcao == "3":
            if historico:
                aviso("Trocar a curva apaga todos os ensaios registrados.")
                if not salvo:
                    aviso("Há ensaios que ainda não foram exportados.")
                if not confirmar("Continuar?"):
                    continue
            a, b = ler_curva()
            historico = []
            salvo = True
        elif opcao == "4":
            apresentacao()
            caixa("Calculadora de Percentual de Remoção",
                  "Versão 1.3",
                  "Autor: Erik Souza Pereira")
            pausar()
        elif opcao == "5":
            if exportar_csv(historico, a, b):
                salvo = True
            pausar()
        elif opcao == "0":
            if not salvo:
                aviso("Há ensaios que ainda não foram exportados. Eles serão perdidos ao sair.")
            if confirmar("Deseja mesmo sair?"):
                print("\n  Programa em desligamento, boa sorte nas análises!")
                return
        else:
            erro("Opção inválida, digite novamente.")
            pausar()

if __name__ == "__main__":
    if os.name == "nt":
        os.system("")  # habilita as cores no cmd do Windows
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    try:
        calcular_remocao()
        input("\n  Pressione ENTER para sair...")
    except (KeyboardInterrupt, EOFError):
        print("\n\n  Sistema desligando...")



















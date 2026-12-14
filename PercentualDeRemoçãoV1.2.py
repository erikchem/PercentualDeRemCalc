def ler_numero_valido(mensagem):
    """Função para garantir que o usuário digite um número válido."""
    while True:
        try:
            return float(input(mensagem).replace(',', '.'))
        except ValueError:
            print("[ERRO] Digite apenas números.")

def calcular_remocao():
    while True:
        print("\n" + "=" * 77)
        print("--- Calculadora de Percentual de Remoção (Química Analítica) - Versão 1.2 ---")
        print("=" * 77) 

        # 1. LISTA PARA ARMAZENAR OS HISTÓRICOS DE ENSAIOS
        historico_ensaios = []
        numero_ensaio = 1

        # Entrada dos coeficientes da curva de calibração
        print("\n> Insira os coeficientes da curva linear:")

        while True:
            a = ler_numero_valido("Coeficiente angular (a / inclinação): ")
            if a != 0:
                break
            print("[ERRO] O coeficiente angular não pode ser zero.")

        b = ler_numero_valido("Coeficiente linear (b / intercepto): ")

        print(f"\nSua equação da reta configurada é: A = {a:.2f}*C + ({b:.2f})")
        print("-" * 65)

        # Permite calcular várias amostras usando a mesma curva
        while True:
            # Amostra inicial (ti)
            print(f"\n----------------------- ENSAIO {numero_ensaio} -----------------------")
            print("\n> Insira os dados da área do pico no tempo inicial (ti): ")

            while True:
                area1 = ler_numero_valido("Área do pico da amostra inicial: ")
                if area1 != 0:
                    break
                print("[ERRO] A área do pico da amostra inicial não pode ser zero.")

            # Concentração inicial
            ci = (area1 - b) / a

            # Amostra final (tf)
            print("\n> Insira os dados da área do pico no tempo final (tf): ")

            while True:
                area2 = ler_numero_valido("Área do pico da amostra final: ")
                if area2 != 0:
                    break
                print("[ERRO] A área do pico da amostra final não pode ser zero.")

            # Concentração final
            cf = (area2 - b) / a

            # Verificação para evitar divisão por zero
            if ci == 0:
                print("\n[ERRO] A concentração inicial calculada é zero.")
                print("Verifique os valores da área inicial e da curva de calibração.")
                continue

            # Razões
            ci_ci = ci / ci
            cf_ci = cf / ci

            # Percentual de remoção
            remocao = (ci_ci - cf_ci) * 100

            # Resultados do ensaio
            print("\n" + "=" * 40)
            print("           RESULTADOS")
            print("=" * 40)
            print(f"Concentração inicial (Ci): {ci:.4f} mg/L")
            print(f"Concentração final   (Cf): {cf:.4f} mg/L")
            print(f"Razão Ci/Ci: {ci_ci:.4f}")
            print(f"Razão Cf/Ci:  {cf_ci:.4f}")
            print(f"Percentual de Remoção: {remocao:.2f}%")
            print("=" * 40)
        
            # 2. SALVA OS DADOS DO ENSAIO ATUAL NA LISTA
            historico_ensaios.append({
                "Ensaio": numero_ensaio,
                "Ci": ci,
                "Cf": cf,
                "Ci/Ci": ci_ci,
                "Cf/Ci": cf_ci,
                "Remoção": remocao
            })
            numero_ensaio += 1 # Prepara o número do próximo ensaio

            # Repetir cálculo com a mesma curva
            continuar_amostra = input("\nDeseja calcular outra amostra com esta curva? (S/N): ").strip().upper()

            if continuar_amostra != "S":
                break
            
        # 3. CONSTRUÇÃO DA TABELA FINAL APÓS O BREAK DO LOOP
        print("\n" + "=" * 84)
        print("            RESUMO FINAL TABELADO DE TODOS OS ENSAIOS REALIZADOS")
        print("=" * 84)
    
        # Cabeçalho formatado com espaçamentos fixos (< número define a largura da coluna)
        print(f"{'Ensaio':<10} | {'Ci (mg/L)':<12} | {'Cf (mg/L)':<12} | {'Ci/Ci':<12} | {'Cf/Ci':<12} | {'Remoção (%)':<12}")
        print("=" * 84)
    
        # Loop para ler a list e imprimir linha por linha
        for dado in historico_ensaios:
            print(f"Ensaio {dado['Ensaio']:<3} | {dado['Ci']:<12.4f} | {dado['Cf']:<12.4f} | {dado['Ci/Ci']:<12.4f} | {dado['Cf/Ci']:<12.4f} | {dado['Remoção']:<11.2f}")
    
        print("=" * 84)
    
        recomecar_sistema = input("\nDeseja reiniciar o sistema e aplicar uma nova curva de calibração? (S/N): "
        ).strip().upper()
    
        if recomecar_sistema != "S":
            print("\nPrograma finalizado, boa sorte nas análises. Sistema desligando...")
            break
    
# Executar o programa
if __name__ == "__main__":
    calcular_remocao()
    input("\nPressione ENTER para sair...")
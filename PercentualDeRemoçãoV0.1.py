def ler_numero_valido(mensagem):
    """Função para garantir que o usuário digite um número válido usando ponto."""
    while True:
        try:
            return float(input(mensagem).replace(',', '.')) # Aceita ponto ou vírgula
        except ValueError:
            print("[ERRO] Digite apenas números. Use ponto para decimais.")

def calcular_remocao():
    print("--- Calculadora de Percentual de Remoção do Paracetamol ---")
    
    # Entrada dos parâmetros da curva de calibração (A = aC + b)
    print("\n> Insira os coeficientes da curva linear: ")
    
    while True:
        a = ler_numero_valido("Coeficiente angular (a / inclinação): ")
        if a != 0:
            break
        print("[Erro] O coeficiente angular não pode ser zero.")
    
    b = ler_numero_valido("Coeficiente linear (b / intercepto): ")
	
    print(f"\nSua equação da reta configurada é: A = {a:.2f}C + ({b:.2f})")
    print("-" * 50)
    
    
    while True:
        
    # Entrada dos dados das amostra no tempo inicial (ti)
    
        print("\n> Insira os dados da amostra no tempo inicial (ti): ")
        
        while True:
            area1 = float(input("Área do pico da amostra inicial: "))
            if area1 != 0:
                break
            print("[ERRO]) A área do pico da amostra inicial não pode ser zero.")
    
    # Cálculos
    # Isolando x na equação: y = ax + b -> x = (y - b) / a
    ci = (area1 - b) / a
    
        
     # Entrada dos dados da amostra no tempo final (tf)
        print("\n> Insira os dados da amostra no tempo final (tf): ")
        
        while True:
            area2 = float(input("Área do pico da amostra final: "))
            if area2 != 0:
                break
            print("[ERRO]) A área do pico da amostra final não pode ser zero.")
        
    # Cálculos
    cf = (area2 - b) / a   
 
    # Verificação para evitar divisão por zero
    if ci == 0:
        print("\n[ERRO] A concentração inicial calculada é zero.")
        print("Verifique os valores da área inicial e da curva de calibração.")
        continue

 
    # Razões
    c0_c0 = ci / ci
    c_c0 = cf / ci
    
    # Percentual de Remoção
    remocao = (c0_c0 - (c_c0)) * 100
    
    # 4. Resultados
    print("\n" + "=" * 40)
    print("           RESULTADOS           ")
    print("=" * 30)
    print(f"\nA concentração da amostra no tempo inicial é {ci: .4f} mg/L")
    print(f"\nA concentração da amostra no tempo final é {cf: .4f} mg/L")
    print(f"\nA razão c0/c0 é {c0_c0: .4f}")
    print(f"\nA razão c/c0 é {c_c0: .4f}")
    print(f"Percentual de Remoção:       {remocao:.2f}%")
    print("=" * 30)

    # Pergunta se quer continuar
    continuar = input("\nDeseja calcular outra amostra com esta curva? (S/N): ").strip().upper()
    if continuar != 'S':
        print("\nPrograma finalizado. Bons experimentos!")
    break
  
# Executar a função
if __name__ == "__main__":
    calcular_remocao()

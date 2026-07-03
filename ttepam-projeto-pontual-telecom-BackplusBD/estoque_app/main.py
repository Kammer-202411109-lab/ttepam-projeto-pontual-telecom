from services.usuario_services import login
from services.produto_service import cadastrar_produto
from services.movimentacao_service import (entrada_produto,saida_produto)
from database.database import (criar_tabelas, listar_historico, listar_produtos, buscar_produto)

usuario_logado = None
def testar_login():
    global usuario_logado
    login_digitado = input("Login: ")
    senha_digitada = input("Senha: ")
    try:
        usuario_logado = login(login_digitado, senha_digitada)
        print(f"Bem-vindo {usuario_logado[1]}")
    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_cadastrar_produto():
    if usuario_logado is None:
        print("Faça login primeiro")
        return
    nome_produto=input("Qual o nome do produto? ")
    tipo_produto=input("Qual o tipo do produto? ")
    tag_produto=input("Digite a tag do produto: ")
    try:
        quantidade_inicial_produto=int(input("Digite a quantidade inicial do produto: "))
    except ValueError:
        print("Erro: a quantidade deve ser um número inteiro")
        return
    try:
        produto=cadastrar_produto(nome_produto, tipo_produto, tag_produto, quantidade_inicial_produto, usuario_logado[0])
        print(f"Produto '{nome_produto}' foi cadastrado com sucesso!")
        print(f"Id do produto: {produto}")
    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_entrada():

    if usuario_logado is None:
        print("Faça login primeiro")
        return
    id_produto = None
    termo = (input("Nome do produto: "))
    produtos = buscar_produto(termo)
    if not produtos:
        print("Nenhum produto foi encontrado")
        return
    if len(produtos) == 1:
        produto = produtos[0]
        id_produto = produto[0]
    else:
        print("Foram encontrados vários produtos: ")
        for produto in produtos:
            print(f"- Nome: {produto[1]} - Tipo: {produto[2]} - Quantidade: {produto[4]}")
        nome_digitado = input("Digite o nome completo do produto: ")
        for produto in produtos:
            if produto[1].lower() == nome_digitado.lower():
                id_produto = produto[0]
                break
    if id_produto is None:
        print("produto não encontrado!")
        return

    try:
        quantidade = int(input("Quantidade de entrada: "))
    except ValueError:
        print("Erro: a quantidade deve ser um número inteiro")
        return
    try:
         entrada_produto(usuario_logado[0], id_produto, quantidade)
         print("Entrada registrada com sucesso!")

    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_saida():
    if usuario_logado is None:
        print("Faça login primeiro")
        return
    id_produto = None
    termo = input("Nome do produto: ")
    produtos = buscar_produto(termo)
    if not produtos:
        print("Nenhum produto foi encontrado!")
        return
    if len(produtos) == 1:
        produto = produtos[0]
        id_produto = produto[0]
    else:
        print("Foram encontrados varios produtos:")
        for produto in produtos:
            print(f"- Nome: {produto[1]} - Tipo: {produto[2]} - Quantidade: {produto[4]}")
        nome_digitado = input("Digite o nome completo do produto: ")
        for produto in produtos:
           if produto[1].lower() == nome_digitado.lower():
               id_produto = produto[0]
               break
    if id_produto is None:
        print("Nenhum produto foi encontrado!")
        return
               
    try:
        quantidade = int(input("Quantidade que vai sair: "))
    except ValueError:
        print("Erro: a quantidade deve ser um número inteiro")
        return
    destino_final = input("Para onde o produto esta indo? ")
    try:
        saida_produto(id_produto, usuario_logado[0], quantidade, destino_final)
        print("Saida realizada com sucesso!")
    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_listar_produtos():
    try:
        produtos = listar_produtos()
        if not produtos:
            print("Nenhum produto foi encontrado")
            return
        print("\n===== PRODUTOS =====")
        for produto in produtos:
            print(f"""
ID: {produto[0]}
Nome: {produto[1]}
tipo: {produto[2]}
tag: {produto[3]}
Quantidade: {produto[4]}
-----------------------------
            """)
    except Exception as erro:
        print(f"Erro: {erro}")

def testar_historico():
    try:
        historico=listar_historico()
        if not historico:
            print("Nenhuma movimentação encontrada.")
            return
        print("\n==== HIsTÓRICO ====")
        for movimentacao in historico:
            print(f"""
    ID Movimentação: {movimentacao[0]}
    Produto: {movimentacao[1]}
    Usuário: {movimentacao[2]}
    Tipo: {movimentacao[3]}
    Quantidade: {movimentacao[4]}
    Destino: {movimentacao[5]}
    Data: {movimentacao[6]}
    ---------------------------
    """)
    except Exception as erro:
        print(f"Erro: {erro}")
    

criar_tabelas()
while True:
    print("\n======= TESTE BACKEND =======")
    print("1 - Login")
    print("2 - Cadastrar Produto")
    print("3 - Entrada")
    print("4 - Saída")
    print("5 - Listar produto")
    print("6 - Histórico")
    print("0 - Sair")
    opcao = input("Escolha:")
    if opcao == "0":
        break
    elif opcao =="1":
       testar_login()
    elif opcao =="2":
        testar_cadastrar_produto()
    elif opcao =="3":
        testar_entrada()
    elif opcao =="4":
        testar_saida()
    elif opcao =="5":
        testar_listar_produtos()
    elif opcao =="6":
        testar_historico()
    else:
        print("Opção inválida!")
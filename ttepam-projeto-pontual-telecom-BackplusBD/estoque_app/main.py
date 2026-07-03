from services.usuario_services import login
from services.produto_service import cadastrar_produto
from services.movimentacao_service import (entrada_produto,saida_produto)
from database.database import (criar_tabelas, listar_historico, listar_produtos)

def testar_login():
    login_digitado = input("Login: ")
    senha_digitada = input("Senha: ")
    try:
        usuario = login(login_digitado, senha_digitada)
        print(f"Bem-vindo {usuario[1]}")
    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_cadastrar_produto():
    nome_produto=input("Qual o nome do produto? ")
    tipo_produto=input("Qual o tipo do produto? ")
    tag_produto=input("Digite a tag do produto: ")
    quantidade_inicial_produto=int(input("Digite a quantidade inicial do produto: "))
    id_usuario = int(input("ID do usuário: "))
    try:
        produto=cadastrar_produto(nome_produto, tipo_produto, tag_produto, quantidade_inicial_produto, id_usuario)
        print(f"Produto '{nome_produto}' foi cadastrado com sucesso!")
        print(f"Id do produto: {produto}")
    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_entrada():
    id_usuario = int(input("ID do usuário: "))
    id_produto = int(input("ID do produto: "))
    quantidade = int(input("Quantidade de entrada: "))
    try:
         entrada_produto(id_usuario, id_produto, quantidade)
         print("Entrada registrada com sucesso!")

    except ValueError as erro:
        print(f"Erro: {erro}")

def testar_saida():
    id_produto = int(input("ID do Produto: "))
    id_usuario = int(input("ID do Usuário: "))
    quantidade = int(input("Quantidade que vai sair: "))
    destino_final = input("Para onde o produto esta indo? ")
    try:
        saida_produto(id_produto, id_usuario, quantidade, destino_final)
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
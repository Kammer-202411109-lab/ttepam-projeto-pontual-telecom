"""
Este script é feito para popular o banco como teste para um start padrão do programa
Ele adiciona:
- 1 usuário  admin padrão
- 4 produtos fictícios

"""

from database.database import criar_tabelas, inserir_usuario, inserir_produto, autenticar_usuario, buscar_produto

def popular_dados_teste():
    criar_tabelas()

    admin_existente = autenticar_usuario("admin","admin123")
    if not admin_existente:
        id_admin = inserir_usuario(
            nome="Administrador",
            login="admin",
            senha_hash="admin123",
            tipo_usuario="admin"
        )
        print(f"Usuário admin criado (id_usuario={id_admin}, login='admin', senha='admin123')")
    else:
        id_admin = admin_existente[0]
        print(f"Usuário admin já existia, pulando criação")

    produtos_teste= [
        ("Cabo Drop FTTH 1FO (m)",      "Cabo Óptico",          "fibra",    5000),
        ("Cabo Óptico AS80 12FO (m)",   "Cabo Óptico",          "fibra",    2000),
        ("Conector Fast SC/APC",        "Conector Óptico",      "conector",  300),
        ("Splitter Óptico 1x8",         "Equipamento de Rede",  "splitter",   40),
        ("CTO 16 Portas",               "Equipamento de Rede",  "cto",        25),
        ("ONU GPON",                    "Equipamento Cliente",  "onu",        80),
        ("Roteador Wi-Fi Dual Band",    "Equipamento Cliente",  "roteador",   60),
        ("Cabo UTP Cat5e (cx 305m)",    "Cabo de Rede",         "rede",       15),
    ]

    for nome, tipo, tag, quantidade in produtos_teste:
        ja_existe = any(produto[1] == nome for produto in buscar_produto(nome))
        if ja_existe:
            print(f"Produto '{nome}' já existia, pulando criação")
            continue
        id_produto = inserir_produto(
            nome=nome,
            tipo=tipo,
            tag=tag,
            quantidade_inicial=quantidade,
            id_usuario=id_admin
        )
        print(f"Produto '{nome}' cadastrado (id_produto={id_produto}, quantidade inicial = {quantidade})")

    print("\nBanco populado com sucesso!")

if __name__== "__main__":
    popular_dados_teste()
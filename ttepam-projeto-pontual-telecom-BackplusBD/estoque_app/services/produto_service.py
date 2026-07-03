from database.database import inserir_produto
def cadastrar_produto(nome, tipo, tag, quantidade_inicial, id_usuario):
    if not nome:
        raise ValueError("Nome do produto não pode ser vazio")
    if not tipo:
        raise ValueError("Tipo do produto não pode ser vazio")
    if not tag:
        raise ValueError("Tag do produto não pode ser vazio")
    if quantidade_inicial is not None and quantidade_inicial < 0:
        raise ValueError("A quantidade inicial não pode ser negativa")
    if not id_usuario:
        raise ValueError("Usuário obrigatório para cadastrar o produto")
    id_produto = inserir_produto(nome, tipo, tag, quantidade_inicial, id_usuario)
    return id_produto
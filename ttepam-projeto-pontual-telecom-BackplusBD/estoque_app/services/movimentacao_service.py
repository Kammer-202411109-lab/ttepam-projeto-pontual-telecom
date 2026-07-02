from database.database import registrar_movimentacao, buscar_produto_por_id
def saida_produto(id_produto, id_usuario, quantidade, destino_finalidade):
    if not id_produto:
        raise ValueError("Produto obrigatório")
    if not id_usuario:
        raise ValueError("Usuário obrigatório")
    if not quantidade or quantidade <=0:
        raise ValueError("Quantidade deve ser maior que zero")
    produto = buscar_produto_por_id(id_produto)
    if produto is None:
        raise ValueError("Produto não encontrado")
    quantidade_atual = produto[4]
    if quantidade_atual < quantidade:
        raise ValueError("Quantidade insuficiente em estoque")
    id_movimentacao = registrar_movimentacao(
        id_usuario=id_usuario,
        id_produto=id_produto,
        tipo="saida",
        quantidade=quantidade,
        destino_finalidade=destino_finalidade
    )
    return id_movimentacao

def entrada_produto(id_usuario, id_produto, quantidade):
    if not id_produto:
        raise ValueError("Produto obrigatório")
    if not id_usuario:
        raise ValueError("Usuário obrigatório")
    if not quantidade or quantidade <=0:
        raise ValueError("A quantidade deve ser maior que zero")
    produto = buscar_produto_por_id(id_produto)
    if produto is None:
        raise ValueError("Produto não exite")
    id_movimentacao = registrar_movimentacao(
        id_usuario=id_usuario,
        id_produto=id_produto,
        tipo="entrada",
        quantidade=quantidade
    )
    return id_movimentacao
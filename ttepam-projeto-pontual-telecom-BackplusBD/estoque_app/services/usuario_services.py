from database.database import autenticar_usuario
def login(login, senha):
    if not login:
        raise ValueError("Login não pode ser vazio")
    if not senha:
        raise ValueError("senha não pode ser vazia")
    usuario = autenticar_usuario(login, senha)
    if usuario is None:
        raise ValueError("Login ou senha inválidos")
    
    return usuario
    
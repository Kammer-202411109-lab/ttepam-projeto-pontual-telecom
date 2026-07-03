import tkinter as tk
from tkinter import ttk, messagebox

from database.database import listar_produtos, listar_historico
from services.usuario_services import login
from services.produto_service import cadastrar_produto
from services.movimentacao_service import entrada_produto, saida_produto


class TelaLogin(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Estoque - Login", font=("Segoe UI", 18, "bold")).pack(pady=(40, 20))

        form = tk.Frame(self)
        form.pack()

        tk.Label(form, text="Login:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.entry_login = tk.Entry(form)
        self.entry_login.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Senha:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.entry_senha = tk.Entry(form, show="*")
        self.entry_senha.grid(row=1, column=1, padx=5, pady=5)
        self.entry_senha.bind("<Return>", lambda evento: self.entrar())

        tk.Button(self, text="Entrar", command=self.entrar).pack(pady=20)

    def ao_mostrar(self):
        self.entry_login.delete(0, tk.END)
        self.entry_senha.delete(0, tk.END)
        self.entry_login.focus_set()

    def entrar(self):
        login_digitado = self.entry_login.get().strip()
        senha_digitada = self.entry_senha.get()
        try:
            usuario = login(login_digitado, senha_digitada)
        except ValueError as erro:
            messagebox.showerror("Erro no login", str(erro))
            return
        self.app.usuario = usuario
        self.app.mostrar(TelaMenu)


class TelaMenu(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        self.label_bemvindo = tk.Label(self, font=("Segoe UI", 16, "bold"))
        self.label_bemvindo.pack(pady=(30, 20))

        botoes = [
            ("Cadastrar Produto", lambda: app.mostrar(TelaCadastrarProduto)),
            ("Registrar Entrada", lambda: app.mostrar(TelaEntrada)),
            ("Registrar Saida", lambda: app.mostrar(TelaSaida)),
            ("Listar Produtos", lambda: app.mostrar(TelaListarProdutos)),
            ("Historico de Movimentacoes", lambda: app.mostrar(TelaHistorico)),
        ]
        for texto, comando in botoes:
            tk.Button(self, text=texto, width=30, command=comando).pack(pady=5)

        tk.Button(self, text="Sair (logout)", width=30, command=app.logout).pack(pady=(20, 5))

    def ao_mostrar(self):
        usuario = self.app.usuario
        nome = usuario[1] if usuario else ""
        self.label_bemvindo.config(text=f"Bem-vindo, {nome}")


class TelaCadastrarProduto(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Cadastrar Produto", font=("Segoe UI", 16, "bold")).pack(pady=(20, 10))

        form = tk.Frame(self)
        form.pack(pady=10)

        campos = ["Nome", "Tipo", "Tag", "Quantidade inicial"]
        self.entradas = {}
        for i, campo in enumerate(campos):
            tk.Label(form, text=f"{campo}:").grid(row=i, column=0, sticky="e", padx=5, pady=5)
            entrada = tk.Entry(form, width=30)
            entrada.grid(row=i, column=1, padx=5, pady=5)
            self.entradas[campo] = entrada

        tk.Button(self, text="Cadastrar", command=self.cadastrar).pack(pady=10)
        tk.Button(self, text="Voltar ao menu", command=lambda: app.mostrar(TelaMenu)).pack()

    def ao_mostrar(self):
        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

    def cadastrar(self):
        nome = self.entradas["Nome"].get().strip()
        tipo = self.entradas["Tipo"].get().strip()
        tag = self.entradas["Tag"].get().strip()
        quantidade_texto = self.entradas["Quantidade inicial"].get().strip()

        try:
            quantidade_inicial = int(quantidade_texto) if quantidade_texto else 0
        except ValueError:
            messagebox.showerror("Erro", "Quantidade inicial deve ser um numero inteiro")
            return

        id_usuario = self.app.usuario[0]
        try:
            id_produto = cadastrar_produto(nome, tipo, tag, quantidade_inicial, id_usuario)
        except ValueError as erro:
            messagebox.showerror("Erro ao cadastrar", str(erro))
            return

        messagebox.showinfo("Sucesso", f"Produto '{nome}' cadastrado (id {id_produto})")
        self.app.mostrar(TelaMenu)


class TelaEntrada(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Registrar Entrada", font=("Segoe UI", 16, "bold")).pack(pady=(20, 10))

        form = tk.Frame(self)
        form.pack(pady=10)

        tk.Label(form, text="ID do Produto:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.entry_id_produto = tk.Entry(form, width=30)
        self.entry_id_produto.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Quantidade:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.entry_quantidade = tk.Entry(form, width=30)
        self.entry_quantidade.grid(row=1, column=1, padx=5, pady=5)

        tk.Button(self, text="Registrar Entrada", command=self.registrar).pack(pady=10)
        tk.Button(self, text="Voltar ao menu", command=lambda: app.mostrar(TelaMenu)).pack()

    def ao_mostrar(self):
        self.entry_id_produto.delete(0, tk.END)
        self.entry_quantidade.delete(0, tk.END)

    def registrar(self):
        try:
            id_produto = int(self.entry_id_produto.get().strip())
            quantidade = int(self.entry_quantidade.get().strip())
        except ValueError:
            messagebox.showerror("Erro", "ID do produto e quantidade devem ser numeros inteiros")
            return

        id_usuario = self.app.usuario[0]
        try:
            entrada_produto(id_usuario, id_produto, quantidade)
        except ValueError as erro:
            messagebox.showerror("Erro ao registrar entrada", str(erro))
            return

        messagebox.showinfo("Sucesso", "Entrada registrada com sucesso!")
        self.app.mostrar(TelaMenu)


class TelaSaida(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Registrar Saida", font=("Segoe UI", 16, "bold")).pack(pady=(20, 10))

        form = tk.Frame(self)
        form.pack(pady=10)

        tk.Label(form, text="ID do Produto:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.entry_id_produto = tk.Entry(form, width=30)
        self.entry_id_produto.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Quantidade:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.entry_quantidade = tk.Entry(form, width=30)
        self.entry_quantidade.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Destino/Finalidade:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.entry_destino = tk.Entry(form, width=30)
        self.entry_destino.grid(row=2, column=1, padx=5, pady=5)

        tk.Button(self, text="Registrar Saida", command=self.registrar).pack(pady=10)
        tk.Button(self, text="Voltar ao menu", command=lambda: app.mostrar(TelaMenu)).pack()

    def ao_mostrar(self):
        self.entry_id_produto.delete(0, tk.END)
        self.entry_quantidade.delete(0, tk.END)
        self.entry_destino.delete(0, tk.END)

    def registrar(self):
        try:
            id_produto = int(self.entry_id_produto.get().strip())
            quantidade = int(self.entry_quantidade.get().strip())
        except ValueError:
            messagebox.showerror("Erro", "ID do produto e quantidade devem ser numeros inteiros")
            return
        destino_finalidade = self.entry_destino.get().strip()

        id_usuario = self.app.usuario[0]
        try:
            saida_produto(id_produto, id_usuario, quantidade, destino_finalidade)
        except ValueError as erro:
            messagebox.showerror("Erro ao registrar saida", str(erro))
            return

        messagebox.showinfo("Sucesso", "Saida registrada com sucesso!")
        self.app.mostrar(TelaMenu)


class TelaListarProdutos(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Produtos em Estoque", font=("Segoe UI", 16, "bold")).pack(pady=(20, 10))

        colunas = ("id", "nome", "tipo", "tag", "quantidade")
        self.tree = ttk.Treeview(self, columns=colunas, show="headings")
        for coluna, titulo in zip(colunas, ("ID", "Nome", "Tipo", "Tag", "Quantidade")):
            self.tree.heading(coluna, text=titulo)
            self.tree.column(coluna, width=100)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Button(self, text="Atualizar", command=self.carregar).pack(pady=5)
        tk.Button(self, text="Voltar ao menu", command=lambda: app.mostrar(TelaMenu)).pack(pady=(0, 10))

    def ao_mostrar(self):
        self.carregar()

    def carregar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            produtos = listar_produtos()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
            return
        for produto in produtos:
            self.tree.insert("", "end", values=produto)


class TelaHistorico(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        tk.Label(self, text="Historico de Movimentacoes", font=("Segoe UI", 16, "bold")).pack(pady=(20, 10))

        colunas = ("id", "produto", "usuario", "tipo", "quantidade", "destino", "data")
        titulos = ("ID", "Produto", "Usuario", "Tipo", "Quantidade", "Destino", "Data")
        self.tree = ttk.Treeview(self, columns=colunas, show="headings")
        for coluna, titulo in zip(colunas, titulos):
            self.tree.heading(coluna, text=titulo)
            self.tree.column(coluna, width=90)
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)

        tk.Button(self, text="Atualizar", command=self.carregar).pack(pady=5)
        tk.Button(self, text="Voltar ao menu", command=lambda: app.mostrar(TelaMenu)).pack(pady=(0, 10))

    def ao_mostrar(self):
        self.carregar()

    def carregar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            historico = listar_historico()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
            return
        for movimentacao in historico:
            self.tree.insert("", "end", values=movimentacao)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Estoque - Pontual Telecom")
        self.geometry("700x500")
        self.usuario = None

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        self.frames = {}
        for Tela in (
            TelaLogin,
            TelaMenu,
            TelaCadastrarProduto,
            TelaEntrada,
            TelaSaida,
            TelaListarProdutos,
            TelaHistorico,
        ):
            frame = Tela(container, self)
            self.frames[Tela] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.mostrar(TelaLogin)

    def mostrar(self, tela_cls):
        frame = self.frames[tela_cls]
        frame.ao_mostrar()
        frame.tkraise()

    def logout(self):
        self.usuario = None
        self.mostrar(TelaLogin)

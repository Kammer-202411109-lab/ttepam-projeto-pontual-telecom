import os
import tkinter as tk
from tkinter import ttk, messagebox

from database.database import listar_produtos, listar_historico, buscar_produto
from services.usuario_services import login
from services.produto_service import cadastrar_produto
from services.movimentacao_service import entrada_produto, saida_produto

# Paleta extraida do site oficial (pontualtelecom.com.br)
COR_FUNDO = "#F9FAFB"
COR_TEXTO = "#191F29"
COR_MUTED = "#5D636F"
COR_BORDA = "#D8DFE8"
COR_PRIMARIA = "#0F56AD"
COR_PRIMARIA_HOVER = "#0E7DC2"
COR_TEAL = "#0C9C93"
COR_VERDE = "#00854D"
COR_VERMELHO = "#C0392B"
COR_ZEBRA = "#F1F5F9"
COR_BRANCO = "#FFFFFF"

FONTE = "Segoe UI"

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def carregar_logo(nome):
    caminho = os.path.join(ASSETS, nome)
    if os.path.exists(caminho):
        try:
            return tk.PhotoImage(file=caminho)
        except tk.TclError:
            pass
    return None


def botao_primario(parent, texto, comando, cor=COR_PRIMARIA, hover=COR_PRIMARIA_HOVER, **kwargs):
    return tk.Button(
        parent,
        text=texto,
        command=comando,
        bg=cor,
        fg=COR_BRANCO,
        activebackground=hover,
        activeforeground=COR_BRANCO,
        font=(FONTE, 11, "bold"),
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=24,
        pady=8,
        **kwargs,
    )


def botao_secundario(parent, texto, comando, **kwargs):
    return tk.Button(
        parent,
        text=texto,
        command=comando,
        bg=COR_BRANCO,
        fg=COR_PRIMARIA,
        activebackground=COR_FUNDO,
        activeforeground=COR_PRIMARIA,
        font=(FONTE, 10),
        relief="solid",
        bd=1,
        highlightbackground=COR_BORDA,
        cursor="hand2",
        padx=18,
        pady=6,
        **kwargs,
    )


class Cabecalho(tk.Frame):
    """Faixa branca com a logo e o usuario logado, com filete teal na base."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COR_BRANCO)
        self.app = app

        conteudo = tk.Frame(self, bg=COR_BRANCO)
        conteudo.pack(fill="x", padx=20, pady=10)

        if app.logo_small is not None:
            tk.Label(conteudo, image=app.logo_small, bg=COR_BRANCO).pack(side="left")
        else:
            tk.Label(
                conteudo,
                text="Pontual telecom",
                font=(FONTE, 16, "bold"),
                fg=COR_TEAL,
                bg=COR_BRANCO,
            ).pack(side="left")

        self.label_usuario = tk.Label(conteudo, font=(FONTE, 10), fg=COR_MUTED, bg=COR_BRANCO)
        self.label_usuario.pack(side="right")

        tk.Frame(self, bg=COR_TEAL, height=3).pack(fill="x", side="bottom")

    def atualizar(self):
        usuario = self.app.usuario
        self.label_usuario.config(text=f"Usuário: {usuario[1]}" if usuario else "")


class TelaBase(tk.Frame):
    """Tela com cabecalho da empresa e area de conteudo com fundo claro."""

    def __init__(self, parent, app):
        super().__init__(parent, bg=COR_FUNDO)
        self.app = app
        self.cabecalho = Cabecalho(self, app)
        self.cabecalho.pack(fill="x")
        self.corpo = tk.Frame(self, bg=COR_FUNDO)
        self.corpo.pack(fill="both", expand=True)

    def ao_mostrar(self):
        self.cabecalho.atualizar()

    def titulo(self, texto, cor=COR_TEXTO):
        tk.Label(
            self.corpo,
            text=texto,
            font=(FONTE, 18, "bold"),
            fg=cor,
            bg=COR_FUNDO,
        ).pack(pady=(24, 4))
        tk.Frame(self.corpo, bg=COR_TEAL, height=2, width=60).pack(pady=(0, 16))

    def card(self):
        card = tk.Frame(
            self.corpo,
            bg=COR_BRANCO,
            highlightbackground=COR_BORDA,
            highlightthickness=1,
        )
        card.pack(pady=6)
        interno = tk.Frame(card, bg=COR_BRANCO)
        interno.pack(padx=30, pady=22)
        return interno

    def campo(self, parent, rotulo, linha, show=None):
        tk.Label(
            parent,
            text=rotulo,
            font=(FONTE, 10),
            fg=COR_TEXTO,
            bg=COR_BRANCO,
            anchor="w",
        ).grid(row=linha, column=0, sticky="e", padx=(0, 12), pady=7)
        entrada = ttk.Entry(parent, width=30, font=(FONTE, 10), show=show or "")
        entrada.grid(row=linha, column=1, pady=7)
        return entrada

    def botao_voltar(self):
        botao_secundario(
            self.corpo, "Voltar ao menu", lambda: self.app.mostrar(TelaMenu)
        ).pack(pady=(14, 0))


class SeletorProduto(tk.Frame):
    """Busca de produto por nome, tipo ou tag, com lista para escolher o resultado."""

    def __init__(self, parent):
        super().__init__(parent, bg=COR_BRANCO)

        linha_busca = tk.Frame(self, bg=COR_BRANCO)
        linha_busca.pack(fill="x")
        tk.Label(
            linha_busca,
            text="Produto:",
            font=(FONTE, 10),
            fg=COR_TEXTO,
            bg=COR_BRANCO,
        ).pack(side="left", padx=(0, 12))
        self.entry_termo = ttk.Entry(linha_busca, width=26, font=(FONTE, 10))
        self.entry_termo.pack(side="left")
        self.entry_termo.bind("<Return>", lambda evento: self.buscar())
        botao_secundario(linha_busca, "Buscar", self.buscar).pack(side="left", padx=(10, 0))

        colunas = ("id", "nome", "tipo", "tag", "quantidade")
        self.tree = ttk.Treeview(
            self,
            columns=colunas,
            show="headings",
            style="Pontual.Treeview",
            height=4,
        )
        for coluna, titulo, largura in zip(
            colunas,
            ("ID", "Nome", "Tipo", "Tag", "Qtd"),
            (40, 150, 120, 90, 50),
        ):
            self.tree.heading(coluna, text=titulo)
            self.tree.column(coluna, width=largura, anchor="w")
        self.tree.pack(fill="x", pady=(10, 0))

    def buscar(self):
        termo = self.entry_termo.get().strip()
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            produtos = buscar_produto(termo)
        except Exception as erro:
            messagebox.showerror("Erro na busca", str(erro))
            return
        if not produtos:
            messagebox.showinfo("Busca", "Nenhum produto foi encontrado")
            return
        for produto in produtos:
            self.tree.insert("", "end", values=produto)
        if len(produtos) == 1:
            unico = self.tree.get_children()[0]
            self.tree.selection_set(unico)

    def id_selecionado(self):
        selecao = self.tree.selection()
        if not selecao:
            return None
        return int(self.tree.item(selecao[0], "values")[0])

    def limpar(self):
        self.entry_termo.delete(0, tk.END)
        for item in self.tree.get_children():
            self.tree.delete(item)


class TelaLogin(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=COR_FUNDO)
        self.app = app

        centro = tk.Frame(self, bg=COR_FUNDO)
        centro.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(
            centro,
            bg=COR_BRANCO,
            highlightbackground=COR_BORDA,
            highlightthickness=1,
        )
        card.pack()
        interno = tk.Frame(card, bg=COR_BRANCO)
        interno.pack(padx=48, pady=36)

        if app.logo is not None:
            tk.Label(interno, image=app.logo, bg=COR_BRANCO).pack(pady=(0, 8))
        else:
            tk.Label(
                interno,
                text="Pontual telecom",
                font=(FONTE, 22, "bold"),
                fg=COR_TEAL,
                bg=COR_BRANCO,
            ).pack(pady=(0, 8))

        tk.Label(
            interno,
            text="Sistema de Controle de Estoque",
            font=(FONTE, 11),
            fg=COR_MUTED,
            bg=COR_BRANCO,
        ).pack(pady=(0, 22))

        form = tk.Frame(interno, bg=COR_BRANCO)
        form.pack()

        tk.Label(form, text="Login", font=(FONTE, 10), fg=COR_TEXTO, bg=COR_BRANCO, anchor="w").grid(
            row=0, column=0, sticky="w"
        )
        self.entry_login = ttk.Entry(form, width=32, font=(FONTE, 11))
        self.entry_login.grid(row=1, column=0, pady=(2, 12), ipady=3)

        tk.Label(form, text="Senha", font=(FONTE, 10), fg=COR_TEXTO, bg=COR_BRANCO, anchor="w").grid(
            row=2, column=0, sticky="w"
        )
        self.entry_senha = ttk.Entry(form, width=32, font=(FONTE, 11), show="•")
        self.entry_senha.grid(row=3, column=0, pady=(2, 20), ipady=3)
        self.entry_senha.bind("<Return>", lambda evento: self.entrar())

        botao_primario(interno, "Entrar", self.entrar).pack(fill="x")

        tk.Frame(card, bg=COR_TEAL, height=4).pack(fill="x", side="bottom")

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


class TelaMenu(TelaBase):
    def __init__(self, parent, app):
        super().__init__(parent, app)

        self.label_bemvindo = tk.Label(
            self.corpo, font=(FONTE, 17, "bold"), fg=COR_TEXTO, bg=COR_FUNDO
        )
        self.label_bemvindo.pack(pady=(28, 2))
        tk.Label(
            self.corpo,
            text="O que você deseja fazer?",
            font=(FONTE, 11),
            fg=COR_MUTED,
            bg=COR_FUNDO,
        ).pack(pady=(0, 20))

        grade = tk.Frame(self.corpo, bg=COR_FUNDO)
        grade.pack()

        opcoes = [
            ("Cadastrar Produto", "Adicionar item novo ao estoque", COR_PRIMARIA, TelaCadastrarProduto),
            ("Registrar Entrada", "Chegada de itens no estoque", COR_VERDE, TelaEntrada),
            ("Registrar Saída", "Retirada de itens do estoque", COR_VERMELHO, TelaSaida),
            ("Listar Produtos", "Ver todos os itens e quantidades", COR_PRIMARIA, TelaListarProdutos),
            ("Histórico", "Movimentações registradas", COR_PRIMARIA, TelaHistorico),
            ("Sair (logout)", "Encerrar a sessão atual", COR_MUTED, None),
        ]

        for i, (titulo, descricao, cor, tela) in enumerate(opcoes):
            comando = (lambda t=tela: app.mostrar(t)) if tela else app.logout
            cartao = tk.Frame(
                grade,
                bg=COR_BRANCO,
                highlightbackground=COR_BORDA,
                highlightthickness=1,
                cursor="hand2",
            )
            cartao.grid(row=i // 3, column=i % 3, padx=10, pady=10, sticky="nsew")

            faixa = tk.Frame(cartao, bg=cor, height=4)
            faixa.pack(fill="x")
            texto_titulo = tk.Label(
                cartao, text=titulo, font=(FONTE, 12, "bold"), fg=cor, bg=COR_BRANCO
            )
            texto_titulo.pack(padx=18, pady=(14, 2))
            texto_desc = tk.Label(
                cartao,
                text=descricao,
                font=(FONTE, 9),
                fg=COR_MUTED,
                bg=COR_BRANCO,
                wraplength=170,
            )
            texto_desc.pack(padx=18, pady=(0, 14))

            for alvo in (cartao, texto_titulo, texto_desc, faixa):
                alvo.bind("<Button-1>", lambda evento, c=comando: c())

    def ao_mostrar(self):
        super().ao_mostrar()
        usuario = self.app.usuario
        nome = usuario[1] if usuario else ""
        self.label_bemvindo.config(text=f"Bem-vindo, {nome}")


class TelaCadastrarProduto(TelaBase):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.titulo("Cadastrar Produto")

        form = self.card()
        self.entry_nome = self.campo(form, "Nome:", 0)
        self.entry_tipo = self.campo(form, "Tipo:", 1)
        self.entry_tag = self.campo(form, "Tag:", 2)
        self.entry_quantidade = self.campo(form, "Quantidade inicial:", 3)

        botao_primario(form, "Cadastrar", self.cadastrar).grid(
            row=4, column=0, columnspan=2, pady=(18, 0), sticky="ew"
        )
        self.botao_voltar()

    def ao_mostrar(self):
        super().ao_mostrar()
        for entrada in (self.entry_nome, self.entry_tipo, self.entry_tag, self.entry_quantidade):
            entrada.delete(0, tk.END)
        self.entry_nome.focus_set()

    def cadastrar(self):
        nome = self.entry_nome.get().strip()
        tipo = self.entry_tipo.get().strip()
        tag = self.entry_tag.get().strip()
        quantidade_texto = self.entry_quantidade.get().strip()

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


class TelaEntrada(TelaBase):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.titulo("Registrar Entrada", cor=COR_VERDE)

        form = self.card()
        self.seletor = SeletorProduto(form)
        self.seletor.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self.entry_quantidade = self.campo(form, "Quantidade:", 1)

        botao_primario(
            form, "Registrar Entrada", self.registrar, cor=COR_VERDE, hover="#02A05F"
        ).grid(row=2, column=0, columnspan=2, pady=(18, 0), sticky="ew")
        self.botao_voltar()

    def ao_mostrar(self):
        super().ao_mostrar()
        self.seletor.limpar()
        self.entry_quantidade.delete(0, tk.END)
        self.seletor.entry_termo.focus_set()

    def registrar(self):
        id_produto = self.seletor.id_selecionado()
        if id_produto is None:
            messagebox.showerror("Erro", "Busque o produto pelo nome e selecione um na lista")
            return
        try:
            quantidade = int(self.entry_quantidade.get().strip())
        except ValueError:
            messagebox.showerror("Erro", "Quantidade deve ser um numero inteiro")
            return

        id_usuario = self.app.usuario[0]
        try:
            entrada_produto(id_usuario, id_produto, quantidade)
        except ValueError as erro:
            messagebox.showerror("Erro ao registrar entrada", str(erro))
            return

        messagebox.showinfo("Sucesso", "Entrada registrada com sucesso!")
        self.app.mostrar(TelaMenu)


class TelaSaida(TelaBase):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.titulo("Registrar Saída", cor=COR_VERMELHO)

        form = self.card()
        self.seletor = SeletorProduto(form)
        self.seletor.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self.entry_quantidade = self.campo(form, "Quantidade:", 1)
        self.entry_destino = self.campo(form, "Destino/Finalidade:", 2)

        botao_primario(
            form, "Registrar Saída", self.registrar, cor=COR_VERMELHO, hover="#E74C3C"
        ).grid(row=3, column=0, columnspan=2, pady=(18, 0), sticky="ew")
        self.botao_voltar()

    def ao_mostrar(self):
        super().ao_mostrar()
        self.seletor.limpar()
        self.entry_quantidade.delete(0, tk.END)
        self.entry_destino.delete(0, tk.END)
        self.seletor.entry_termo.focus_set()

    def registrar(self):
        id_produto = self.seletor.id_selecionado()
        if id_produto is None:
            messagebox.showerror("Erro", "Busque o produto pelo nome e selecione um na lista")
            return
        try:
            quantidade = int(self.entry_quantidade.get().strip())
        except ValueError:
            messagebox.showerror("Erro", "Quantidade deve ser um numero inteiro")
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


class TelaListarProdutos(TelaBase):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.titulo("Produtos em Estoque")

        colunas = ("id", "nome", "tipo", "tag", "quantidade")
        self.tree = ttk.Treeview(
            self.corpo, columns=colunas, show="headings", style="Pontual.Treeview"
        )
        for coluna, titulo, largura in zip(
            colunas,
            ("ID", "Nome", "Tipo", "Tag", "Quantidade"),
            (60, 220, 160, 120, 100),
        ):
            self.tree.heading(coluna, text=titulo)
            self.tree.column(coluna, width=largura, anchor="w")
        self.tree.tag_configure("zebra", background=COR_ZEBRA)
        self.tree.pack(fill="both", expand=True, padx=32, pady=6)

        rodape = tk.Frame(self.corpo, bg=COR_FUNDO)
        rodape.pack(pady=(6, 16))
        botao_secundario(rodape, "Atualizar", self.carregar).pack(side="left", padx=6)
        botao_secundario(
            rodape, "Voltar ao menu", lambda: app.mostrar(TelaMenu)
        ).pack(side="left", padx=6)

    def ao_mostrar(self):
        super().ao_mostrar()
        self.carregar()

    def carregar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            produtos = listar_produtos()
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))
            return
        for i, produto in enumerate(produtos):
            tags = ("zebra",) if i % 2 else ()
            self.tree.insert("", "end", values=produto, tags=tags)


class TelaHistorico(TelaBase):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.titulo("Histórico de Movimentações")

        colunas = ("id", "produto", "usuario", "tipo", "quantidade", "destino", "data")
        titulos = ("ID", "Produto", "Usuário", "Tipo", "Qtd", "Destino", "Data")
        larguras = (50, 170, 130, 80, 60, 150, 140)
        self.tree = ttk.Treeview(
            self.corpo, columns=colunas, show="headings", style="Pontual.Treeview"
        )
        for coluna, titulo, largura in zip(colunas, titulos, larguras):
            self.tree.heading(coluna, text=titulo)
            self.tree.column(coluna, width=largura, anchor="w")
        self.tree.tag_configure("entrada", foreground=COR_VERDE)
        self.tree.tag_configure("saida", foreground=COR_VERMELHO)
        self.tree.pack(fill="both", expand=True, padx=32, pady=6)

        rodape = tk.Frame(self.corpo, bg=COR_FUNDO)
        rodape.pack(pady=(6, 16))
        botao_secundario(rodape, "Atualizar", self.carregar).pack(side="left", padx=6)
        botao_secundario(
            rodape, "Voltar ao menu", lambda: app.mostrar(TelaMenu)
        ).pack(side="left", padx=6)

    def ao_mostrar(self):
        super().ao_mostrar()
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
            tipo = movimentacao[3]
            valores = ["—" if valor is None else valor for valor in movimentacao]
            self.tree.insert("", "end", values=valores, tags=(tipo,))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Estoque - Pontual Telecom")
        self.geometry("940x760")
        self.configure(bg=COR_FUNDO)
        self.usuario = None

        self.logo = carregar_logo("logo.png")
        self.logo_small = carregar_logo("logo_small.png")
        if self.logo is not None:
            self.iconphoto(True, self.logo)

        self._configurar_estilos()

        container = tk.Frame(self, bg=COR_FUNDO)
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

    def _configurar_estilos(self):
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure(
            "Pontual.Treeview",
            background=COR_BRANCO,
            fieldbackground=COR_BRANCO,
            foreground=COR_TEXTO,
            font=(FONTE, 10),
            rowheight=28,
            bordercolor=COR_BORDA,
        )
        estilo.configure(
            "Pontual.Treeview.Heading",
            background=COR_PRIMARIA,
            foreground=COR_BRANCO,
            font=(FONTE, 10, "bold"),
            relief="flat",
        )
        estilo.map(
            "Pontual.Treeview.Heading",
            background=[("active", COR_PRIMARIA_HOVER)],
        )
        estilo.map(
            "Pontual.Treeview",
            background=[("selected", COR_PRIMARIA_HOVER)],
            foreground=[("selected", COR_BRANCO)],
        )
        estilo.configure("TEntry", fieldbackground=COR_BRANCO, bordercolor=COR_BORDA)

    def mostrar(self, tela_cls):
        frame = self.frames[tela_cls]
        frame.ao_mostrar()
        frame.tkraise()

    def logout(self):
        self.usuario = None
        self.mostrar(TelaLogin)

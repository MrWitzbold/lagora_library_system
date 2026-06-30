import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import os

ARQ_ALUNOS = "alunos.txt"
ARQ_RETIRADAS = "retiradas.txt"
ARQ_DEVOLUCOES = "devolucoes.txt"


# ============================================================
# UTILIDADES
# ============================================================

def garantir_arquivos():
    for arq in [ARQ_ALUNOS, ARQ_RETIRADAS, ARQ_DEVOLUCOES]:
        if not os.path.exists(arq):
            open(arq, "w", encoding="utf-8").close()


def ler_linhas(arquivo):
    with open(arquivo, "r", encoding="utf-8") as f:
        return [linha.strip() for linha in f if linha.strip()]


def adicionar_linha(arquivo, texto):
    with open(arquivo, "a", encoding="utf-8") as f:
        f.write(texto + "\n")


# ============================================================
# ALUNOS
# ============================================================

def carregar_alunos():
    alunos = []

    for linha in ler_linhas(ARQ_ALUNOS):
        try:
            nome, turma = linha.split("|")
            alunos.append({
                "nome": nome,
                "turma": turma
            })
        except:
            pass

    return alunos


def aluno_existe(nome):
    nome = nome.lower().strip()

    for aluno in carregar_alunos():
        if aluno["nome"].lower() == nome:
            return True

    return False


def obter_turma(nome):
    nome = nome.lower().strip()

    for aluno in carregar_alunos():
        if aluno["nome"].lower() == nome:
            return aluno["turma"]

    return ""


# ============================================================
# RETIRADAS / DEVOLUÇÕES
# ============================================================

def carregar_retiradas():
    dados = []

    for linha in ler_linhas(ARQ_RETIRADAS):
        try:
            aluno, livro, data = linha.split("|")
            dados.append({
                "aluno": aluno,
                "livro": livro,
                "data": data
            })
        except:
            pass

    return dados


def carregar_devolucoes():
    dados = []

    for linha in ler_linhas(ARQ_DEVOLUCOES):
        try:
            aluno, data = linha.split("|")
            dados.append({
                "aluno": aluno,
                "data": data
            })
        except:
            pass

    return dados


def livros_pendentes(nome):
    retiradas = [
        r for r in carregar_retiradas()
        if r["aluno"].lower() == nome.lower()
    ]

    devolucoes = len([
        d for d in carregar_devolucoes()
        if d["aluno"].lower() == nome.lower()
    ])

    pendentes = retiradas[devolucoes:]

    return pendentes


# ============================================================
# AUTOCOMPLETE
# ============================================================

class AutoCompleteEntry(tk.Entry):

    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)

        self.lista = tk.Listbox(master, height=5)
        self.lista.bind("<<ListboxSelect>>", self.escolher)

        self.bind("<KeyRelease>", self.atualizar)

    def nomes(self):
        return [a["nome"] for a in carregar_alunos()]

    def atualizar(self, event=None):

        texto = self.get().strip()

        self.lista.place_forget()

        if not texto:
            return

        encontrados = []

        for nome in self.nomes():
            if nome.lower().startswith(texto.lower()):
                encontrados.append(nome)

        if not encontrados:
            return

        # completa sozinho se sobrar apenas um
        if len(encontrados) == 1:
            unico = encontrados[0]

            if unico.lower() != texto.lower():
                self.delete(0, tk.END)
                self.insert(0, unico)

                self.selection_range(len(texto), tk.END)

        self.lista.delete(0, tk.END)

        for nome in encontrados[:10]:
            self.lista.insert(tk.END, nome)

        self.lista.place(
            x=self.winfo_x(),
            y=self.winfo_y() + self.winfo_height(),
            width=self.winfo_width()
        )

    def escolher(self, event):
        if not self.lista.curselection():
            return

        nome = self.lista.get(self.lista.curselection()[0])

        self.delete(0, tk.END)
        self.insert(0, nome)

        self.lista.place_forget()


# ============================================================
# GUI
# ============================================================

garantir_arquivos()

root = tk.Tk()
root.title("Lagora Biblioteca - EMEF Sargento Manoel Raymundo")
root.geometry("900x600")
root.iconbitmap("logo.ico")

style = ttk.Style()
style.theme_use("clam")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=10, pady=10)

# ============================================================
# ABA CADASTRO
# ============================================================

aba1 = ttk.Frame(notebook)
notebook.add(aba1, text="Cadastrar Aluno")

ttk.Label(aba1, text="Nome").pack(pady=5)

entry_nome = ttk.Entry(aba1, width=50)
entry_nome.pack()

ttk.Label(aba1, text="Turma").pack(pady=5)

entry_turma = ttk.Entry(aba1, width=20)
entry_turma.pack()


def cadastrar_aluno():

    nome = entry_nome.get().strip()
    turma = entry_turma.get().strip()

    if not nome or not turma:
        messagebox.showerror("Erro", "Preencha tudo.")
        return

    for aluno in carregar_alunos():
        if aluno["nome"].lower() == nome.lower():
            messagebox.showerror("Erro", "Aluno já existe.")
            return

    adicionar_linha(
        ARQ_ALUNOS,
        f"{nome}|{turma}"
    )

    entry_nome.delete(0, tk.END)
    entry_turma.delete(0, tk.END)

    messagebox.showinfo("Sucesso", "Aluno cadastrado.")


ttk.Button(
    aba1,
    text="Cadastrar",
    command=cadastrar_aluno
).pack(pady=15)

# ============================================================
# ABA RETIRADA
# ============================================================

aba2 = ttk.Frame(notebook)
notebook.add(aba2, text="Retirada")

ttk.Label(aba2, text="Aluno").pack(pady=5)

ret_aluno = AutoCompleteEntry(aba2, width=50)
ret_aluno.pack()

ttk.Label(aba2, text="Livro").pack(pady=5)

ret_livro = ttk.Entry(aba2, width=50)
ret_livro.pack()


def registrar_retirada():

    aluno = ret_aluno.get().strip()
    livro = ret_livro.get().strip()

    if not aluno_existe(aluno):
        messagebox.showerror(
            "Erro",
            "Aluno não encontrado."
        )
        return

    if not livro:
        return

    data = datetime.now().strftime("%Y-%m-%d")

    adicionar_linha(
        ARQ_RETIRADAS,
        f"{aluno}|{livro}|{data}"
    )

    ret_livro.delete(0, tk.END)

    messagebox.showinfo(
        "Sucesso",
        "Retirada registrada."
    )


ttk.Button(
    aba2,
    text="Registrar Retirada",
    command=registrar_retirada
).pack(pady=15)

# ============================================================
# ABA DEVOLUÇÃO
# ============================================================

aba3 = ttk.Frame(notebook)
notebook.add(aba3, text="Devolução")

ttk.Label(aba3, text="Aluno").pack(pady=5)

dev_aluno = AutoCompleteEntry(aba3, width=50)
dev_aluno.pack()


def registrar_devolucao():

    nome = dev_aluno.get().strip()

    if not aluno_existe(nome):
        messagebox.showerror(
            "Erro",
            "Aluno não encontrado."
        )
        return

    if not livros_pendentes(nome):
        messagebox.showinfo(
            "Aviso",
            "Este aluno não possui livros pendentes."
        )
        return

    data = datetime.now().strftime("%Y-%m-%d")

    adicionar_linha(
        ARQ_DEVOLUCOES,
        f"{nome}|{data}"
    )

    messagebox.showinfo(
        "Sucesso",
        "Devolução registrada."
    )


ttk.Button(
    aba3,
    text="Registrar Devolução",
    command=registrar_devolucao
).pack(pady=15)

# ============================================================
# ABA CONSULTA
# ============================================================

aba4 = ttk.Frame(notebook)
notebook.add(aba4, text="Consultar")

ttk.Label(aba4, text="Aluno").pack(pady=5)

con_aluno = AutoCompleteEntry(aba4, width=50)
con_aluno.pack()

resultado = tk.Text(
    aba4,
    height=20,
    width=80
)
resultado.pack(pady=10)


def consultar():

    resultado.delete("1.0", tk.END)

    nome = con_aluno.get().strip()

    if not aluno_existe(nome):
        resultado.insert(tk.END, "Aluno não encontrado.")
        return

    turma = obter_turma(nome)

    pendentes = livros_pendentes(nome)

    resultado.insert(
        tk.END,
        f"Aluno: {nome}\n"
    )

    resultado.insert(
        tk.END,
        f"Turma: {turma}\n\n"
    )

    resultado.insert(
        tk.END,
        f"Livros pendentes: {len(pendentes)}\n\n"
    )

    for livro in pendentes[-2:]:
        resultado.insert(
            tk.END,
            f"{livro['livro']}\n"
        )

        resultado.insert(
            tk.END,
            f"Retirado em: {livro['data']}\n\n"
        )


ttk.Button(
    aba4,
    text="Consultar",
    command=consultar
).pack()

# ============================================================
# ABA ATRASOS
# ============================================================

aba5 = ttk.Frame(notebook)
notebook.add(aba5, text="Atrasados")

texto_atrasos = tk.Text(
    aba5,
    height=25,
    width=90
)
texto_atrasos.pack(pady=10)


def verificar_atrasos():

    texto_atrasos.delete("1.0", tk.END)

    hoje = datetime.now()

    encontrados = False

    for aluno in carregar_alunos():

        pendentes = livros_pendentes(
            aluno["nome"]
        )

        for livro in pendentes:

            data = datetime.strptime(
                livro["data"],
                "%Y-%m-%d"
            )

            dias = (hoje - data).days

            if dias > 7:

                encontrados = True

                texto_atrasos.insert(
                    tk.END,
                    f"{aluno['nome']}\n"
                )

                texto_atrasos.insert(
                    tk.END,
                    f"Livro: {livro['livro']}\n"
                )

                texto_atrasos.insert(
                    tk.END,
                    f"{dias} dias de atraso\n\n"
                )

    if not encontrados:
        texto_atrasos.insert(
            tk.END,
            "Nenhum atraso encontrado."
        )


ttk.Button(
    aba5,
    text="Verificar Atrasos",
    command=verificar_atrasos
).pack()

root.mainloop()
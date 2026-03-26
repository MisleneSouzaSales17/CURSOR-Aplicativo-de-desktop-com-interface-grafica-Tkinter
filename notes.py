# notes.py
import tkinter as tk
from tkinter import filedialog, messagebox

class EditorNotas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bloco de Notas Simples")
        self._arquivo_atual = None
        self._alterado = False

        self._criar_widgets()
        self._criar_menu()
        self._criar_atalhos()
        self._atualizar_status()

        self.protocol("WM_DELETE_WINDOW", self._ao_sair)

    def _criar_widgets(self):
        # Frame principal para conter numeração + texto
        frame = tk.Frame(self)
        frame.pack(expand=True, fill="both")

        # Canvas para numeração de linhas
        self.linha_canvas = tk.Canvas(frame, width=40, bg="#f0f0f0")
        self.linha_canvas.pack(side="left", fill="y")

        # Área de texto principal
        self.texto = tk.Text(frame, wrap="word", undo=True)
        self.texto.pack(side="right", expand=True, fill="both")

        # Barra de status
        self.status = tk.Label(self, text="", anchor="w")
        self.status.pack(fill="x", side="bottom")

        # Eventos para atualizar numeração e status
        self.texto.bind("<KeyRelease>", self._marcar_alterado)
        self.texto.bind("<ButtonRelease>", self._atualizar_status)
        self.texto.bind("<MouseWheel>", self._atualizar_linhas)  # rolagem
        self.texto.bind("<KeyRelease>", self._atualizar_linhas)

    def _criar_menu(self):
        menu_bar = tk.Menu(self)
        self.config(menu=menu_bar)

        menu_arquivo = tk.Menu(menu_bar, tearoff=0)
        menu_arquivo.add_command(label="Novo (Ctrl+N)", command=self.novo_arquivo)
        menu_arquivo.add_command(label="Abrir (Ctrl+O)", command=self.abrir_arquivo)
        menu_arquivo.add_command(label="Salvar (Ctrl+S)", command=self.salvar_arquivo)
        menu_arquivo.add_command(label="Salvar como...", command=self.salvar_como)
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Sair (Ctrl+Q)", command=self._ao_sair)
        menu_bar.add_cascade(label="Arquivo", menu=menu_arquivo)

        menu_edicao = tk.Menu(menu_bar, tearoff=0)
        menu_edicao.add_command(label="Desfazer (Ctrl+Z)", command=lambda: self.texto.event_generate("<<Undo>>"))
        menu_edicao.add_command(label="Refazer (Ctrl+Y)", command=lambda: self.texto.event_generate("<<Redo>>"))
        menu_edicao.add_separator()
        menu_edicao.add_command(label="Copiar (Ctrl+C)", command=lambda: self.texto.event_generate("<<Copy>>"))
        menu_edicao.add_command(label="Colar (Ctrl+V)", command=lambda: self.texto.event_generate("<<Paste>>"))
        menu_edicao.add_command(label="Recortar (Ctrl+X)", command=lambda: self.texto.event_generate("<<Cut>>"))
        menu_edicao.add_separator()
        menu_edicao.add_command(label="Selecionar Tudo (Ctrl+A)", command=self.selecionar_tudo)
        menu_bar.add_cascade(label="Edição", menu=menu_edicao)

        menu_ajuda = tk.Menu(menu_bar, tearoff=0)
        menu_ajuda.add_command(label="Sobre", command=self.sobre)
        menu_bar.add_cascade(label="Ajuda", menu=menu_ajuda)

    def _criar_atalhos(self):
        self.bind("<Control-n>", self.novo_arquivo)
        self.bind("<Control-o>", self.abrir_arquivo)
        self.bind("<Control-s>", self.salvar_arquivo)
        self.bind("<Control-q>", lambda e: self._ao_sair())
        self.bind("<Control-a>", self.selecionar_tudo)
        self.bind("<Control-z>", lambda e: self.texto.event_generate("<<Undo>>"))
        self.bind("<Control-y>", lambda e: self.texto.event_generate("<<Redo>>"))

    def novo_arquivo(self, event=None):
        if self._confirmar_salvar():
            self.texto.delete("1.0", tk.END)
            self._arquivo_atual = None
            self._alterado = False
            self._atualizar_status()
            self._atualizar_linhas()

    def abrir_arquivo(self, event=None):
        if not self._confirmar_salvar():
            return
        caminho = filedialog.askopenfilename(
            title="Abrir arquivo",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")]
        )
        if caminho:
            try:
                with open(caminho, "r", encoding="utf-8") as arquivo:
                    self.texto.delete("1.0", tk.END)
                    self.texto.insert(tk.END, arquivo.read())
                self._arquivo_atual = caminho
                self._alterado = False
                self._atualizar_status()
                self._atualizar_linhas()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível abrir o arquivo:\n{e}")

    def salvar_arquivo(self, event=None):
        if self._arquivo_atual:
            try:
                with open(self._arquivo_atual, "w", encoding="utf-8") as arquivo:
                    conteudo = self.texto.get("1.0", tk.END)
                    arquivo.write(conteudo)
                self._alterado = False
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível salvar o arquivo:\n{e}")
        else:
            self.salvar_como()

    def salvar_como(self, event=None):
        caminho = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")]
        )
        if caminho:
            try:
                with open(caminho, "w", encoding="utf-8") as arquivo:
                    conteudo = self.texto.get("1.0", tk.END)
                    arquivo.write(conteudo)
                self._arquivo_atual = caminho
                self._alterado = False
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível salvar o arquivo:\n{e}")

    def selecionar_tudo(self, event=None):
        self.texto.tag_add("sel", "1.0", tk.END)
        return "break"

    def _atualizar_status(self, event=None):
        pos = self.texto.index(tk.INSERT)
        linha, coluna = pos.split(".")
        conteudo = self.texto.get("1.0", tk.END).strip()
        num_chars = len(conteudo)
        num_palavras = len(conteudo.split())
        self.status.config(
            text=f"Linha {linha}, Coluna {coluna} | {num_chars} caracteres | {num_palavras} palavras"
        )

    def _marcar_alterado(self, event=None):
        self._alterado = True
        self._atualizar_status()
        self._atualizar_linhas()

    def _confirmar_salvar(self):
        if self._alterado:
            resposta = messagebox.askyesnocancel("Salvar alterações", "Deseja salvar antes de continuar?")
            if resposta:  # Sim
                self.salvar_arquivo()
                return True
            elif resposta is None:  # Cancelar
                return False
            else:  # Não
                return True
        return True

    def _ao_sair(self):
        if self._confirmar_salvar():
            self.destroy()

    def sobre(self):
        messagebox.showinfo(
            "Sobre",
            "Bloco de Notas Simples\n\nCriado em Python com Tkinter.\nExemplo didático de editor de texto."
        )

    def _atualizar_linhas(self, event=None):
        # Limpa canvas
        self.linha_canvas.delete("all")
        # Número de linhas visíveis
        num_linhas = int(self.texto.index("end-1c").split(".")[0])
        for i in range(1, num_linhas + 1):
            y = self.texto.dlineinfo(f"{i}.0")
            if y:
                self.linha_canvas.create_text(2, y[1], anchor="nw", text=str(i))

if __name__ == "__main__":
    app = EditorNotas()
    app.mainloop()


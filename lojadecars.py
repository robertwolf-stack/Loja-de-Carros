import os
import sys
import json
import tkinter as tk
from tkinter import messagebox, filedialog
import customtkinter as ctk
from PIL import Image, ImageTk

# Configuração Global de Tema CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

ARQUIVO_BANCO_DADOS = "estoque.json"


# ==============================================================================
# CAMADA DE LÓGICA DE NEGÓCIOS / DADOS
# ==============================================================================

class RobCarsSystem:
    """Gerenciador do estoque de automóveis com salvamento automático."""

    def __init__(self):
        self.estoque = []
        self._carregar_dados()

    def _carregar_dados(self):
        """Carrega os dados salvos do arquivo JSON se ele existir."""
        if os.path.exists(ARQUIVO_BANCO_DADOS):
            try:
                with open(ARQUIVO_BANCO_DADOS, "r", encoding="utf-8") as f:
                    self.estoque = json.load(f)
            except Exception:
                self.estoque = []
        else:
            self.estoque = []

    def _salvar_dados(self):
        """Salva a lista de estoque no arquivo JSON."""
        try:
            with open(ARQUIVO_BANCO_DADOS, "w", encoding="utf-8") as f:
                json.dump(self.estoque, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Erro ao salvar dados: {e}")

    def contar_repetidos(self, marca: str, modelo: str, cor: str) -> int:
        """Conta quantos carros exatamente iguais existem no estoque."""
        count = 0
        for car in self.estoque:
            if (car['marca'].strip().lower() == marca.strip().lower() and
                    car['modelo'].strip().lower() == modelo.strip().lower() and
                    car['cor'].strip().lower() == cor.strip().lower()):
                count += 1
        return count

    def cadastrar_veiculo(self, marca: str, modelo: str, cor: str, valor_str: str, caminho_imagem: str) -> tuple:
        if not marca.strip() or not modelo.strip() or not cor.strip() or not valor_str.strip():
            return False, "Todos os campos do formulário são de preenchimento obrigatório!"

        try:
            valor_limpo = valor_str.replace("R$", "").replace(".", "").replace(",", ".").strip()
            valor = float(valor_limpo)
            if valor <= 0:
                return False, "O valor do veículo deve ser maior que zero."
        except ValueError:
            return False, "Por favor, informe um valor numérico válido para o automóvel."

        qtd_existente = self.contar_repetidos(marca, modelo, cor)

        if qtd_existente >= 5:
            return False, f"Limite atingido! O estoque já possui {qtd_existente} veículos idênticos ({marca} {modelo} - {cor})."
        else:
            img_final = caminho_imagem if (caminho_imagem and os.path.exists(caminho_imagem)) else ""

            novo_carro = {
                "marca": marca.strip().title(),
                "modelo": modelo.strip().title(),
                "cor": cor.strip().title(),
                "valor": valor,
                "imagem": img_final
            }
            self.estoque.append(novo_carro)
            self._salvar_dados()  # Salva as alterações no arquivo JSON
            return True, f"Automóvel {novo_carro['marca']} {novo_carro['modelo']} cadastrado e salvo com sucesso!"

    def realizar_compra(self, index: int) -> tuple:
        if 0 <= index < len(self.estoque):
            carro = self.estoque.pop(index)
            self._salvar_dados()  # Salva a remoção do carro
            return True, f"Parabéns! Você adquiriu o {carro['marca']} {carro['modelo']}!"
        else:
            return False, "Veículo não encontrado."


# ==============================================================================
# INTERFACE GRÁFICA PROFISSIONAL (CUSTOMTKINTER)
# ==============================================================================

class RobCarsApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("RobCars - Concessionária Premium")
        self.geometry("1100x720")
        self.minsize(950, 650)
        self.configure(fg_color="#0F0F12")

        self.sistema = RobCarsSystem()
        self.caminho_img_selecionada = ""

        self._criar_header()
        self._criar_navegacao()

        self.main_container = ctk.CTkFrame(self, fg_color="#141419", corner_radius=15)
        self.main_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.mostrar_showroom()

    def _criar_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="#18181F", height=90, corner_radius=0)
        header_frame.pack(fill="x", side="top", pady=(0, 15))

        logo_container = ctk.CTkFrame(header_frame, fg_color="transparent")
        logo_container.pack(side="left", padx=25, pady=10)

        lbl_logo_txt = ctk.CTkLabel(
            logo_container,
            text="ROBCARS",
            font=ctk.CTkFont(family="Arial", size=32, weight="bold"),
            text_color="#DC2626"
        )
        lbl_logo_txt.pack(side="left")
        lbl_sub = ctk.CTkLabel(logo_container, text=" | PREMIUM MOTORS", font=ctk.CTkFont(size=14),
                               text_color="#FFFFFF")
        lbl_sub.pack(side="left", padx=5)

        tagline = ctk.CTkLabel(
            header_frame,
            text="EXCLUSIVIDADE & PERFORMANCE",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#9CA3AF"
        )
        tagline.pack(side="right", padx=30)

    def _criar_navegacao(self):
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="x", padx=20, pady=(0, 10))

        btn_showroom = ctk.CTkButton(
            nav_frame,
            text="🚗 Showroom de Veículos",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#DC2626",
            hover_color="#B91C1C",
            height=40,
            width=200,
            command=self.mostrar_showroom
        )
        btn_showroom.pack(side="left", padx=(0, 10))

        btn_cadastrar = ctk.CTkButton(
            nav_frame,
            text="➕ Cadastrar Automóvel",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#262626",
            hover_color="#3B3B3B",
            border_color="#DC2626",
            border_width=1,
            height=40,
            width=200,
            command=self.mostrar_cadastro
        )
        btn_cadastrar.pack(side="left")

    def _limpar_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()

    def mostrar_showroom(self):
        self._limpar_container()

        title_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=15)

        lbl_titulo = ctk.CTkLabel(
            title_frame,
            text="Automóveis Disponíveis para Compra",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#FFFFFF"
        )
        lbl_titulo.pack(side="left")

        lbl_qtd = ctk.CTkLabel(
            title_frame,
            text=f"Total em estoque: {len(self.sistema.estoque)} veículos",
            font=ctk.CTkFont(size=14),
            text_color="#EF4444"
        )
        lbl_qtd.pack(side="right")

        scroll_cards = ctk.CTkScrollableFrame(self.main_container, fg_color="transparent")
        scroll_cards.pack(fill="both", expand=True, padx=10, pady=10)

        if not self.sistema.estoque:
            lbl_vazio = ctk.CTkLabel(
                scroll_cards,
                text="Nenhum veículo cadastrado no momento.\nClique em 'Cadastrar Automóvel' para adicionar carros com foto.",
                font=ctk.CTkFont(size=16),
                text_color="#9CA3AF"
            )
            lbl_vazio.pack(pady=80)
            return

        cols = 3
        for idx, carro in enumerate(self.sistema.estoque):
            row = idx // cols
            col = idx % cols
            self._criar_card_carro(scroll_cards, carro, idx, row, col)

    def _criar_card_carro(self, parent, carro, index, row, col):
        card = ctk.CTkFrame(parent, fg_color="#1E1E24", corner_radius=12, border_color="#2D2D35", border_width=1)
        card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")

        img_path = carro['imagem']
        if img_path and os.path.exists(img_path):
            try:
                pil_img = Image.open(img_path)
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(270, 160))
                lbl_img = ctk.CTkLabel(card, image=ctk_img, text="")
                lbl_img.pack(padx=10, pady=(10, 5))
            except Exception:
                lbl_img = ctk.CTkLabel(card, text="[ Imagem Indisponível ]", width=270, height=160, fg_color="#111115",
                                       text_color="#9CA3AF")
                lbl_img.pack(padx=10, pady=(10, 5))
        else:
            lbl_img = ctk.CTkLabel(card, text=f"🚘 {carro['marca']} {carro['modelo']}", width=270, height=160,
                                   fg_color="#111115", font=ctk.CTkFont(size=16, weight="bold"), text_color="#DC2626")
            lbl_img.pack(padx=10, pady=(10, 5))

        lbl_modelo = ctk.CTkLabel(
            card,
            text=f"{carro['marca']} {carro['modelo']}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#FFFFFF"
        )
        lbl_modelo.pack(anchor="w", padx=15, pady=(5, 0))

        lbl_cor = ctk.CTkLabel(
            card,
            text=f"Cor: {carro['cor']}",
            font=ctk.CTkFont(size=13),
            text_color="#9CA3AF"
        )
        lbl_cor.pack(anchor="w", padx=15)

        valor_formatado = f"R$ {carro['valor']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        lbl_preco = ctk.CTkLabel(
            card,
            text=valor_formatado,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#EF4444"
        )
        lbl_preco.pack(anchor="w", padx=15, pady=5)

        btn_comprar = ctk.CTkButton(
            card,
            text="Comprar Agora",
            fg_color="#DC2626",
            hover_color="#991B1B",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=lambda i=index: self._acao_comprar_carro(i)
        )
        btn_comprar.pack(fill="x", padx=15, pady=(5, 15))

    def _acao_comprar_carro(self, index):
        carro = self.sistema.estoque[index]
        resposta = messagebox.askyesno(
            "Confirmar Compra - RobCars",
            f"Deseja realmente comprar o veículo:\n\n"
            f"Modelo: {carro['marca']} {carro['modelo']}\n"
            f"Cor: {carro['cor']}\n"
            f"Valor: R$ {carro['valor']:,.2f}?"
        )
        if resposta:
            sucesso, msg = self.sistema.realizar_compra(index)
            if sucesso:
                messagebox.showinfo("Sucesso!", msg)
                self.mostrar_showroom()
            else:
                messagebox.showerror("Erro", msg)

    def mostrar_cadastro(self):
        self._limpar_container()
        self.caminho_img_selecionada = ""

        form_frame = ctk.CTkFrame(self.main_container, fg_color="#1E1E24", corner_radius=15, width=600)
        form_frame.pack(pady=30, padx=50)

        lbl_titulo = ctk.CTkLabel(
            form_frame,
            text="Cadastro de Novo Automóvel",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#DC2626"
        )
        lbl_titulo.pack(pady=(20, 5))

        lbl_sub = ctk.CTkLabel(
            form_frame,
            text="Atenção: O sistema permite no máximo 5 veículos idênticos no estoque.",
            font=ctk.CTkFont(size=12),
            text_color="#9CA3AF"
        )
        lbl_sub.pack(pady=(0, 20))

        ctk.CTkLabel(form_frame, text="Marca (ex: BMW, Audi, Honda):", font=ctk.CTkFont(weight="bold")).pack(anchor="w",
                                                                                                             padx=40,
                                                                                                             pady=(5,
                                                                                                                   2))
        self.ent_marca = ctk.CTkEntry(form_frame, width=450, placeholder_text="Digite a marca do veículo")
        self.ent_marca.pack(padx=40, pady=(0, 10))

        ctk.CTkLabel(form_frame, text="Modelo (ex: Civic, M4, Camry):", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", padx=40, pady=(5, 2))
        self.ent_modelo = ctk.CTkEntry(form_frame, width=450, placeholder_text="Digite o modelo do automóvel")
        self.ent_modelo.pack(padx=40, pady=(0, 10))

        ctk.CTkLabel(form_frame, text="Cor do Veículo:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=40,
                                                                                               pady=(5, 2))
        self.ent_cor = ctk.CTkEntry(form_frame, width=450, placeholder_text="Ex: Vermelho, Preto, Branco")
        self.ent_cor.pack(padx=40, pady=(0, 10))

        ctk.CTkLabel(form_frame, text="Valor de Venda (R$):", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=40,
                                                                                                    pady=(5, 2))
        self.ent_valor = ctk.CTkEntry(form_frame, width=450, placeholder_text="Ex: 150000.00")
        self.ent_valor.pack(padx=40, pady=(0, 10))

        img_select_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        img_select_frame.pack(fill="x", padx=40, pady=10)

        self.lbl_img_status = ctk.CTkLabel(img_select_frame, text="Nenhuma imagem personalizada selecionada",
                                           text_color="#9CA3AF")
        self.lbl_img_status.pack(side="left")

        btn_img = ctk.CTkButton(
            img_select_frame,
            text="Selecionar Imagem",
            fg_color="#374151",
            hover_color="#4B5563",
            width=140,
            command=self._selecionar_imagem
        )
        btn_img.pack(side="right")

        btn_salvar = ctk.CTkButton(
            form_frame,
            text="Cadastrar Veículo no Estoque",
            fg_color="#DC2626",
            hover_color="#991B1B",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=45,
            width=450,
            command=self._acao_cadastrar
        )
        btn_salvar.pack(pady=25)

    def _selecionar_imagem(self):
        caminho = filedialog.askopenfilename(
            title="Selecionar Imagem do Veículo",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp")]
        )
        if caminho:
            self.caminho_img_selecionada = caminho
            nome_arquivo = os.path.basename(caminho)
            self.lbl_img_status.configure(text=f"Imagem: {nome_arquivo[:25]}...", text_color="#10B981")

    def _acao_cadastrar(self):
        marca = self.ent_marca.get()
        modelo = self.ent_modelo.get()
        cor = self.ent_cor.get()
        valor = self.ent_valor.get()

        sucesso, mensagem = self.sistema.cadastrar_veiculo(
            marca, modelo, cor, valor, self.caminho_img_selecionada
        )

        if sucesso:
            messagebox.showinfo("Sucesso", mensagem)
            self.mostrar_showroom()
        else:
            messagebox.showwarning("Atenção - RobCars", mensagem)


if __name__ == "__main__":
    app = RobCarsApp()
    app.mainloop()
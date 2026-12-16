import os, sys
import unicodedata
import pandas as pd
import csv
from PySide6 import QtWidgets, QtCore

# -------- Variáveis --------

colunas = ["cnpj", "razao_social", "natureza_juridica", "qualificacao_responsavel", "capital_social", "porte", "ente_federativo_responsavel"]

colunas_criacao = { "Natureza Juridica" : "natureza_juridica",
                   "Qualificacao responsavel": "qualificacao_responsavel",
                   "Porte": "porte",
                }

max_coluna = 2

# -------- Telas --------

# -------- Tela Principal --------

class tela_inicial(QtWidgets.QMainWindow):
    
    def __init__(self):
        super().__init__()
        
        self.df = None
        self.menu_aberto = False
        self.buscar_aberto = False
        self.criar_aberto = False
        self.checks_colunas = {}
        
        # -------- Configurações da Tela --------
        
        self.setWindowTitle("Consulta de CNPJs")
        self.setContentsMargins(0, 0, 0, 0)
        self.carregar_estilo()
        
        # -------- Widget central --------
        
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        
        
        # -------- Layouts pagina principal --------
        
        self.layout_pagina_inicial = QtWidgets.QHBoxLayout(self.central_widget)
        self.layout_pagina_inicial.setContentsMargins(0, 0, 0, 0)
        self.layout_pagina_inicial.setSpacing(0)
        
        # -------- Stack --------
        
        self.stack = QtWidgets.QStackedWidget()
        self.setContentsMargins(0, 0, 0, 0)
        self.layout_pagina_inicial.addWidget(self.stack, 1)
                        
        # -------- Widget Abrir Arquivo --------
        
        self.widget_abrir_arquivo = QtWidgets.QWidget()
        self.widget_abrir_arquivo.setObjectName("widget_abrir_arquivo")
        self.layout_abrir_arquivo = QtWidgets.QVBoxLayout(self.widget_abrir_arquivo)
        self.stack.addWidget(self.widget_abrir_arquivo)
        
                
        # -------- Botão Abrir Arquivos --------
        
        self.btn_abrir_arquivo = QtWidgets.QPushButton("Abrir arquivo")
        self.btn_abrir_arquivo.setObjectName("btn_abrir_arquivo")
        self.btn_abrir_arquivo.setFixedSize(250, 60)
        self.btn_abrir_arquivo.clicked.connect(self.pegar_caminho_csv)
        self.layout_abrir_arquivo.addWidget(self.btn_abrir_arquivo, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        
        # -------- Widget Visão Geral --------
        
        self.widget_geral = QtWidgets.QWidget()
        self.widget_geral.setObjectName("widget_geral")
        self.widget_geral.setMinimumWidth(920)
        self.widget_geral.setMinimumHeight(550)
        self.layout_widget_geral = QtWidgets.QGridLayout(self.widget_geral)
        self.layout_widget_geral.setContentsMargins(0, 0, 0, 0)
        self.layout_widget_geral.setSpacing(0)
        self.stack.addWidget(self.widget_geral)
        
        # -------- Widget Busca --------
        
        self.widget_buscar = QtWidgets.QWidget()
        self.widget_buscar.setObjectName("widget_buscar")
        self.widget_buscar.setMinimumWidth(850)
        self.widget_buscar.setMinimumHeight(550)
        self.layout_widget_buscar = QtWidgets.QGridLayout(self.widget_buscar)
        self.layout_widget_buscar.setContentsMargins(0,0,0,0)
        self.layout_widget_buscar.setSpacing(20)
        self.stack.addWidget(self.widget_buscar)
        
        # -------- Widget Resultado --------
        
        self.widget_resultado = QtWidgets.QWidget()
        self.widget_resultado.setObjectName("widget_resultado")
        self.widget_resultado.setMinimumWidth(850)
        self.widget_resultado.setMinimumHeight(550)
        self.layout_widget_resultado = QtWidgets.QVBoxLayout(self.widget_resultado)
        self.layout_widget_resultado.setContentsMargins(0,0,0,0)
        self.layout_widget_resultado.setSpacing(0)
        self.stack.addWidget(self.widget_resultado)
        
        # -------- Widget Criação --------
        
        self.widget_criacao = QtWidgets.QWidget()
        self.widget_criacao.setObjectName("widget_criacao")
        self.widget_criacao.setMinimumWidth(850)
        self.widget_criacao.setMinimumHeight(550)
        self.layout_widget_criacao = QtWidgets.QVBoxLayout(self.widget_criacao)
        self.layout_widget_criacao.setContentsMargins(0,0,0,0)
        self.layout_widget_criacao.setSpacing(0)
        self.stack.addWidget(self.widget_criacao)
                
        self.stack.setCurrentIndex(0)
        
    # -------- Funções --------
    
    # --------- Apagar layout --------
            
    def limpar_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            elif item.layout() is not None:
                self.limpar_layout(item.layout())
    
    # ------- Ir para a página geral ---------
    
    def ir_mostrar_geral(self):
        self.stack.setCurrentIndex(1)
        self.mostrar_pagina_geral()
    
    # -------- Ir para a página de busca --------
    
    def ir_mostrar_procurar(self):
        self.stack.setCurrentIndex(2)
        self.mostrar_pagina_buscar()
        
    # -------- Ir para a página de criação --------
    
    def ir_mostrar_criar(self):
        self.stack.setCurrentIndex(4)
        self.mostrar_pagina_criacao()
        
    # -------- Ir para recarregar --------
    
    def ir_mostrar_recarregar(self):
        self.stack.setCurrentIndex(0)
        self.df = None
        self.frame_menu.deleteLater()
        self.menu_aberto = False
        
    # -------- Fazer menu --------
    
    def fazer_menu(self):
        
        self.menu_aberto = True
          
        # -------- Frame menu --------
                            
        self.frame_menu = QtWidgets.QFrame()
        self.frame_menu.setObjectName("frame_menu")
        self.frame_menu.setMinimumWidth(200)
        self.frame_menu.setMinimumHeight(550)
        self.layout_pagina_inicial.insertWidget(0, self.frame_menu)

        self.layout_menu = QtWidgets.QVBoxLayout(self.frame_menu)
        self.layout_menu.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)
        self.layout_menu.setContentsMargins(0, 0, 0, 0)
        self.layout_menu.setSpacing(20)
        
        # -------- Botão Procurar --------

        self.btn_procurar = QtWidgets.QPushButton("Procurar")
        self.btn_procurar.setObjectName("btn_procurar")
        self.btn_procurar.setMinimumWidth(100)
        self.btn_procurar.setMinimumHeight(50)
        self.btn_procurar.clicked.connect(self.ir_mostrar_procurar)
        self.layout_menu.addWidget(self.btn_procurar)        
            
        # -------- Botão Criar CSV --------
        
        self.btn_criar_csv = QtWidgets.QPushButton("Criar CSV")
        self.btn_criar_csv.setObjectName("btn_criar_csv")
        self.btn_criar_csv.setMinimumWidth(100)
        self.btn_criar_csv.setMinimumHeight(50)
        self.btn_criar_csv.clicked.connect(self.ir_mostrar_criar)
        self.layout_menu.addWidget(self.btn_criar_csv)
        
        # -------- Botão Visão Geral --------
        
        self.btn_geral = QtWidgets.QPushButton("Visualizar")
        self.btn_geral.setObjectName("btn_geral")
        self.btn_geral.setMinimumWidth(100)
        self.btn_geral.setMinimumHeight(50)
        self.btn_geral.clicked.connect(self.ir_mostrar_geral)
        self.layout_menu.addWidget(self.btn_geral)
        
        # --------- Botão Recarregar arquivo --------
        
        self.btn_recarregar = QtWidgets.QPushButton("Recarregar")
        self.btn_recarregar.setObjectName("btn_recarregar")
        self.btn_recarregar.setMinimumWidth(100)
        self.btn_recarregar.setMinimumHeight(50)
        self.btn_recarregar.clicked.connect(self.ir_mostrar_recarregar)
        self.layout_menu.addWidget(self.btn_recarregar)
                    
    # -------- Pegar caminho do csv --------
    
    def pegar_caminho_csv(self):
        caminho_arquivo, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "Abrir arquivo CSV",
            "",
            "Arquivos CSV (*.CSV *.csv *.EMPRECSV *.emprecsv);;Todos os arquivos (*)"
        )
        
        if not caminho_arquivo:
            return
                     
        
        if not self.carregar_dados(caminho_arquivo):
            return
        
        self.ir_mostrar_geral()
        
        if not self.menu_aberto:
            self.fazer_menu()

        return
    
    # -------- Validar CSV --------
    
    def validar_csv(self, caminho):
        
        with open(caminho, "rb") as f:
            primeira = f.readline()
            
        if not primeira.strip():
            raise ValueError("O arquivo está vazio")

        linha = primeira.lstrip(b"\xef\xbb\xbf").decode("latin1").strip()
        campos = next(csv.reader([linha], delimiter=";"))

        tem_cabecalho = campos[0].strip().lower() == "cnpj"
        
        if tem_cabecalho:
            faltando = [c for c in colunas if c not in campos]
            if faltando:
                raise ValueError("Faltam colunas: " + ", ".join(faltando))
        elif len(campos) != len(colunas):
            raise ValueError(f"O arquivo tem {len(campos)} colunas, mas o esperado são {len(colunas)}.")
        
        encoding = "utf-8-sig" if primeira.startswith(b"\xef\xbb\xbf") else "latin1"

        df = pd.read_csv(
            caminho,
            sep=";",
            dtype=str,
            encoding=encoding,
            keep_default_na=False,
            header=0 if tem_cabecalho else None,
            names=None if tem_cabecalho else colunas,)
        
        df = df[colunas]

        if df.empty:
            raise ValueError("O arquivo não tem nenhuma linha de dados.")
        
        return df
        
    # -------- Carregar Dados --------
    
    def carregar_dados(self, caminho):
        
        try:
            df = self.validar_csv(caminho)
        
        except (ValueError, OSError) as e :
            QtWidgets.QMessageBox.warning(self, "Erro", f"Erro: \n\n{e}")
            return False
        
        self.df = df.set_index("cnpj").sort_index()     
        return True
        
    # -------- Caminho recursivo da pasta de estilo --------
    
    def caminho_recurso_style(self, relativo):
            
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base, relativo)
    
    # -------- Carregar estilo --------
    
    def carregar_estilo(self):
        
        caminho_qss = os.path.join(self.caminho_recurso_style("style"), "style.qss")
        
        if not os.path.exists(caminho_qss):
            print(f"Arquivo de estilo não encontrado: {caminho_qss}")
            return
    
        with open(caminho_qss, "r", encoding="utf-8") as arquivo:
            self.setStyleSheet(arquivo.read())
    
    # -------- Mostrar pagina geral --------
    
    def mostrar_pagina_geral(self):
        
        if self.df is None:
            return
        
        self.limpar_layout(self.layout_widget_geral)
                
        
        count_cnpj = len(self.df)
        
        # Sociedade Empresária Limitada
        count_natureza_juridica_2062 = len(self.df[self.df["natureza_juridica"] == "2062"])
        
        # Empresário Individual
        count_natureza_juridica_2135 = len(self.df[self.df["natureza_juridica"] == "2135"])
        
        # Associação Privada
        count_natureza_juridica_3999 = len(self.df[self.df["natureza_juridica"] == "3999"])
        
        # Sociedade Simples Limitada
        count_natureza_juridica_2240 = len(self.df[self.df["natureza_juridica"] == "2240"])
        
        # Sociedade de Ecomomia Mista
        count_natureza_juridica_2038 = len(self.df[self.df["natureza_juridica"] == "2038"])
        
        texto_capital_social = self.df["capital_social"].str.replace(",",".").astype(float)
        
        total_capital_social = texto_capital_social.sum()
        
        # Não informado
        count_port_00 = len(self.df[self.df["porte"] == "00"])
        
        # Microempresa
        count_port_01 = len(self.df[self.df["porte"] == "01"])
        
        # Empresa de Pequeno Porte
        count_port_03 = len(self.df[self.df["porte"] == "03"])
        
        # Demais
        count_port_05 = len(self.df[self.df["porte"] == "05"])

        # -------- Label titulo geral --------
        
        self.label_titulo_geral = QtWidgets.QLabel("Visão dos dados do arquivo")
        self.label_titulo_geral.setObjectName("label_titulo_geral")
        self.label_titulo_geral.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout_widget_geral.addWidget(self.label_titulo_geral, 0, 0 ,1 , 2)
                
        # -------- Label quantos cnpjs --------
        
        self.label_quantos_cnpjs = QtWidgets.QLabel(f"No arquivo contem : {count_cnpj} cnpjs.")
        self.label_quantos_cnpjs.setObjectName("label_quantos_cnpjs")
        self.layout_widget_geral.addWidget(self.label_quantos_cnpjs, 1,0)
        
        # -------- Label Natureza Sociedade Empresariais Limitadas --------
                
        self.label_natureza_sociedade_empresarial_limitada = QtWidgets.QLabel(f"No arquivo contem : {count_natureza_juridica_2062} Sociedades Empresáriais \nLimitadas")
        self.label_natureza_sociedade_empresarial_limitada.setObjectName("label_natureza_sociedade_empresarial_limitada")
        self.layout_widget_geral.addWidget(self.label_natureza_sociedade_empresarial_limitada, 2,0)
        
        # -------- Label Natureza Sociedade Empresário individual --------
                        
        self.label_natureza_sociedade_empresario_individual = QtWidgets.QLabel(f"No arquivo contem : {count_natureza_juridica_2135} Empresário individual")
        self.label_natureza_sociedade_empresario_individual.setObjectName("label_natureza_sociedade_empresario_individual")
        self.layout_widget_geral.addWidget(self.label_natureza_sociedade_empresario_individual, 3,0)
        
        # -------- Label Natureza Associação Privada --------
                
        self.label_natureza_sociedade_associacao_privada = QtWidgets.QLabel(f"No arquivo contem : {count_natureza_juridica_3999} Associação Privada")
        self.label_natureza_sociedade_associacao_privada.setObjectName("label_natureza_sociedade_associacao_privada")
        self.layout_widget_geral.addWidget(self.label_natureza_sociedade_associacao_privada, 4,0)
        
        # -------- Label Natureza Sociedade Simples Limitada --------
                
        self.label_natureza_sociedade_simples_limitada = QtWidgets.QLabel(f"No arquivo contem : {count_natureza_juridica_2240} Sociedades Simples Limitada")
        self.label_natureza_sociedade_simples_limitada.setObjectName("label_natureza_sociedade_simples_limitada")
        self.layout_widget_geral.addWidget(self.label_natureza_sociedade_simples_limitada, 5,0)
        
        # -------- Label Natureza Sociedade Economia Mista --------
                
        self.label_natureza_sociedade_economia_mista = QtWidgets.QLabel(f"No arquivo contem : {count_natureza_juridica_2038} Sociedades Economica Mista")
        self.label_natureza_sociedade_economia_mista.setObjectName("label_natureza_sociedade_economia_mista")
        self.layout_widget_geral.addWidget(self.label_natureza_sociedade_economia_mista, 6,0)
        
        # -------- Label Capital social --------
                        
        self.label_total_capital_social = QtWidgets.QLabel(f"No arquivo contem : {total_capital_social} de Total do Capital \nSocial")
        self.label_total_capital_social.setObjectName("label_total_capital_social")
        self.layout_widget_geral.addWidget(self.label_total_capital_social, 5,1)
        
        # -------- Label Porte Não Definido --------
        
        self.label_porte_nao_definido = QtWidgets.QLabel(f"No arquivo contem : {count_port_00} de empresas não definidas")
        self.label_porte_nao_definido.setObjectName("label_porte_nao_definido")
        self.layout_widget_geral.addWidget(self.label_porte_nao_definido, 1 , 1)
        
        # -------- Label Porte Microempresa --------
        
        self.label_porte_microempresa = QtWidgets.QLabel(f"No arquivo contem : {count_port_01} de microempresas")
        self.label_porte_microempresa.setObjectName("label_porte_microempresa")
        self.layout_widget_geral.addWidget(self.label_porte_microempresa, 2, 1)
        
        # -------- Label Porte Empresa de pequeno Porte --------
        
        self.label_porte_pequeno_porte = QtWidgets.QLabel(f"No arquivo contem : {count_port_03} de Empresas de pequeno porte")
        self.label_porte_pequeno_porte.setObjectName("label_porte_pequeno_porte")
        self.layout_widget_geral.addWidget(self.label_porte_pequeno_porte, 3 , 1)
        
        # -------- Label Porte Demais --------
        
        self.label_porte_demais = QtWidgets.QLabel(f"No arquivo contem : {count_port_05} de demais empresas")
        self.label_porte_demais.setObjectName("label_porte_demais")
        self.layout_widget_geral.addWidget(self.label_porte_demais, 4, 1)
        
        # ------- Frame invisivel --------
        
        self.frame_invisivel = QtWidgets.QFrame()
        self.frame_invisivel.setFixedHeight(150)
        self.frame_invisivel.setMinimumWidth(50)
        self.layout_widget_geral.addWidget(self.frame_invisivel, 7, 0)
                
    # -------- Mostrar pagina buscar --------
    
    def mostrar_pagina_buscar(self):
        
        if self.buscar_aberto is True:
            return
        
        self.buscar_aberto = True
        
    # -------- Label titulo --------
    
        self.label_titulo_buscar = QtWidgets.QLabel("Busque por informações especificas")
        self.label_titulo_buscar.setObjectName("label_buscar")
        self.layout_widget_buscar.addWidget(self.label_titulo_buscar, 0, 1)
        
    # -------- Label buscar por cnpj --------
    
        self.label_buscar_cnpj = QtWidgets.QLabel("Busque por CNPJ: ")
        self.label_buscar_cnpj.setObjectName("label_buscar_cnpj")
        self.layout_widget_buscar.addWidget(self.label_buscar_cnpj, 1, 0)
        
    # -------- Input buscar por cnpj --------
    
        self.input_buscar_cnpj = QtWidgets.QLineEdit()
        self.input_buscar_cnpj.setObjectName("input_buscar_cnpj")
        self.input_buscar_cnpj.setPlaceholderText("Coloque o cnpj")
        self.input_buscar_cnpj.setMinimumWidth(150)
        self.input_buscar_cnpj.setMinimumHeight(40)
        self.layout_widget_buscar.addWidget(self.input_buscar_cnpj, 2, 0)
    
    # -------- Botão buscar por cnpj --------
    
        self.btn_buscar_cnpj = QtWidgets.QPushButton("Enviar")
        self.btn_buscar_cnpj.setObjectName("btn_buscar_cnpj")
        self.btn_buscar_cnpj.setFixedHeight(40)
        self.btn_buscar_cnpj.setMinimumWidth(80)
        self.btn_buscar_cnpj.clicked.connect(self.pegar_processar_input_cnpj)
        self.layout_widget_buscar.addWidget(self.btn_buscar_cnpj, 3, 0)
    
        
    # -------- Label buscar por Razão Social --------
    
        self.label_buscar_razao = QtWidgets.QLabel("Busque por Razão Social: ")
        self.label_buscar_razao.setObjectName("label_buscar_razao")
        self.layout_widget_buscar.addWidget(self.label_buscar_razao, 1, 2)
        
    # -------- Input buscar por Razão Social --------
    
        self.input_buscar_razao = QtWidgets.QLineEdit()
        self.input_buscar_razao.setObjectName("input_buscar_razao")
        self.input_buscar_razao.setPlaceholderText("Coloque a Razão Social")
        self.input_buscar_razao.setMinimumWidth(150)
        self.input_buscar_razao.setMinimumHeight(40)
        self.layout_widget_buscar.addWidget(self.input_buscar_razao, 2, 2)
    
    # -------- Botão buscar por Razão Social --------
    
        self.btn_buscar_razao = QtWidgets.QPushButton("Enviar")
        self.btn_buscar_razao.setObjectName("btn_buscar_razao")
        self.btn_buscar_razao.setFixedHeight(40)
        self.btn_buscar_razao.setMinimumWidth(80)
        self.btn_buscar_razao.clicked.connect(self.pegar_processar_input_razao)
        self.layout_widget_buscar.addWidget(self.btn_buscar_razao, 3, 2)
    
    # -------- Frame invisivel --------
    
        self.frame_invisivel = QtWidgets.QFrame()
        self.frame_invisivel.setMinimumHeight(150)
        self.frame_invisivel.setMaximumWidth(50)
        self.layout_widget_buscar.addWidget(self.frame_invisivel, 4, 0)
    
    # -------- Pegar e processar o input cnpj --------
    
    def pegar_processar_input_cnpj(self):
        
        texto = self.input_buscar_cnpj.text().strip()
        
        if not texto:
            QtWidgets.QMessageBox(self, "Error", "O campo não pode está vazio !!")
            self.input_buscar_cnpj.setFocus()
            return
        
        if not texto.isdigit():
            QtWidgets.QMessageBox.warning(self, "Erro", "Digite apenas números!")
            self.input_buscar_cnpj.setFocus()
            return

        if len(texto) > 8:
            QtWidgets.QMessageBox(self, "Error", "O campo não pode ter mais de 8 digitos !!")
            self.input_buscar_cnpj.setFocus()
            return
            
        cnpj = texto.zfill(8)
        
        if cnpj not in self.df.index:
            self.dados_cnpj = None
        else:
            self.dados_cnpj = self.df.loc[cnpj]

        self.mostrar_pagina_resultado_cnpj()
        self.stack.setCurrentWidget(self.widget_resultado)
    
    # -------- Pegar e processar o input razao --------
    
    def pegar_processar_input_razao(self):
        
        texto = self.input_buscar_razao.text().strip()
        
        if  len(texto) < 3:
            QtWidgets.QMessageBox(self, "Error", "O campo precisa de pelo menos 3 caracteres !!")
            self.input_buscar_razao.setFocus()
            return

        termo = self.tira_acento(texto).upper()
        mascara = self.df["razao_social"].str.contains(termo, regex=False, na=False)
        resultado = self.df[mascara]
        
        if resultado.empty:
            QtWidgets.QMessageBox.information(self, "Busca", "Nenhuma empresa encontrada")
            return
    
        self.mostrar_pagina_resultado_razao(resultado.head(500))
        self.stack.setCurrentWidget(self.widget_resultado)
          
    # -------- Tirar acentos --------
    
    def tira_acento(self, texto):
        return "".join(
            c for c in unicodedata.normalize("NFD", texto)
            if unicodedata.category(c) != "Mn"
        )
     
    # -------- Mostrar pagina de resultado do cnpj --------    
    
    def mostrar_pagina_resultado_cnpj(self):
        
        self.limpar_layout(self.layout_widget_resultado)
        
    # -------- Label Titulo --------
    
        self.label_titulo_resultado = QtWidgets.QLabel("Aqui está seu resultado: ")
        self.label_titulo_resultado.setObjectName("label_titulo_resultado")
        self.layout_widget_resultado.addWidget(self.label_titulo_resultado, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignTop)
        
    # -------- Label Resultado --------
    
        
        if self.dados_cnpj is None:
            texto = "CNPJ não encontrado neste arquivo"
        else:
            d = self.dados_cnpj
            
            if d["natureza_juridica"] == "2062":
                d["natureza_juridica"] = "Sociedade Empresária Limitada"
            elif d["natureza_juridica"] == "2135":
                d["natureza_juridica"] = "Empresário Individual"
            elif d["natureza_juridica"] == "3999":
                d["natureza_juridica"] = "Associação Privada"
            elif d["natureza_juridica"] == "2240":
                d["natureza_juridica"] = "Sociedade Simples Limitada"
            elif d["natureza_juridica"] == "2135":
                d["natureza_juridica"] = "Sociedade de Ecomomia Mista"
                
            if d["qualificacao_responsavel"] == "16":
                d["qualificacao_responsavel"] = "Presidente"
            elif d["qualificacao_responsavel"] == "49":
                d["qualificacao_responsavel"] = "Sócio-Administrativo"
            elif d["qualificacao_responsavel"] == "50":
                d["qualificacao_responsavel"] = "Empresário"    
            elif d["qualificacao_responsavel"] == "05":
                d["qualificacao_responsavel"] = "Administrador"
            elif d["qualificacao_responsavel"] == "10":
                d["qualificacao_responsavel"] = "Diretor"
            
            if d["porte"] == "00":
                d["porte"] = "Não informado"
            elif d["porte"] == "01":
                d["porte"] = "Microempresa"
            elif d["porte"] == "03":
                d["porte"] = "Empresa"
            elif d["porte"] == "05":
                d["porte"] = "Demais"

                          
            texto = (
                f"CNPJ básico: {d.name}\n"
                "\n"
                f"Razão social: {d['razao_social']}\n"
                "\n"
                f"Natureza jurídica: {d['natureza_juridica']}\n"
                "\n"
                f"Qualificação do responsável: {d['qualificacao_responsavel']}\n"
                "\n"
                f"Capital social: R$ {d['capital_social']}\n"
                "\n"
                f"Porte: {d['porte']}"
            )
        
               
        self.label_resultado = QtWidgets.QLabel(texto)
        self.label_resultado.setObjectName("label_resultado")
        self.layout_widget_resultado.addWidget(self.label_resultado, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignTop)
        
    # -------- Botão voltar --------
    
        self.btn_voltar = QtWidgets.QPushButton("Voltar")
        self.btn_voltar.setObjectName("btn_voltar")
        self.btn_voltar.setMinimumHeight(40)
        self.btn_voltar.setMinimumWidth(150)
        self.btn_voltar.clicked.connect(self.ir_mostrar_procurar)
        self.layout_widget_resultado.addWidget(self.btn_voltar, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignBottom)
    
    # -------- Frame invisivel --------
         
        self.frame_invisivel = QtWidgets.QFrame()
        self.frame_invisivel.setMinimumHeight(100)
        self.frame_invisivel.setMaximumWidth(50)
        self.layout_widget_resultado.addWidget(self.frame_invisivel)    
        
    # -------- Mostrar pagina de resultado da razao --------    
    
    def mostrar_pagina_resultado_razao(self, resultado):
        
        self.limpar_layout(self.layout_widget_resultado)
        
        porte_convertido = {
            "00": "Não informado",
            "01": "Microempresa",
            "03": "Empresa de Pequeno Porte",
            "05": "Demais",
        }           

        natureza_convertida = {
            # 1. Administração Pública
            "1015": "Órgão Público do Poder Executivo Federal",
            "1023": "Órgão Público do Poder Executivo Estadual ou do Distrito Federal",
            "1031": "Órgão Público do Poder Executivo Municipal",
            "1040": "Órgão Público do Poder Legislativo Federal",
            "1058": "Órgão Público do Poder Legislativo Estadual ou do Distrito Federal",
            "1066": "Órgão Público do Poder Legislativo Municipal",
            "1074": "Órgão Público do Poder Judiciário Federal",
            "1082": "Órgão Público do Poder Judiciário Estadual",
            "1104": "Autarquia Federal",
            "1112": "Autarquia Estadual ou do Distrito Federal",
            "1120": "Autarquia Municipal",
            "1139": "Fundação Pública de Direito Público Federal",
            "1147": "Fundação Pública de Direito Público Estadual ou do Distrito Federal",
            "1155": "Fundação Pública de Direito Público Municipal",
            "1163": "Órgão Público Autônomo Federal",
            "1171": "Órgão Público Autônomo Estadual ou do Distrito Federal",
            "1180": "Órgão Público Autônomo Municipal",
            "1198": "Comissão Polinacional",
            "1210": "Consórcio Público de Direito Público (Associação Pública)",
            "1228": "Consórcio Público de Direito Privado",
            "1236": "Estado ou Distrito Federal",
            "1244": "Município",
            "1252": "Fundação Pública de Direito Privado Federal",
            "1260": "Fundação Pública de Direito Privado Estadual ou do Distrito Federal",
            "1279": "Fundação Pública de Direito Privado Municipal",
            "1287": "Fundo Público da Administração Indireta Federal",
            "1295": "Fundo Público da Administração Indireta Estadual ou do Distrito Federal",
            "1309": "Fundo Público da Administração Indireta Municipal",
            "1317": "Fundo Público da Administração Direta Federal",
            "1325": "Fundo Público da Administração Direta Estadual ou do Distrito Federal",
            "1333": "Fundo Público da Administração Direta Municipal",
            "1341": "União",

            # 2. Entidades Empresariais
            "2011": "Empresa Pública",
            "2038": "Sociedade de Economia Mista",
            "2046": "Sociedade Anônima Aberta",
            "2054": "Sociedade Anônima Fechada",
            "2062": "Sociedade Empresária Limitada",
            "2070": "Sociedade Empresária em Nome Coletivo",
            "2089": "Sociedade Empresária em Comandita Simples",
            "2097": "Sociedade Empresária em Comandita por Ações",
            "2127": "Sociedade em Conta de Participação",
            "2135": "Empresário Individual",
            "2143": "Cooperativa",
            "2151": "Consórcio de Sociedades",
            "2160": "Grupo de Sociedades",
            "2178": "Estabelecimento, no Brasil, de Sociedade Estrangeira",
            "2216": "Empresa Domiciliada no Exterior",
            "2224": "Fundo/Clube de Investimento",
            "2232": "Sociedade Simples Pura",
            "2240": "Sociedade Simples Limitada",
            "2259": "Sociedade Simples em Nome Coletivo",
            "2267": "Sociedade Simples em Comandita Simples",
            "2291": "Consórcio Simples",
            "2321": "Sociedade Unipessoal de Advogados",
            "2330": "Cooperativas de Consumo",
            "2348": "Empresa Simples de Inovação - Inova Simples",
            "2356": "Investidor Não Residente",

            # 3. Entidades sem Fins Lucrativos
            "3034": "Serviço Notarial e Registral (Cartório)",
            "3069": "Fundação Privada",
            "3077": "Serviço Social Autônomo",
            "3085": "Condomínio Edilício",
            "3107": "Comissão de Conciliação Prévia",
            "3115": "Entidade de Mediação e Arbitragem",
            "3131": "Entidade Sindical",
            "3204": "Estabelecimento, no Brasil, de Fundação ou Associação Estrangeiras",
            "3212": "Fundação ou Associação Domiciliada no Exterior",
            "3220": "Organização Religiosa",
            "3239": "Comunidade Indígena",
            "3247": "Fundo Privado",
            "3255": "Órgão de Direção Nacional de Partido Político",
            "3263": "Órgão de Direção Regional de Partido Político",
            "3271": "Órgão de Direção Local de Partido Político",
            "3280": "Comitê Financeiro de Partido Político",
            "3298": "Frente Plebiscitária ou Referendária",
            "3301": "Organização Social (OS)",
            "3999": "Associação Privada",

            # 4. Pessoas Físicas
            "4014": "Empresa Individual Imobiliária",
            "4090": "Candidato a Cargo Político Eletivo",
            "4120": "Produtor Rural (Pessoa Física)",

            # 5. Organizações Internacionais e Outras Instituições Extraterritoriais
            "5010": "Organização Internacional",
            "5029": "Representação Diplomática Estrangeira",
            "5037": "Outras Instituições Extraterritoriais",
}
        
    # -------- Label titulo resultado razao --------
    
        self.label_titulo_resultado_razao = QtWidgets.QLabel(f"{len(resultado)} resultados encontrados no arquivo (mostrando no máximo 500 resultados)")
        self.label_titulo_resultado_razao.setObjectName("label_titulo_resultado_razao")
        self.layout_widget_resultado.addWidget(self.label_titulo_resultado_razao, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        
    # -------- Tabela de resultados --------
    
        cabecalho = ["CNPJ", "Razão Social", "Natureza", "Porte"]

        self.tabela_resultado = QtWidgets.QTableWidget(len(resultado), len(cabecalho))
        self.tabela_resultado.setObjectName("tabela_resultado")
        self.tabela_resultado.setHorizontalHeaderLabels(cabecalho)
        self.tabela_resultado.setWordWrap(True)
        self.tabela_resultado.setTextElideMode(QtCore.Qt.TextElideMode.ElideNone)
        self.tabela_resultado.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabela_resultado.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.tabela_resultado.verticalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.tabela_resultado.verticalHeader().setMaximumSectionSize(100)
        
        self.header = self.tabela_resultado.horizontalHeader()
        self.header.setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        self.header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Stretch)
        
        
        for i,(cnpj, linha) in enumerate(resultado.iterrows()):
            
            valores = [cnpj, linha["razao_social"], natureza_convertida[linha["natureza_juridica"]], porte_convertido[linha["porte"]]]

            for j, valor in enumerate(valores):
                self.tabela_resultado.setItem(i, j, QtWidgets.QTableWidgetItem(str(valor)))
        
        self.tabela_resultado.horizontalHeader().setSectionResizeMode(
            1, QtWidgets.QHeaderView.ResizeMode.Stretch
        )
        
        self.layout_widget_resultado.addWidget(self.tabela_resultado)
        
    # -------- Botão voltar --------
            
        self.btn_voltar = QtWidgets.QPushButton("Voltar")
        self.btn_voltar.setObjectName("btn_voltar_razao")
        self.btn_voltar.setMinimumHeight(40)
        self.btn_voltar.setMinimumWidth(150)
        self.btn_voltar.clicked.connect(self.ir_mostrar_procurar)
        self.layout_widget_resultado.addWidget(self.btn_voltar, alignment=QtCore.Qt.AlignmentFlag.AlignCenter | QtCore.Qt.AlignmentFlag.AlignBottom)
            
    # -------- Mostrar pagina de criação --------
    
    def mostrar_pagina_criacao(self):
        
        if self.criar_aberto is True:
            return
        
        self.criar_aberto = True
        
    # -------- Label titulo criacao --------
    
        self.label_titulo_criacao = QtWidgets.QLabel("Crie um arquivo csv personalizado com base nos dados !")
        self.label_titulo_criacao.setObjectName("label_titulo_criacao")
        self.layout_widget_criacao.addWidget(self.label_titulo_criacao, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        
    # -------- Label tipos de colunas --------
    
        self.label_tipos_colunas = QtWidgets.QLabel("Selecione as colunas que vc quer : ")
        self.label_tipos_colunas.setObjectName("label_tipos_colunas")
        self.layout_widget_criacao.addWidget(self.label_tipos_colunas, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        
    # -------- grupo tipos de colunas --------
    
        self.grupo_tipos_colunas = QtWidgets.QGroupBox("Quais colunas no arquivo")
        self.grupo_tipos_colunas.setObjectName("grupo_tipos_colunas")
        self.layout_widget_criacao.addWidget(self.grupo_tipos_colunas, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        
        self.layout_grupo_tipos = QtWidgets.QVBoxLayout(self.grupo_tipos_colunas)
        self.layout_grupo_tipos.setContentsMargins(0,0,0,0)
        self.layout_grupo_tipos.setSpacing(0)
        
    # -------- checkboxs do grupo tipo colunas --------  
        
        for coluna in colunas_criacao:
            
            self.check_box_tipo_coluna = QtWidgets.QCheckBox(coluna)
            self.check_box_tipo_coluna.setObjectName("check_box_tipo_coluna")
            self.check_box_tipo_coluna.toggled.connect(self.limitar_selecao)
            self.layout_grupo_tipos.addWidget(self.check_box_tipo_coluna)
            self.checks_colunas[coluna] = self.check_box_tipo_coluna
            
    # -------- Botão enviar os checkbox --------
    
        self.btn_enviar_tipos = QtWidgets.QPushButton("Enviar")
        self.btn_enviar_tipos.setObjectName("btn_enviar_tipos")
        self.btn_enviar_tipos.setMinimumHeight(40)
        self.btn_enviar_tipos.setMinimumWidth(100)
        self.btn_enviar_tipos.clicked.connect(self.criar_csv)
        self.layout_widget_criacao.addWidget(self.btn_enviar_tipos,alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        
    # -------- Limitar seleção para 2 --------
    
    def limitar_selecao(self):
        marcados = sum(c.isChecked() for c in self.checks_colunas.values())
        limite_atingido = marcados >= max_coluna
        
        for check in self.checks_colunas.values():
            if not check.isChecked():
                check.setEnabled(not limite_atingido)
                    
    # -------- Criar CSV --------
    
    def criar_csv(self):
        
        if self.df is None:
            QtWidgets.QMessageBox.warning(self, "Erro", "abra um arquivo primeiro")
            return
        
        escolhidas = [
            nome_coluna
            for rotulo, nome_coluna in colunas_criacao.items()
            if self.checks_colunas[rotulo].isChecked()
        ]
        
        dict_de_valores = {}
        
        opcoes_codigo_natureza_juridica = {
            "Sociedade Empresária Limitada": "2062",
            "Empresário Individual": "2135",
            "Associação Privada": "3999",
            "Sociedade Simples Limitada": "2240",
            "Sociedade de Ecomomia Mista": "2038",
            "Associação Privada": "3999"
        }
        
        opcoes_codigo_qualificacao_responsavel = {
            "Presidente": "16",
            "Sócio-Administrativo": "49",
            "Empresário": "50",
            "Administrador": "05",
            "Diretor": "10"
        }
        
        opcoes_codigo_porte = {
            "Não informado": "00",
            "Microempresa": "01",
            "Empresa de Pequeno Porte": "03",
            "Demais": "05"
        }
        
        if not escolhidas:
            QtWidgets.QMessageBox.warning(self, "Erro", "Selecione pelo menos um tipo.")
            return

        if len(escolhidas) > max_coluna:
            QtWidgets.QMessageBox.warning(self, "Erro", f"Selecione no máximo {max_coluna} tipos.")
            return  
        
        for escolha in escolhidas:
            if escolha == "natureza_juridica":
                
                codigo , verificacao = QtWidgets.QInputDialog.getItem(self,
                "Natureza juridica",
                "Selecione:",
                list(opcoes_codigo_natureza_juridica.keys()),
                0,
                False
                )
                
                if not verificacao:
                    return
                
                codigo = opcoes_codigo_natureza_juridica[codigo]
                
                dict_de_valores["natureza_juridica"] = codigo
                
            if escolha == "qualificacao_responsavel":
                
                codigo , verificacao = QtWidgets.QInputDialog.getItem(self,
                "Qualificação do responsavel",
                "Selecione:",
                list(opcoes_codigo_qualificacao_responsavel.keys()),
                0,
                False
                )
                                
                if not verificacao:
                    return
                
                codigo = opcoes_codigo_qualificacao_responsavel[codigo]

                dict_de_valores["qualificacao_responsavel"] = codigo
                
            if escolha == "porte":
                
                codigo , verificacao = QtWidgets.QInputDialog.getItem(self,
                "Porte",
                "Selecione:",
                list(opcoes_codigo_porte.keys()),
                0,
                False
                )
                                
                if not verificacao:
                    return
                
                codigo = opcoes_codigo_porte[codigo]

                dict_de_valores["porte"] = codigo
                
        mascara = pd.Series(True, index=self.df.index)

        for coluna, codigo in dict_de_valores.items():
            mascara &= (self.df[coluna] == codigo)

        resultado = self.df[mascara]

        if resultado.empty:
            QtWidgets.QMessageBox.information(
                self, "Sem resultados", "Nenhuma empresa tem esses valores."
            )
            return        

                       
        caminho, _ = QtWidgets.QFileDialog.getSaveFileName(
        self, "Salvar CSV", "empresas_personalizado.csv", "Arquivos CSV (*.csv)"
        )
        
        if not caminho:
            return
        
        if not caminho.lower().endswith(".csv"):
            caminho += ".csv"

        QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.CursorShape.WaitCursor)
        try:
            resultado.reset_index()[colunas].to_csv(
                caminho,
                sep=";",
                header=False,
                index=False,
                encoding="latin1",
        )
        except OSError as erro:
            QtWidgets.QMessageBox.critical(self, "Erro ao salvar", str(erro))
            return
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()

        QtWidgets.QMessageBox.information(
        self, "Pronto", "Arquivo criado com sucesso"
        )   
     
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    tela = tela_inicial()
    tela.showMaximized()
    sys.exit(app.exec())
    
     
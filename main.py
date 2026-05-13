import sys
import os
import subprocess
import ctypes

from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QPushButton,
    QLabel,
    QVBoxLayout,
    QFileDialog,
    QMessageBox,
    QComboBox,
    QProgressBar
)

# ============================================================
# SOLUÇÃO DEFINITIVA PARA O ÍCONE DA BARRA DE TAREFAS
# ============================================================

# PASSO 1: Definir o AppUserModelID ANTES de qualquer coisa
# Este ID deve ser único para seu aplicativo
APP_ID = "CompressPDF.Brasil.App.v1.0"

try:
    # Define o ID do aplicativo para a barra de tarefas
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    print(f"AppUserModelID definido: {APP_ID}")  # Debug
except Exception as e:
    print(f"Erro ao definir AppUserModelID: {e}")

# PASSO 2: Função para encontrar recursos (importante para o PyInstaller)
def resource_path(relative_path):
    """Obtém o caminho correto do arquivo, mesmo dentro do .exe"""
    try:
        # Quando executando como .exe (PyInstaller)
        base_path = sys._MEIPASS
    except Exception:
        # Quando executando como script .py
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# PASSO 3: Criar a aplicação
app = QApplication(sys.argv)

# PASSO 4: Configurações adicionais da aplicação
app.setApplicationName("CompressPDF")
app.setApplicationDisplayName("CompressPDF")

# Define o Application ID novamente (redundante mas seguro)
try:
    app.setApplicationName(APP_ID)
except:
    pass

# Carrega o ícone para a aplicação (diferente do ícone da janela)
icone_app_path = resource_path("icone.ico")
if os.path.exists(icone_app_path):
    app_icon = QIcon(icone_app_path)
    app.setWindowIcon(app_icon)
    print(f"Icone da aplicação carregado de: {icone_app_path}")
else:
    print(f"ERRO: Ícone não encontrado em: {icone_app_path}")

class Janela(QWidget):

    def __init__(self):
        super().__init__()

        # Janela
        self.setWindowTitle("CompressPDF - Compressor de PDFs")
        
        # Carrega o ícone da janela (já está no app, mas reforça)
        icone_path = resource_path("icone.ico")
        if os.path.exists(icone_path):
            self.setWindowIcon(QIcon(icone_path))
            print(f"Icone da janela carregado de: {icone_path}")
        else:
            print(f"ERRO: Ícone da janela não encontrado")
        
        self.resize(650, 500)
        self.setAcceptDrops(True)

        # Layout
        layout = QVBoxLayout()

        # Título
        self.titulo = QLabel("CompressPDF")
        self.titulo.setAlignment(Qt.AlignCenter)
        self.titulo.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            margin-bottom: 20px;
        """)

        # Área drag and drop
        self.drop = QLabel("Arraste um ou vários PDFs aqui")
        self.drop.setAlignment(Qt.AlignCenter)
        self.drop.setStyleSheet("""
            border: 3px dashed #666;
            border-radius: 12px;
            padding: 70px;
            font-size: 18px;
            background-color: #2b2b2b;
        """)

        # Qualidade
        self.label_qualidade = QLabel("Escolha o nível de compressão:")
        self.qualidade = QComboBox()
        self.qualidade.addItem("Baixa Compressão - 150 DPI")
        self.qualidade.addItem("Compressão Normal - 100 DPI")
        self.qualidade.addItem("Compressão Extrema - 72 DPI")

        # Status e progresso
        self.status = QLabel("Nenhum PDF selecionado")
        self.status.setAlignment(Qt.AlignCenter)
        self.barra = QProgressBar()
        self.barra.setValue(0)

        # Botão
        self.botao = QPushButton("Selecionar PDFs")
        self.botao.clicked.connect(self.escolher_pdf)
        self.botao.setStyleSheet("""
            padding: 12px;
            font-size: 16px;
        """)

        # Layout
        layout.addWidget(self.titulo)
        layout.addWidget(self.drop)
        layout.addWidget(self.label_qualidade)
        layout.addWidget(self.qualidade)
        layout.addWidget(self.status)
        layout.addWidget(self.barra)
        layout.addWidget(self.botao)
        self.setLayout(layout)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        arquivos_pdf = []
        for url in urls:
            arquivo = url.toLocalFile()
            if arquivo.lower().endswith(".pdf"):
                arquivos_pdf.append(arquivo)

        if arquivos_pdf:
            if len(arquivos_pdf) == 1:
                self.comprimir_pdf(arquivos_pdf[0])
            else:
                self.comprimir_varios_pdfs(arquivos_pdf)

    def escolher_pdf(self):
        arquivos, _ = QFileDialog.getOpenFileNames(
            self, "Selecionar PDFs", "", "Arquivos PDF (*.pdf)"
        )
        if arquivos:
            if len(arquivos) == 1:
                self.comprimir_pdf(arquivos[0])
            else:
                self.comprimir_varios_pdfs(arquivos)

    def comprimir_pdf(self, arquivo):
        self.status.setText("Comprimindo PDF...")
        self.barra.setValue(10)
        QApplication.processEvents()

        nome_base = os.path.splitext(os.path.basename(arquivo))[0]
        saida, _ = QFileDialog.getSaveFileName(
            self,
            "Salvar PDF Comprimido",
            f"{nome_base}_comprimido.pdf",
            "Arquivos PDF (*.pdf)"
        )

        if not saida:
            self.status.setText("Operação cancelada")
            self.barra.setValue(0)
            return

        self.executar_compressao(arquivo, saida)

        tamanho_original = os.path.getsize(arquivo) / (1024 * 1024)
        tamanho_comprimido = os.path.getsize(saida) / (1024 * 1024)
        reducao = ((tamanho_original - tamanho_comprimido) / tamanho_original) * 100

        self.barra.setValue(100)
        self.status.setText(
            f"PDF comprimido com sucesso!\n\n"
            f"Original: {tamanho_original:.2f} MB\n"
            f"Comprimido: {tamanho_comprimido:.2f} MB\n"
            f"Redução: {reducao:.1f}%"
        )
        QMessageBox.information(self, "Sucesso", f"PDF salvo em:\n{saida}")

    def comprimir_varios_pdfs(self, arquivos):
        total = len(arquivos)
        for indice, arquivo in enumerate(arquivos):
            progresso = int(((indice + 1) / total) * 100)
            self.barra.setValue(progresso)
            self.status.setText(f"Comprimindo:\n{os.path.basename(arquivo)}")
            QApplication.processEvents()

            nome_base = os.path.splitext(arquivo)[0]
            saida = nome_base + "_comprimido.pdf"
            self.executar_compressao(arquivo, saida)

        self.status.setText(f"{total} PDFs comprimidos com sucesso!")
        QMessageBox.information(self, "Concluído", f"{total} PDFs comprimidos!")

    def executar_compressao(self, arquivo, saida):
        opcao = self.qualidade.currentText()
        
        if "Baixa" in opcao:
            resolucao = "150"
            jpeg = "80"
        elif "Normal" in opcao:
            resolucao = "100"
            jpeg = "60"
        else:
            resolucao = "72"
            jpeg = "40"

        # Detectar Ghostscript
        gs_executaveis = ["gswin64c", "gswin32c", "gs"]
        gs_cmd = None
        
        for gs in gs_executaveis:
            try:
                subprocess.run([gs, "--version"], capture_output=True, check=False)
                gs_cmd = gs
                break
            except FileNotFoundError:
                continue
        
        if gs_cmd is None:
            QMessageBox.critical(
                self,
                "Erro",
                "Ghostscript não encontrado. Instale o Ghostscript primeiro.\n\n"
                "Download: https://ghostscript.com/releases/gsdnld.html"
            )
            return

        comando = [
            gs_cmd,
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            "-dNOPAUSE",
            "-dQUIET",
            "-dBATCH",
            "-dDownsampleColorImages=true",
            f"-dColorImageResolution={resolucao}",
            "-dDownsampleGrayImages=true",
            f"-dGrayImageResolution={resolucao}",
            "-dDownsampleMonoImages=true",
            f"-dMonoImageResolution={resolucao}",
            "-dColorImageDownsampleType=/Bicubic",
            "-dGrayImageDownsampleType=/Bicubic",
            f"-dJPEGQ={jpeg}",
            f"-sOutputFile={saida}",
            arquivo
        ]

        try:
            subprocess.run(comando, check=True, capture_output=True)
        except Exception as erro:
            QMessageBox.critical(self, "Erro", str(erro))
            self.status.setText("Erro ao comprimir PDF")
            self.barra.setValue(0)


# Criar e mostrar janela
janela = Janela()

# Aplicar tema escuro
janela.setStyleSheet("""
    QWidget {
        background-color: #1e1e1e;
        color: white;
        font-size: 14px;
    }
    QPushButton {
        background-color: #3a7afe;
        border: none;
        border-radius: 8px;
        color: white;
    }
    QPushButton:hover {
        background-color: #5b92ff;
    }
    QComboBox {
        padding: 8px;
        border-radius: 5px;
        background-color: #2b2b2b;
        color: white;
    }
    QProgressBar {
        border: 1px solid #444;
        border-radius: 5px;
        text-align: center;
        height: 20px;
    }
    QProgressBar::chunk {
        background-color: #3a7afe;
        border-radius: 5px;
    }
""")

janela.show()
sys.exit(app.exec())
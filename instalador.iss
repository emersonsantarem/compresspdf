; Script do Instalador CompressPDF
; Versão corrigida

#define MyAppName "CompressPDF"
#define MyAppVersion "1.0"
#define MyAppPublisher "Seu Nome"
#define MyAppURL "https://seusite.com"
#define MyAppExeName "CompressPDF.exe"

[Setup]
; Identificador único do aplicativo
AppId={{8A5F9E2C-4B3D-4F1E-9A7B-2C8D5E1F4A3B}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}

; Diretórios de instalação
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes

; Configurações do instalador
OutputDir=installer
OutputBaseFilename=CompressPDF_Setup_v{#MyAppVersion}
SetupIconFile=icone.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

; Idiomas
ShowLanguageDialog=yes

[Files]
; CORREÇÃO AQUI: Use ponto-e-vírgula no início e a sintaxe correta
Source: "dist\CompressPDF.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "icone.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Criar ícone na &Área de Trabalho"; GroupDescription: "Ícones adicionais:"; Flags: unchecked

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Executar {#MyAppName} agora"; Flags: postinstall nowait skipifsilent

[Messages]
BeveledLabel={#MyAppName}
WelcomeLabel2=Este assistente irá instalar [name] no seu computador.%n%nRecomenda-se fechar todas as outras aplicações antes de continuar.
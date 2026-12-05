# APP CNPJs

Aplicativo feito para ler os .csv dos CNPJs disponiveis no site da receita federal [Site](https://arquivos.receitafederal.gov.br/index.php/s/YggdBLfdninEJX9), com a finalidade de exibir as informações do arquivo e facilitar a visualização e manipulação dos dados.

## Observação

Como o aplicativo analisa os dados do arquivo, no inicio ele pode demorar um tempo para carregar arquivos grandes como os .EMPRECSV do site da receita federal.

## Como Rodar

Primeiro baixe o arquivo .zip e extraia

Segundo com Python 3.10+:** baixe o código e execute `baixar.bat` (Windows)
ou `./baixar.sh` (Linux), no linux execute como um programa e de as permissões com `sudo chmod 777 baixar.sh`.

se usa distribuições com base debian use esse comando para baixar o venv do Python : 

sudo apt update && sudo apt install python3-venv

Terceiro execute o APPCNPJ

## Recursos

    - Visualizar algumas estatisticas do arquivo
    - Buscar por CNPJ ou Pela razão Social(Nome da Empresa)
    - Criar .csv com um nivel de personalização
    
## Dowload

Baixe a versão mais recente na página de [Release](https://github.com/fe1901/App-CNPJ/releases/tag/realese)

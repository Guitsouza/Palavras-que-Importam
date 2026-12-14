# Palavras que Importam

Os códigos deste projeto foram testados em ambiente Linux. Abaixo estão as instruções para instalar as dependências, configurar as máquinas e executar os algoritmos utilizando MPI.

## Requisitos

- Linux (Ubuntu ou distribuição baseada em Debian)
- Python 3
- OpenMPI
- SSH
- Compilador C (para executar os códigos em C)

## Instalação

Primeiro, atualize os pacotes do sistema:

```
sudo apt update
```

Instale o servidor SSH:

```
sudo apt install openssh-server
```

Instale o OpenMPI e suas dependências:

```
sudo apt install openmpi-bin libopenmpi-dev
```

Para executar os códigos em Python, instale o mpi4py:

```
sudo apt install python3-mpi4py
```

Caso necessário, também é possível utilizar:

```
sudo apt install python-mpi4py
```

Para compilar os códigos em C, instale o compilador:

```
sudo apt install build-essential
```

## Configuração do SSH

Habilite e inicie o serviço SSH:

```
sudo systemctl enable --now ssh
```

Verifique se o serviço está funcionando:

```
sudo systemctl status ssh
```

## Configuração das máquinas

Para executar os algoritmos em mais de uma máquina, é necessário definir uma máquina mestre e as máquinas trabalhadoras.

Na máquina mestre, crie um arquivo chamado `hosts.txt`:

```
nano hosts.txt
```

Adicione os endereços IP das máquinas que participarão da execução:

```
ip-da-maquina-mestre slots=2
ip-da-maquina-trabalhadora slots=2
```

**Exemplo:**

```
192.168.0.100 slots=2
192.168.0.101 slots=2
```

Nesse exemplo, cada máquina disponibiliza dois processos, totalizando quatro processos MPI.

## Configuração da conexão entre máquinas

Na máquina mestre, gere uma chave SSH:

```
ssh-keygen -t ed25519
```

Copie a chave pública para a máquina trabalhadora:

```
ssh-copy-id nome-usuario@ip-da-maquina-trabalhadora
```

Teste a conexão:

```
ssh nome-usuario@ip-da-maquina-trabalhadora hostname
```

Se o comando retornar o nome da máquina, a conexão SSH está funcionando.

## Execução dos algoritmos

Com as dependências instaladas e as máquinas configuradas, os algoritmos podem ser executados utilizando o `mpirun`.

### Python

Para executar um código Python:

```
mpirun --hostfile hosts.txt -n 4 python codigo.py
```

Ou:

```
mpirun --hostfile hosts.txt -n 4 python3 codigo.py
```

### C

Primeiro, compile o código utilizando o compilador MPI:

```
mpicc codigo.c -o executavel
```

Depois, execute:

```
mpirun --hostfile hosts.txt -n 4 ./executavel
```

## Execução distribuída

Para executar os algoritmos em diferentes máquinas, é necessário garantir que:

- Todas as máquinas tenham o OpenMPI instalado.
- As dependências necessárias estejam instaladas em cada máquina.
- A conexão SSH entre a máquina mestre e as trabalhadoras esteja configurada.
- O arquivo `hosts.txt` contenha os endereços IP corretos.
- Os arquivos necessários para a execução estejam disponíveis nos nós participantes.

O parâmetro `-n` define a quantidade total de processos MPI, enquanto `--hostfile` indica o arquivo que contém as máquinas disponíveis para execução.

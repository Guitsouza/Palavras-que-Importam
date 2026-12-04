# Palavras-que-Importam

Os codigos foram testados em linux, segue abaixo um tutorial passo a passo para rodar os algoritmos:

requisitos: python

sudo apt update

sudo apt install openssh-server

sudo apt install python-mpi4py openmpi-bin libopenmpi-dev
ou    
sudo apt install python3-mpi4py openmpi-bin libopenmpi-dev

sudo apt install libopenmpi-dev openmpi-bin


## rotina de execução
  sudo systemctl enable --now ssh
  
  sudo systemctl status ssh


  ### para python
  mpirun --hostfile hosts.txt -n 4 python codigo.py
  ou
  mpirun --hostfile hosts.txt -n 4 python3 codigo.py

  ### para C
  mpirun --hostfile hosts.txt -n 4 ./executavel
  
  
## conectando máquinas

  crie um arquivo hosts.txt na maquina mestre:
    ip-da-maquina-mestre slots=2
    ip-da-maquina-trabalhadora slots=2

  ssh-keygen -t ed25519
  
  ssh-copy-id nome-usuario@ip-da-maquina-trabalhadora
  
  ssh ome-usuario@ip-da-maquina-trabalhadora hostname

  ### para python
  mpirun --hostfile hosts.txt -n 4 python codigo.py
  ou
  mpirun --hostfile hosts.txt -n 4 python3 codigo.py

  ### para C
  mpirun
  mpirun --hostfile hosts.txt -n 4 ./executavel
  

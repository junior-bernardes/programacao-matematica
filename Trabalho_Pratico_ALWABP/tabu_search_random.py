'''
PROGRAMACAO MATEMATICA
LINEAR AND INTEGER PROGRAMMING

Trabalho Prático
2025/02

Júnior Assis Barreto Bernardes
'''

import os.path
from random import SystemRandom
import math
import time
import sys

# Verifica se um dado movimento/oeração encontra-se válido na respectiva lista tabu
def verifica_movimento_tabu(movimento, operador_vizinhanca, i):

    if (operador_vizinhanca == 'troca_tarefas'):
        if (movimento in lista_tabu_troca_tarefas):
            return i <= lista_tabu_troca_tarefas[movimento]
        else:
            movimento_equivalente = (movimento[1],movimento[0])
            if (movimento_equivalente in lista_tabu_troca_tarefas):
                return i <= lista_tabu_troca_tarefas[movimento_equivalente]
        return False
        
    elif (operador_vizinhanca == 'move_tarefa'):
        if (movimento in lista_tabu_move_tarefa):
            return i <= lista_tabu_move_tarefa[movimento]
        return False            
   
    elif (operador_vizinhanca == 'troca_trabalhadores'):
        if (movimento in lista_tabu_troca_trabalhadores):
            return i <= lista_tabu_troca_trabalhadores[movimento]
        else:
            movimento_equivalente = (movimento[1],movimento[0])
            if (movimento_equivalente in lista_tabu_troca_tarefas):
                return i <= lista_tabu_troca_tarefas[movimento_equivalente]
        return False
        
# Remove das listas tabu os movimentos/operações que já não estão mais válidos   
def limpa_listas_tabu(i):
           
    keys = list(lista_tabu_troca_tarefas.keys())
    for k in keys:
        if (lista_tabu_troca_tarefas[k] < i):
            lista_tabu_troca_tarefas.pop(k)
      
    keys = list(lista_tabu_move_tarefa.keys())      
    for k in keys:
        if (lista_tabu_move_tarefa[k] < i):
            lista_tabu_move_tarefa.pop(k)
            
            
    keys = list(lista_tabu_troca_trabalhadores.keys())      
    for k in keys:
        if (lista_tabu_troca_trabalhadores[k] < i):
            lista_tabu_troca_trabalhadores.pop(k)


# Executa 10 operações de trocas aleatórias de tarefas na solução
def diversifica_solucao(solucao):

    for i in range(0,random.randint(1,10)):
        t1 = random.randint(1,len(solucao['tarefas']))
        t2 = random.randint(1,len(solucao['tarefas']))
        aux = solucao['tarefas'][t1]
        solucao['tarefas'][t1] = solucao['tarefas'][t2]
        solucao['tarefas'][t2] = aux
        
    return solucao

# Insere o movimento/operação na respectiva lista tabu, e remove o primeiro elemento da lista se o tamanho máximo tiver sido atingido
def define_movimento_tabu(movimento, operador_vizinhanca, i):    

    if (operador_vizinhanca == 'troca_tarefas'):
        if (len(lista_tabu_troca_tarefas) >= tamanho_max_lista_tabu[operador_vizinhanca]):
            key = list(lista_tabu_troca_tarefas.keys())[0]
            lista_tabu_troca_tarefas.pop(key)            
        lista_tabu_troca_tarefas[movimento] = tempo_max_tabu_troca_tarefas + i
        
    elif (operador_vizinhanca == 'move_tarefa'):
        if (len(lista_tabu_move_tarefa) >= tamanho_max_lista_tabu[operador_vizinhanca]):
            key = list(lista_tabu_move_tarefa.keys())[0]
            lista_tabu_move_tarefa.pop(key)
        lista_tabu_move_tarefa[movimento] = tempo_max_tabu_move_tarefa + i
        
    elif (operador_vizinhanca == 'troca_trabalhadores'):
        if (len(lista_tabu_troca_trabalhadores) >= tamanho_max_lista_tabu[operador_vizinhanca]):
            key = list(lista_tabu_troca_trabalhadores.keys())[0]
            lista_tabu_troca_trabalhadores.pop(key)
        lista_tabu_troca_trabalhadores[movimento] = tempo_max_tabu_troca_trabalhadores + i
                   
                        
# Gera todos os movimentos/operações possíveis a partir de uma solução                    
def gera_combinacoes_vizinhanca(solucao, tarefas, trabalhadores):

    num_tarefas = len(tarefas)
    num_trabalhadores = len(trabalhadores)
    
    vizinhanca = {}
    
    index_vizinhanca = 0;
    
    for t1 in range(1, num_tarefas+1):
        for t2 in range(t1+1, num_tarefas+1):
            if (solucao['tarefas'][t1] != solucao['tarefas'][t2]):
                vizinhanca[index_vizinhanca] = {}
                vizinhanca[index_vizinhanca][(t1,t2)] = 'troca_tarefas';
                index_vizinhanca += 1
                
    for t in range(1, num_tarefas+1):
        for s in range(1, num_trabalhadores+1):
            if (solucao['tarefas'][t] != s):
                vizinhanca[index_vizinhanca] = {}
                vizinhanca[index_vizinhanca][(t,s)] = 'move_tarefa';
                index_vizinhanca += 1
                
    for w1 in range(1, num_trabalhadores+1):
        for w2 in range(1, num_trabalhadores+1):
            if (solucao['trabalhadores'][w1] != solucao['trabalhadores'][w2]):
                vizinhanca[index_vizinhanca] = {}
                vizinhanca[index_vizinhanca][(w1,w2)] = 'troca_trabalhadores';
                index_vizinhanca += 1
                
    return vizinhanca
 
# Executa o movimento/operação em uma dada solução gerando uma nova solução   
def gera_nova_solucao(solucao, movimento, operador_vizinhanca):

    nova_solucao = copia_solucao(solucao)
    
    if (operador_vizinhanca == 'troca_tarefas'):
        s  = nova_solucao['tarefas'][movimento[0]]
        nova_solucao['tarefas'][movimento[0]] = nova_solucao['tarefas'][movimento[1]]
        nova_solucao['tarefas'][movimento[1]] = s            
        
    elif (operador_vizinhanca == 'move_tarefa'):
        nova_solucao['tarefas'][movimento[0]] = movimento[1]
        
    elif (operador_vizinhanca == 'troca_trabalhadores'):
        w  = nova_solucao['trabalhadores'][movimento[0]]
        nova_solucao['trabalhadores'][movimento[0]] = nova_solucao['trabalhadores'][movimento[1]]
        nova_solucao['trabalhadores'][movimento[1]] = w
        
    return nova_solucao
                    
# Gera uma solução a partir da distribuição aleatória das estações entre as tarefas e trabalhadores            
def gera_solucao_inicial_aleatoria(tarefas, trabalhadores):

    solucao = {'trabalhadores':{}, 'tarefas':{}}
        
    estacoes = list(range(1, len(trabalhadores)+1))
     
    
    for w in range(1,len(trabalhadores)+1):
        n = estacoes.pop(random.randint(0,len(estacoes)-1))
        solucao['trabalhadores'][w] = n
        
    estacoes = list(range(1, len(trabalhadores)+1))
        
    for t in range(1,len(tarefas)+1):
        n = random.randint(0,len(estacoes)-1)
        solucao['tarefas'][t] = estacoes[n]
            
    return solucao
    
# Gera uma solução em que cada trabalhador é vinculado à estação de mesmo índice, e as tarefas são distribuídas igualitariamente entre as estações
def gera_solucao_inicial_trivial(tarefas, trabalhadores):

    solucao = {'trabalhadores':{}, 'tarefas':{}}    
    
    for w in range(1,len(trabalhadores)+1):
        solucao['trabalhadores'][w] = w
        
    for t in range(1,len(tarefas)+1):
        estacao_tarefa = math.floor(t/(len(tarefas)/len(trabalhadores)))+1
        if (estacao_tarefa > len(trabalhadores)):
            estacao_tarefa -= 1
        solucao['tarefas'][t] = estacao_tarefa
            
    return solucao
    
# Verifica se um trabalhador está ocupando uma estação que possui uma tarefa atribuída que o trabalhador não pode realizar
def verifica_restricoes_tarefas_trabalhadores(solucao, restricoes_tarefa_trabalhador):
    
    for (t,w) in restricoes_tarefa_trabalhador:
        if (solucao['tarefas'][t] == solucao['trabalhadores'][w]):
            #print('problema_restricao','(t',t,', w',w,')')
            return False
         
    return True 
    
# Verifica se uma tarefa i, que precede a tarefa j, não está atribuída em uma estação posterior à estação da tarefa j
def verifica_precedencia_tarefas(solucao, precedencia_tarefas):
    
    for (t1,t2) in precedencia_tarefas:
        if (solucao['tarefas'][t1] > solucao['tarefas'][t2]):
            #print('problema_procedencia','(',t1,',',t2,')')
            return False
            
    return True 
    
# Verifica se uma solução é factível, a partir da verificação das restrições entre tarefas e trabalhadores e da verificação da precedência entre tarefas
def verifica_factibilidade(solucao, restricoes_tarefa_trabalhador, precedencia_tarefas):
    return verifica_restricoes_tarefas_trabalhadores(solucao, restricoes_tarefa_trabalhador) and verifica_precedencia_tarefas(solucao, precedencia_tarefas)

# Calcula o número de infactibilidades de uma solução: número de violações de restrições entre tarefas e trabalhadores + número de violações de precedência entre tarefas
def numero_infactibilidades(solucao, restricoes_tarefa_trabalhador, precedencia_tarefas, imprimir=False):
    return numero_restricoes_tarefas_trabalhadores(solucao, restricoes_tarefa_trabalhador, imprimir) + numero_precedencia_tarefas(solucao, precedencia_tarefas, imprimir)
    
# Calcula o número de violações de precedência entre tarefas, e para cada violação soma-se a distância entre as estações das tarefas envolvidas na violação
def numero_precedencia_tarefas(solucao, precedencia_tarefas, imprimir=False):
    
    qtd = 0;
    for (t1,t2) in precedencia_tarefas:
        if (solucao['tarefas'][t1] > solucao['tarefas'][t2]):
            if (imprimir):
                print(f"precedencia_Tarefas: ({t1},{t2})")
            #qtd += 1
            qtd += solucao['tarefas'][t1] - solucao['tarefas'][t2]
            
    return qtd 
    
# Calcula o número de violações de restrições entre tarefas e trabalhadores
def numero_restricoes_tarefas_trabalhadores(solucao, restricoes_tarefa_trabalhador, imprimir=False):
    
    qtd = 0
    
    for (t,w) in restricoes_tarefa_trabalhador:
        if (solucao['tarefas'][t] == solucao['trabalhadores'][w]):
            if (imprimir):
                print(f"restricao_Trabalhador_Tarefa: ({w},{t})")
            qtd += 1
            
    return qtd 
            
         
# Calculo da funcao obetivo de uma solucao
def funcao_objetivo(solucao, tempo_tarefa_trabalhador):

    #if (not verifica_restricoes_tarefas_trabalhadores(solucao, restricoes_tarefa_trabalhador)):
    if (not verifica_factibilidade(solucao, restricoes_tarefa_trabalhador, precedencia_tarefas)):
        #return soma_maior_tempo_tarefas + numero_infactibilidades(solucao, restricoes_tarefa_trabalhador, precedencia_tarefas)        
        return soma_maior_tempo_tarefas + numero_precedencia_tarefas(solucao, precedencia_tarefas) + numero_restricoes_tarefas_trabalhadores(solucao, restricoes_tarefa_trabalhador)
    
    maior_carga = 0
    # o tamanho da lista de trabalhadores é sempre igual ao tamanho da lista de estacoes
    for s in range(1, len(solucao['trabalhadores'])+1):
        carga_estacao = 0;
        w = get_trabalhador_estacao(solucao['trabalhadores'], s)
        for t in get_tarefas_estacao(solucao['tarefas'], s):
            if ((t,w) not in restricoes_tarefa_trabalhador):
                carga_estacao = carga_estacao + tempo_tarefa_trabalhador[t][w]
            else:
                carga_estacao = carga_estacao + maior_tempo_tarefa[t]
        if (carga_estacao > maior_carga):
            maior_carga = carga_estacao
    return maior_carga
    
    
            
def get_trabalhador_estacao(estacao_trabalhadores, s):
    for w in estacao_trabalhadores:
        if (estacao_trabalhadores[w] == s):
            return w
            
def get_tarefas_estacao(estacao_tarefas, s):
    tarefas = []
    for t in estacao_tarefas:
        if (estacao_tarefas[t] == s):
            tarefas.append(t)
    return tarefas
    
def copia_solucao(solucao):
    solucao_copia = {'tarefas':{}, 'trabalhadores':{}}
    
    for item in solucao['tarefas']:
        solucao_copia['tarefas'][item] = solucao['tarefas'][item]
        
    for item in solucao['trabalhadores']:
        solucao_copia['trabalhadores'][item] = solucao['trabalhadores'][item]
        
    return solucao_copia
    
    
def imprime_solucao(solucao):
    solucao_impressao = ""
    for s in range(1, len(solucao['trabalhadores'])+1):
        w = get_trabalhador_estacao(solucao['trabalhadores'], s)
        tarefas = get_tarefas_estacao(solucao['tarefas'], s)
        solucao_impressao += f"Estacao {s}: Trabalhador {w} - Lista de tarefas ({tarefas})\n"            
    return solucao_impressao
        

# Executa o algorimo baseado na busca tabu na instância passada como parâmetro        
def busca_tabu(nome_instancia, imprimir_resultados=True):

    # dados que definem o modelo da instancia
    global tarefas
    global trabalhadores
    global estacoes
    global tempo_tarefa_trabalhador
    global precedencia_tarefas
    global restricoes_tarefa_trabalhador
    global maior_tempo_tarefa
    global soma_maior_tempo_tarefas
    
    tarefas = {}
    trabalhadores = {}
    estacoes = {}
    tempo_tarefa_trabalhador = {}
    precedencia_tarefas = []
    restricoes_tarefa_trabalhador = []
    maior_tempo_tarefa = {}
    soma_maior_tempo_tarefas = 0;
    
    with open('alwabp/'+nome_arquivo_instancia) as arquivo_instancia:
        # leitura do arquivo da instancia, com a seguinte estrutura:
        # - N: numero de tarefas (1 linha)
        # - tempo de execução da tarefa para cada trabalhador (N linhas)
        # - precedencia das tarefas (varias linhas até a linha "-1 -1", que indica o final do arquivo)
        
        print("Executando instância "+nome_arquivo_instancia)
        
        # leitura do numero de tarefas
        numero_tarefas = int(arquivo_instancia.readline().split("\n")[0])             
        
        # leitura do tempo gasto por cada trabalhador em cada tarefa
        for l in range(1, numero_tarefas+1):
            tarefas[l] = l
            maior_tempo_tarefa[l] = 0;
            tempo_tarefa_trabalhador[l] = {} 
            linha = arquivo_instancia.readline().split("\n")[0]
            tempos_trabalhadores = linha.split(" ")
            for t in range(0, len(tempos_trabalhadores)):
                if (tempos_trabalhadores[t] == 'Inf'):
                    restricoes_tarefa_trabalhador.append((int(l), int(t+1)))
                    tempo_tarefa_trabalhador[l][t+1] = 1000000
                else:
                    tempo_tarefa_trabalhador[l][t+1] = int(tempos_trabalhadores[t])
                    if (tempo_tarefa_trabalhador[l][t+1] > maior_tempo_tarefa[l]):
                        maior_tempo_tarefa[l] = tempo_tarefa_trabalhador[l][t+1]
                        
        for t in maior_tempo_tarefa:
            soma_maior_tempo_tarefas += maior_tempo_tarefa[t];
            
        for w in range(1, len(tempos_trabalhadores)+1):
            trabalhadores[w] = w
            estacoes[w] = w
                
        # leitura da lista de precedencia entre tarefas
        linha = arquivo_instancia.readline().split("\n")[0]
        while linha != "-1 -1":
            indices_tarefas = linha.split(" ")
            precedencia_tarefas.append( (int(indices_tarefas[0]), int(indices_tarefas[1])) )
            
            #leitura da proxima linha
            linha = arquivo_instancia.readline().split("\n")[0]
        
    
        ## Estrutua da solução:
        ## solucao = {
        ##    'tarefas' = {t:s}, para cada tarefa t \in T, é atribuída uma estação s in S
        ##    'trabalhadores' = {w:s}, para cada trabalhador w \in W, é atribuída uma estacao s in S
        ##}
        
        # Geração da solução inicial
        solucao_corrente = gera_solucao_inicial_aleatoria(tarefas, trabalhadores)
        solucao_corrente_factivel = copia_solucao(solucao_corrente)
        
        # Criação das listas tabu de cada movimento/operação      
        global lista_tabu_troca_tarefas 
        lista_tabu_troca_tarefas = {}               
        global lista_tabu_move_tarefa
        lista_tabu_move_tarefa = {}                
        global lista_tabu_troca_trabalhadores 
        lista_tabu_troca_trabalhadores = {} 
        
        # Definição do tamanho máximo da lista tabu
        global tamanho_max_lista_tabu
        tamanho_max_lista_tabu = {}
        tamanho_max_lista_tabu['troca_tarefas'] = math.floor((len(tarefas)*len(tarefas))/4)
        tamanho_max_lista_tabu['move_tarefa'] = math.floor((len(tarefas)*len(estacoes))/4)
        tamanho_max_lista_tabu['troca_trabalhadores'] = math.floor((len(trabalhadores)*len(trabalhadores))/4)
        
        global tempo_max_tabu_troca_tarefas
        global tempo_max_tabu_move_tarefa
        global tempo_max_tabu_troca_trabalhadores
        
        # Definição do número máximo de iterações
        num_max_iteracoes = 5000;               
        
        tempo_inicio = time.time()
        
        for i in range (0, num_max_iteracoes):
        
            # Remove das listas tabu os movimentos/operações já vencidos, que não são mais válidos a partir da iteração corrente
            limpa_listas_tabu(i)               
                            
            # Inicializa as variáveis usadas para definição da melhor solução da vizinhança
            melhor_valor_funcao = float('inf')
            melhor_solucao = False
            
            # Geração da vizinhança
            vizinhanca = gera_combinacoes_vizinhanca(solucao_corrente, tarefas, trabalhadores)
            
            # Definição do tempo máximo de validade de um movimento/operação na lista tabu de acordo com o tamanho da vizinhança
            tempo_max_tabu_troca_tarefas = math.floor(len(vizinhanca)/4)
            tempo_max_tabu_move_tarefa = math.floor(len(vizinhanca)/4)
            tempo_max_tabu_troca_trabalhadores = math.floor(len(vizinhanca)/2)
        
            # Cálculo da função objetivo da melhor solução factível encontrada até o momento
            fo_sol_corr_factivel = funcao_objetivo(solucao_corrente_factivel, tempo_tarefa_trabalhador) 
            
            #Variável que indica se ocorreu o mecanismo de aspiration, quando é um encontrada uma solução factível melhor que a solução factível que era considerada a melhor até o momento
            aspiration = False 
        
            # Lista dos indexadores dos movimentos/operações da vizinhança
            vt_index = list(range(0,len(vizinhanca)))                  
            
            # A vizinhança é percorrida até que não haja mais vizinhos ou até que ocorra o mecanismo de aspiration
            while ( (len(vt_index) > 0) and (not aspiration)):
                
                # Gera-se um vizinho a partir de um movimento/operação aleatório, e remove esse movimento/operação da vizinhança
                index = vt_index.pop(random.randint(0,len(vt_index)-1))
                for movimento in vizinhanca[index]:                                                                    
                    nova_solucao = gera_nova_solucao(solucao_corrente, movimento, vizinhanca[index][movimento])
                
                # Verifica se a solução vizinha é factível e calcula o valor da sua função objetivo 
                factivel = verifica_factibilidade(nova_solucao, restricoes_tarefa_trabalhador, precedencia_tarefas)
                funcao_objetivo_nova_funcao = funcao_objetivo(nova_solucao, tempo_tarefa_trabalhador)
                
                # Se a solução vizinha for factível e seu valor de função for menor que o valor de função da melhor solução factível até o momento
                if (factivel and (funcao_objetivo_nova_funcao < fo_sol_corr_factivel)): 
                    # A solução vizinha passa a ser a melhor solução factível até o momento
                    solucao_corrente = copia_solucao(nova_solucao)
                    solucao_corrente_factivel = copia_solucao(solucao_corrente)
                    
                    # Ocorreu, portanto, o mecanismo de aspiration
                    aspiration = True
                    
                    # Salva o intervalo de tempo ocorrido até encontrar essa solução
                    tempo_melhor_solucao = time.time() - tempo_inicio
                else:   
                    # Se o valor da função objetivo da solução vizinha é menor que o melhor valor de função encontrado na vizinhança até o momento, e o movimento/operação que gerou a solução vizinha NÃO for tabu                          
                    if ((funcao_objetivo_nova_funcao < melhor_valor_funcao) and not verifica_movimento_tabu(movimento, vizinhanca[index][movimento], 1)):
                        # Considera a solução como a melhor da vizinhança, e atualiza o melhor valor de função objetivo da vizinhança                           
                        melhor_solucao = copia_solucao(nova_solucao)
                        melhor_valor_funcao = funcao_objetivo_nova_funcao
                        
                        # Guarda as informações do movimento/operação que gerou a solução vizinha em questão
                        melhor_movimento = movimento
                        operador_vizinhanca_melhor_movimento = vizinhanca[index][movimento]

            # Depois de percorrer a vizinhança, se não houve o mecanismo de aspiration
            if (not aspiration and melhor_solucao != False):
            
                #Torna corrente a melhor solução encontrada na vizinhança
                solucao_corrente = copia_solucao(melhor_solucao)
        
                #Insere na lista tabu o movimento/operação que gerou a melhor solução 
                define_movimento_tabu(melhor_movimento, operador_vizinhanca_melhor_movimento, i)
                
        f = open("resultados/"+nome_instancia+'_tabu_search_random', "w")
        
        if (imprimir_resultados):
            print("Melhor solução encontrada: ")                                           
            print(imprime_solucao(solucao_corrente_factivel))
            print('Solução factível: ', verifica_factibilidade(solucao_corrente_factivel, restricoes_tarefa_trabalhador, precedencia_tarefas))
            print('Valor da função objetivo: ', funcao_objetivo(solucao_corrente_factivel, tempo_tarefa_trabalhador))
            print('Tempo total: ', time.time() - tempo_inicio)
            print('Tempo até encontrar a melhor solução: ', tempo_melhor_solucao)
        
        f.write("Melhor solução encontrada: \n")                                           
        f.write(imprime_solucao(solucao_corrente_factivel))
        f.write('\nSolução factível: ' + str(verifica_factibilidade(solucao_corrente_factivel, restricoes_tarefa_trabalhador, precedencia_tarefas)))
        f.write('\nValor da função objetivo: '+ str(funcao_objetivo(solucao_corrente_factivel, tempo_tarefa_trabalhador)))
        f.write('\nTempo total: ' + str((time.time() - tempo_inicio)))
        f.write('\nTempo até encontrar a melhor solução: ' + str(tempo_melhor_solucao))           
        

if __name__ == "__main__":

    random = SystemRandom ()
    
    execucao_unica = True if len(sys.argv) > 1 else False
    
    if (execucao_unica):
        nome_arquivo_instancia = sys.argv[1]
        busca_tabu(nome_arquivo_instancia)
    else:  
        # leitura do arquivo com a lista de instancias para teste
        with open("lista_instancias.txt") as arquivo_lista_instancias:
            
            for linha_instancia in arquivo_lista_instancias:
            
                # obtencao de cada instancia de teste
                linha_instancia = linha_instancia.split("\n")[0]
                familia_instancia = linha_instancia.split(" ")[0]
                numero_instancia = linha_instancia.split(" ")[1]
                nome_arquivo_instancia = numero_instancia+'_'+familia_instancia[:3]
                busca_tabu(nome_arquivo_instancia, False)
                
                print(f"Resultados disponíveis em: /resultados/{nome_arquivo_instancia}_tabu_search_random")
                

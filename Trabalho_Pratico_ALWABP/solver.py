'''
PROGRAMACAO MATEMATICA
LINEAR AND INTEGER PROGRAMMING

Trabalho Prático
2025/02

Júnior Assis Barreto Bernardes
'''

from gurobipy import Model, GRB, quicksum
import os.path
import sys

def solver(nome_instancia, imprimir_resultados=True):
    # dados que definem o modelo da instancia
    tarefas = {}
    trabalhadores = {}
    estacoes = {}
    tempo_tarefa_trabalhador = {}
    precedencia_tarefas = []
    restricoes_tarefa_trabalhador = []
    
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
            tempo_tarefa_trabalhador[l] = {} 
            linha = arquivo_instancia.readline().split("\n")[0]
            tempos_trabalhadores = linha.split(" ")
            for t in range(0, len(tempos_trabalhadores)):
                if (tempos_trabalhadores[t] == 'Inf'):
                    restricoes_tarefa_trabalhador.append((int(l), int(t+1)))
                    tempo_tarefa_trabalhador[l][t+1] = 1000000
                else:
                    tempo_tarefa_trabalhador[l][t+1] = int(tempos_trabalhadores[t])
                    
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
        
        
    # CRIAÇÃO DO MODELO
    modelo = Model("trabalho_ALWABP")
    
    # Limita o tempo de execução do modelo em 30 minutos            
    modelo.setParam("TimeLimit", 1800)
    
    # Indica o arquivo em que será salvo o log da execução do modelo
    modelo.setParam("LogFile",'resultados/'+nome_instancia+'_solver.log')
    
    if (not imprimir_resultados):
        # Não exibe os logs na tela        
        modelo.setParam("OutputFlag", 0)
        
    
    # DECLARAÇÃO DAS VARIÁVEIS
    
    # carga da estacao com maior carga
    C = modelo.addVar(vtype=GRB.INTEGER, name="C")

    # ts_ij: indica se a tarefa i esta atribuida a estacao j
    ts = modelo.addVars(range(1,len(tarefas)+1),range(1,len(estacoes)+1), vtype=GRB.BINARY, name="ts")
     
    # tw_ij: indica se a tarefa i esta atribuida ao trabalhador j
    tw = modelo.addVars(range(1,len(tarefas)+1),range(1,len(trabalhadores)+1), vtype=GRB.BINARY, name="tw")
    
    # sw_ij: indica se a estacao i esta ocupada pelo trabalhador j
    sw = modelo.addVars(range(1,len(estacoes)+1),range(1,len(trabalhadores)+1), vtype=GRB.BINARY, name="sw")
    
    # conjunto de variáveis para linearização do cálculo do tempo de ciclo
    y = modelo.addVars(range(1,len(estacoes)+1),range(1,len(trabalhadores)+1), range(1,len(tarefas)+1), vtype=GRB.BINARY, name="sw")   
    
    # FUNÇÃO OBJETIVO: Minimizacao da carga da estacao com maior carga
    modelo.setObjective(C, GRB.MINIMIZE)
    
    modelo.update()
    
    # DECLARAÇÃO DAS RESTRIÇÕES
    
    #uma tarefa somente pode ser realizada por um trabalhador
    modelo.addConstrs((tw.sum(t, '*') == 1 for t in tarefas), 'atribuicao_unica_tarefa_trabalhador')
                
    #uma tarefa somente pode ser atribuida a uma estacao
    modelo.addConstrs((ts.sum(t, '*') == 1 for t in tarefas), 'atribuicao_unica_tarefa_estacao')
    
    #um trabalhador somente pode estar associado a uma estação
    modelo.addConstrs((sw.sum('*', w) == 1 for w in trabalhadores), 'associacao_unica_trabalhador_estacao')
    
    #uma estação somente pode estar ocupada por um trabalhador
    modelo.addConstrs((sw.sum(s, '*') == 1 for s in estacoes), 'ocupacao_unica_estacao_trabalhador')

    # restrições quanto à precedência das tarefas
    for (t1, t2) in precedencia_tarefas:
        modelo.addConstrs(((1-ts[t1,s1]) >= ts[t2,s2] for s1 in estacoes for s2 in range(1, s1)), 'precedencia_tarefas')                
    
            
    # restrições quanto à impossibilidade de realizacao de uma tarefa por parte de um trabalhador
    cont = 0;
    for (t, w) in restricoes_tarefa_trabalhador:
        modelo.addConstr(tw[t,w] == 0, 'impossibilidade_realizacao_tarefa_trabalhador')
        modelo.addConstrs((sw[s,w] + ts[t,s] <= 1 for s in estacoes), 'impossibilidade_realizacao_tarefa_estacao') 
    
        
    for s in estacoes:
        for t in tarefas:
            for w in trabalhadores:
                modelo.addConstr((1-sw[s,w])+(1-ts[t,s]) >= (1-tw[t,w]), 'consistencia_associacao_tarefas_trabalhadores_estacao')
                modelo.addConstr((1-sw[s,w])+(1-ts[t,s])+(1-tw[t,w]) >= (1-y[s,w,t]), 'linearizacao_calculo_tempo_ciclo')
                modelo.addConstr(y[s,w,t] <= sw[s,w], 'linearizacao_calculo_tempo_ciclo')
                modelo.addConstr(y[s,w,t] <= ts[t,s], 'linearizacao_calculo_tempo_ciclo')
                modelo.addConstr(y[s,w,t] <= tw[t,w], 'linearizacao_calculo_tempo_ciclo')
                
                
                
    # toda estação deve possuir uma carga (soma dos tempos das tarefas atribuidas à estação) menor ou igual à carga da estacao mais carregada (C)
    for s in estacoes:  
        modelo.addConstr(quicksum([y[s,w,t]*tempo_tarefa_trabalhador[t][w] for w in trabalhadores for t in tarefas]) <= C, 'carga_menor_igual_que_carga_maxima')                                           
   
    modelo.update()
    
    # Otimiza
    modelo.optimize()
    
    f = open("resultados/"+nome_instancia+'_solver', "w")      
    
    for s in range(1, len(trabalhadores)+1):
        tarefas_estacao = []
        for w in range(1, len(trabalhadores)+1):
            if (sw[s,w].X == 1):
                trabalhador = w
        for t in range(1, len(tarefas)+1):
           if (ts[t,s].X == 1):
                tarefas_estacao.append(t)
            
        if (imprimir_resultados):
            print(f"Estacao {s}: Trabalhador {trabalhador} - Lista de tarefas {tarefas_estacao}")
        f.write(f"Estacao {s}: Trabalhador {trabalhador} - Lista de tarefas {tarefas_estacao}\n");
    
    if modelo.status == GRB.OPTIMAL:
        if (imprimir_resultados):
            print('Solução ótima: ',C.x)
        f.write('\nSolução ótima: '+str(C.x))
                            
    elif modelo.status == GRB.TIME_LIMIT:
        if (imprimir_resultados):
            print('Melhor solução encontrada no tempo limite: ',C.x)
        f.write('\nMelhor solução encontrada no tempo limite: '+str(C.x))
    else:
        if (imprimir_resultados):
            print("Nenhuma solução encontrada.")
        f.write("\nNenhuma solução encontrada.")

  
if __name__ == "__main__":

    execucao_unica = True if len(sys.argv) > 1 else False
    
    if (execucao_unica):
        nome_arquivo_instancia = sys.argv[1]
        solver(nome_arquivo_instancia)
    else:  
        # leitura do arquivo com a lista de instancias para teste
        with open("lista_instancias.txt") as arquivo_lista_instancias:
            
            for linha_instancia in arquivo_lista_instancias:
            
                # obtencao de cada instancia de teste
                linha_instancia = linha_instancia.split("\n")[0]
                familia_instancia = linha_instancia.split(" ")[0]
                numero_instancia = linha_instancia.split(" ")[1]
                nome_arquivo_instancia = numero_instancia+'_'+familia_instancia[:3]
                solver(nome_arquivo_instancia, False)
                
                print(f"Resultados disponíveis em: /resultados/{nome_arquivo_instancia}_solver")
            
            
            


from model.fermata import Fermata
from model.model import Model

#creo il modello di prova
modello_di_prova = Model()
#controllo che legga l'init e quindi che ci siano le fermate
print(f"Il numero delle fermate è di: {len(modello_di_prova._fermate)}")
#adesso so che ha importato fermate e grafo (init), adesso popolo il grafo
modello_di_prova.buildGraph()
#con questo accedo direttamente alla lista di tuple
print(modello_di_prova._grafo.nodes)
#con questo vedo quanti nodi ci sono e basta
print(f" il numero di nodi salvati è di: {modello_di_prova.num_nodi()}")
#ora controllo gli edge, archi
print(f" numero di archi:{ modello_di_prova.num_archi()}")

fermata_prova = Fermata(2,	"Abbesses" ,	2.33855,	48.8843)
print(f" adesso proviamo a vedere i nodi partendo da uno, partiamo da abbesses: "
      f"{modello_di_prova.getBFSNodesFromEdges(fermata_prova)} ")

#------------------------------------------
print("-"*80)
#parte del grafo pesato
modello_pesato = Model()
modello_pesato.buildGraphPesato()

print(f"il pesato ha archi:")
edges = modello_pesato.grafo.edges(data = True)


lista_archi = []
for arco in edges:
    lista_archi.append(arco)
print (lista_archi[1])

print(f"adesso visualizzo gli archi con peso 2 {modello_pesato.ConPeso(1
                                                                       )}")
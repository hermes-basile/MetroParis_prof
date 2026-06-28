from database.DAO import DAO
import networkx as nx
from datetime import datetime
from geopy.distance import geodesic

from model.fermata import Fermata


class Model:
    def __init__(self):
        self._fermate = DAO.getAllFermate() #[id_fermata, nome, cordX, cordY]
        #ogni model deve avere un grafo, quindi lo creo dentro l'init, in
        # modo da poterlo usare anche per fare altre cose
        # creo un grafo semplice, orientato, pesato o non pesato (dipende se c'è weight)
        # lo metto con "_" perchè non devo accedere da lì per le info#
        self._grafo = nx.DiGraph()
        # per semplificarmi la vita creo Dizionario[id] = oggetto
        self.idMapFermate = {}
        for fermata in self._fermate:
            self.idMapFermate[fermata.id_fermata] = fermata

    def buildGraphPesato(self):
        self._grafo.clear()

        #aggiungo i nodi
        lista_nodi = self._fermate
        self._grafo.add_nodes_from(lista_nodi)
        #aggiungo gli archi per il primo esercizio
        #self.addEdgesPesati2()
        #aggiungo gli archi per il secondo esercizio
        self.archiPesatiConTempo()

    def archiPesatiConTempo(self):
        archi_velocita = DAO.getArchiVMax()
        for arco in archi_velocita:
            stazP = arco[0]
            stazA = arco[1]
            vel = arco[2]
            u = self.idMapFermate[stazP]
            v = self.idMapFermate[stazA]
            tempo = self.tempoArco(u, v, vel)
            self.grafo.add_edge(u,v,weight= tempo)

    def calcolaPercorsoConTempoMinore(self,u ,v):
       return nx.single_source_dijkstra(self._grafo, u, v)

    def addEdgesPesati1(self):
        lista_connessioni = DAO.allConnession()
        for connessione in lista_connessioni:
            stazP = connessione.id_stazP
            stazA= connessione.id_stazA
            u = self.idMapFermate[stazP]
            v = self.idMapFermate[stazA]

            if self._grafo.has_edge(u,v):
                self._grafo[u][v]["weight"] += 1
            else:
                self._grafo.add_edge(u, v, weight = 1)

    def buildGraph(self):
        #pulisco il grafo prima di usarlo
        self._grafo.clear()
        #popolo il grafo con funzione + lista nodi
        #quindi creo un grafo solo con nodi, senza archi.
        self._grafo.add_nodes_from(self._fermate)
        #adesso aggiungiamo gli archi con una funzione addEdge
        #metodo1
        tic = datetime.now()
        self.addAllEdges3()
        tac = datetime.now()
        print(f"il tempo del primo è: {tac - tic}")

    def addEdges1(self):
        #puliamo eventuali rimasugli
        self._grafo.clear_edges()


        for u in self._fermate:
            for v in self._fermate:
                if DAO.hasConnect(u,v):
                    self._grafo.add_edge(u,v)

    def addEdgesPesati2 (self):
        lista_connessioni_peso = DAO.connessionAndPeso()
        lista_pesata = []
        for connessione in lista_connessioni_peso:
            stazP = connessione[0]
            stazA = connessione[1]
            u = self.idMapFermate[stazP]
            v = self.idMapFermate[stazA]
            peso = connessione[2]

            self.grafo.add_edge(u, v, weight = peso)


    def ConPeso(self, peso:int):
        edges = self.grafo.edges(data = True)
        lista_pesati = []
        for arco in edges:
            if self.grafo.get_edge_data(arco[0],arco[1])["weight"] == peso:
                lista_pesati.append(arco)
        return lista_pesati


    def addEdgesVicini2(self):
        #pulizia grafo
        self._grafo.clear_edges()

        for u in self._fermate:
            for connesso in DAO.getVicini(u):
                v = self.idMapFermate[connesso.id_stazA]
                self._grafo.add_edge(u,v)

    def addAllEdges3(self):
        self._grafo.clear_edges()

        for connessione in DAO.allConnession():
            u = self.idMapFermate[connessione.id_stazP]
            v = self.idMapFermate[connessione.id_stazA]
            self._grafo.add_edge(u,v)

    def getBFSNodesFromEdges(self, source):
        archi = nx.bfs_edges(self._grafo, source)
        lista_nodi = []
        for u,v in archi:
            fermata_completa = v
            fermata_nome = fermata_completa.nome
            lista_nodi.append(fermata_nome)
        return lista_nodi

    def getBFSNodesFromTree(self, source):
        albero = nx.bfs_tree(self._grafo, source)
        nodi = list(albero.nodes())
        archi = list(albero.edges())
        return nodi


    def getBFSNodesFromTree(self, source):
        pass


    def num_nodi(self):
        return len(self._grafo.nodes)

    def num_archi(self):
        return len(self._grafo.edges)

    @property
    def fermate(self):
        return self._fermate

    @property
    def grafo(self):
        return self._grafo

    @staticmethod
    def tempoArco(u:Fermata , v:Fermata, vel:int):

        distanza = geodesic((u.coordX, u.coordY),(v.coordX, v.coordY)).km
        tempo = distanza/vel * 60 #minuti
        return tempo
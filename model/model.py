import geopy.distance

from database.DAO import DAO
from datetime import datetime
import networkx as nx


def getPesoTempoPercorrenza(u, v, vel):
    dist = geopy.distance.distance((u.coordX, u.coordY),
                                   (v.coordX, v.coordY)).km
    time = dist / vel * 60 # minuti
    return time

class Model:
    def __init__(self):
        #oggetto fermata ftto nel DAO
        self._fermate = DAO.getAllFermate()
        #visto che so che lo userò, e non lo creo e basta
        # con "buildgraph ma
        # creo un'istanza,
        #poi siccome deve essere visibile solo nel modello metto "_"
        self._grafo = nx.DiGraph() #questa è una tipologia di grafo

        self._idMapFermate = {}
        for f in self._fermate:
            self._idMapFermate[f.id_fermata] = f

    def getShorterstPath(self, u, v):
        return nx.single_source_dijkstra(self._grafo, u, v)


    def buildGraphPesato(self):
        self._grafo.clear()
        self._grafo.add_nodes_from(self._fermate)
        # self.addEdgesPesati()
        self.addEdgesPesatiTempi()

    def addEdgesPesatiTempi(self):
        """Questo metodo crea degli archi, in cui il peso è pari al tempo di percorrenza di quell'arco,
        ottenuto come rapporto fra la distanza fra due stazioni e la velocità di percorrenza"""
        self._grafo.clear_edges()
        allEdgesVel = DAO.getAllEdgesVel()
        for e in allEdgesVel:
            u = self._idMapFermate[e[0]]
            v = self._idMapFermate[e[1]]
            peso = getPesoTempoPercorrenza(u, v, e[2])
            self._grafo.add_edge(u,v,weight = peso)


    def addEdgesPesati(self):
        # riutilizzare il principio di funzionamento del metodo addEdges3,
        # ma contando quante volte provo ad aggiungere l'arco
        #METODO PYTHON
        self._grafo.clear_edges()
        alledges=DAO.getAllEdges()
        for conn in alledges:
            u = self._idMapFermate[conn.id_stazP]
            v = self._idMapFermate[conn.id_stazA]

            if self._grafo.has_edge(u,v):
                self._grafo[u][v]["weight"] += 1
            else:
                self._grafo.add_edge(u, v, weight = 1)

    def addEdgesPesatiV2(self):
        # Delega il calcolo del peso alla query sql, per semplificarci la vita in python
        #METODO DAO
        self._grafo.clear_edges()
        allEdgesWPeso = DAO.getAllEdgesPesati()
        # (id_stazP, id_stazA, peso)

        for e in allEdgesWPeso:
            u = self._idMapFermate[e[0]]
            v = self._idMapFermate[e[1]]
            peso = e[2]

            self._grafo.add_edge(u, v, weight = peso)

    def getArchiPesoMaggiore(self):
        edges = self._grafo.edges(data = True) #data salva tutto, anche il peso, se non lo metto non salva il peso


        edgesMaggiori = []
        for e in edges:
            if self._grafo.get_edge_data(e[0], e[1])["weight"] > 1:
                #self._grafo[e[0]][e[1]]["weight"]
                edgesMaggiori.append(e)
        return edgesMaggiori


    def getBFSNodesFromEdges(self, source):
        archi = nx.bfs_edges(self._grafo, source)
        nodiBFS = []
        for u, v in archi:
            nodiBFS.append(v)
        return nodiBFS
    #esplorazione per livelli (ampiezza)
    def getBFSNodesFromTree(self, source):
        tree = nx.bfs_tree(self._grafo, source)
        archi = list(tree.edges())
        nodi = list(tree.nodes())
        return nodi


    def getDFSNodesFromEdges(self, source):
        archi = nx.dfs_edges(self._grafo, source)  #qui facciamo la funzione e passiamo tutto il grafo, e il nodo source
        #creiamo quindi delle liste di tuple
        nodiDFS = [] #lista dove metto i nodi (non source)
        for u, v in archi:
            nodiDFS.append(v)
        return nodiDFS

    #esplorazione a ramo (albero visita)
    def getDFSNodesFromTree(self, source):
        tree = nx.dfs_tree(self._grafo, source)
        archi = list(tree.edges())
        nodi = list(tree.nodes())
        return nodi

    def buildGraph(self):
        #prima di tutto devo svuotarlo per non accumulare info, si fa sempre.
        self._grafo.clear()
        #popolo il grafo con grafo.add... e passo la lista (fermate)
        self._grafo.add_nodes_from(self._fermate)
        #possiamo vedere se funziona con testmodel

        # tic = datetime.now()
        # self.addedges()
        # toc = datetime.now()
        # print("Tempo impiegato da modo 1:", toc-tic)
        #
        # tic = datetime.now()
        # self.addedges2()
        # toc = datetime.now()
        # print("Tempo impiegato da modo 2:", toc-tic)

        tic = datetime.now()
        self.addedges3()
        toc = datetime.now()
        print("Tempo impiegato da modo 3:", toc-tic)

    #aggiungiamo gli archi con una funzione:
    # nel nostro caso esiste solo se una è collegata all'altra e viceversa
    def addedges(self):
        #puliamo gli archi, come sempre
        self._grafo.clear_edges()

        for u in self._fermate:
            for v in self._fermate:
                if DAO.hasconn(u,v): # se è true, aggiungiamo l'arco al grafo
                    self._grafo.add_edge(u,v)
    #la strategia di prima fa perdere troppo tempo, proviamo un altro approccio
    #senza cicli for doppi
    def addedges2(self):
        self._grafo.clear_edges()
        for u in self._fermate:
            for conn in DAO.getvicini(u): #il vicino è un nodo appena vicino ad un altro
                v = self._idMapFermate[conn.id_stazA]
                self._grafo.add_edge(u,v)

    def addedges3(self):
        self._grafo.clear_edges()
        alledges=DAO.getAllEdges()
        for conn in alledges:
            u = self._idMapFermate[conn.id_stazP]
            v = self._idMapFermate[conn.id_stazA]
            self._grafo.add_edge(u, v)


    def get_numnodi(self):
        return len(self._grafo.nodes()) #ritorna la lista dei nodi
    def get_numarchi(self):
        return len(self._grafo.edges())
    @property
    def fermate(self):
        return self._fermate
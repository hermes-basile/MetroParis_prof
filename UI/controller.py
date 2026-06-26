import flet as ft


class Controller:
    def __init__(self, view, model):
        # the view, with the graphical elements of the UI
        self._view = view
        # the model, which implements the logic of the program and holds the data
        self._model = model
        self._fermataPartenza = None

    def handleCreaGrafo(self,e):
        #chiamo la funzione del model che crea il grafo completo
        self._model.buildGraph()
        #pulisco la LW
        self._view.lst_result.controls.clear()
        #scrivo le info
        self._view.lst_result.controls.append(
            ft.Text("Grafo correttamente creato", color = "green")
        )
        self._view.lst_result.controls.append(
            ft.Text(f"Il grafo creato ha {self._model.num_nodi()} nodi e {self._model.num_archi()} archi.")
        )
        #aggiorno la visibilità della pagina
        self._view.update_page()


    def handleCercaRaggiungibili(self,e):
        self._view.lst_result.controls.clear()

        if self._fermataPartenza is None:
            self._view.lst_result.controls.append(
               ft.Text(f"Attenzione, non avete selezionato nulla dal menù a tendina delle partenze", color = "red")
           )
            self._view.update_page()
            return
        else:
            archi_raggiungibili = self._model.getBFSNodesFromEdges(self._fermataPartenza)
            self._view.lst_result.controls.append(
                ft.Text(f"I nodi collegati sono (in ampiezza) i seguenti: ", color = "green"))
            for arco in archi_raggiungibili:
                self._view.lst_result.controls.append(ft.Text(arco))

        self._view.update_page()

    def loadFermate(self, dd: ft.Dropdown()):
        fermate = self._model.fermate

        if dd.label == "Stazione di Partenza":
            for f in fermate:
                dd.options.append(ft.dropdown.Option(text=f.nome,
                                                     data=f,
                                                     on_click=self.read_DD_Partenza))
        elif dd.label == "Stazione di Arrivo":
            for f in fermate:
                dd.options.append(ft.dropdown.Option(text=f.nome,
                                                     data=f,
                                                     on_click=self.read_DD_Arrivo))

    def read_DD_Partenza(self,e):
        print("read_DD_Partenza called ")
        if e.control.data is None:
            self._fermataPartenza = None
        else:
            self._fermataPartenza = e.control.data

    def read_DD_Arrivo(self,e):
        print("read_DD_Arrivo called ")
        if e.control.data is None:
            self._fermataArrivo = None
        else:
            self._fermataArrivo = e.control.data

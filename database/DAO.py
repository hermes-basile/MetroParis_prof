from database.DB_connect import DBConnect
from model.connessione import Connessione
from model.fermata import Fermata


class DAO():

    @staticmethod
    def getAllFermate():
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM fermata"
        cursor.execute(query)

        for row in cursor:
            result.append(Fermata(**row))


        cursor.close()
        conn.close()
        return result
#--------------------------------------------------------------------------------------------

    @staticmethod
    def hasConnect(u:Fermata, v:Fermata):
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)

        query = """select *
                    from connessione c 
                    where id_stazP = %s and id_stazA = %s"""

        cursor.execute(query,(u.id_fermata, v.id_fermata))

        for row in cursor:
            result.append(Connessione(**row))

        cursor.close()
        conn.close()
        return result

    #----------------------------------------------------------------------------------

    @staticmethod
    def getVicini(u: Fermata):
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)

        query = """SELECT *
                    FROM connessione c
                    where id_stazP = %s"""

        cursor.execute(query, (u.id_fermata,))

        for row in cursor:
            result.append(Connessione(**row))

        cursor.close()
        conn.close()
        return result
    #---------------------------------------------------------------------------

    @staticmethod
    def allConnession():
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)

        query = """
                        select * 
                        from connessione c 
        """

        cursor.execute(query,)

        for row in cursor:
            result.append(Connessione(**row))

        cursor.close()
        conn.close()
        return result
#-----------------------------------------------------------------

    @staticmethod
    def connessionAndPeso():
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)

        query = """
                       select id_stazP , id_stazA , count(*) as peso
                        from connessione c 
                        group by id_stazP ,id_stazA 
                        order by peso desc 
        """

        cursor.execute(query,)

        for row in cursor:
            result.append((row["id_stazP"], row["id_stazA"], row["peso"]))

        cursor.close()
        conn.close()
        return result

    @staticmethod
    def getArchiVMax():
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)

        query = """
                           select c.id_stazP ,c.id_stazA, max(l.velocita) as v 
                            from connessione c ,linea l 
                            where c.id_linea = l.id_linea 
                            group by c.id_stazP ,c.id_stazA 
                            order by v desc 

 
            """

        cursor.execute(query )

        for row in cursor:
            result.append((row["id_stazP"], row["id_stazA"], row["v"]))

        cursor.close()
        conn.close()
        return result
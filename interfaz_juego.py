import sys
from PySide6.QtWidgets import QApplication, QWidget, QPushButton, QGridLayout, QHBoxLayout, QMessageBox
from PySide6.QtCore import Qt, QSize
from motor_ia import MotorIA
from PySide6.QtGui import QIcon

# -- Ventana de juego ------------------------------------------------------------------------------

class VentanaCoronacion(QWidget):
    def __init__(self, color, callback):
        super().__init__()
        
        self.setWindowTitle("Coronación")
        self.setFixedSize(340, 100)
        self.setStyleSheet("background-color: #1a1a2e;")

        layout = QHBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)

        piezas = ["reina", "torre", "alfil", "caballo"]

        for pieza in piezas:
            boton = QPushButton()
            boton.setFixedSize(60, 60)
            boton.setStyleSheet("background-color: #2d3748; border: 1px solid #4a5568; border-radius: 6px;")
            
            ruta = f"piezas/{pieza} {color}.png"
            
            boton.setIcon(QIcon(ruta))
            boton.setIconSize(QSize(50, 50))
            
            # conectar el click de cada boton a la funcion callback con el nombre de la pieza correspondiente
            boton.clicked.connect(lambda _, p=pieza: callback(p)) # el callback lo que hace es llamar a la funcion coronar y la p es el nombre de la pieza que se va a coronar
            boton.clicked.connect(self.close)
            
            layout.addWidget(boton)

        self.setLayout(layout)

# -- Clase principal del juego ----------------------------------------------------------------------

class Juego(QWidget):
    def __init__(self, dificultad, color):
        super().__init__()

        self.dificultad = dificultad
        self.color = color

        self.enroque_rey_blanco = True
        self.enroque_rey_negro = True
        self.enroque_torre_blanca_corta = True
        self.enroque_torre_blanca_larga = True
        self.enroque_torre_negra_corta = True
        self.enroque_torre_negra_larga = True
        
        self.passant = None
        
        self.setWindowTitle("Ajedrez")
        self.setFixedSize(600, 600)

        self.grid = QGridLayout()
        self.setLayout(self.grid)
        self.grid.setSpacing(0)
        self.grid.setContentsMargins(0, 0, 0, 0)

        self.botones = []
        
        tablero = [
            ["torre negro", "caballo negro", "alfil negro", "reina negro", "rey negro", "alfil negro", "caballo negro", "torre negro"],
            ["peon negro",  "peon negro",    "peon negro",  "peon negro",  "peon negro", "peon negro", "peon negro",   "peon negro"],
            ["", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", ""],
            ["", "", "", "", "", "", "", ""],
            ["peon blanco", "peon blanco",   "peon blanco", "peon blanco", "peon blanco", "peon blanco", "peon blanco", "peon blanco"],
            ["torre blanco","caballo blanco","alfil blanco","reina blanco","rey blanco","alfil blanco","caballo blanco","torre blanco"],
        ]
        
        if color == "negras":
            tablero = [fila[::-1] for fila in tablero[::-1]] # para invertir el tablero si el jugador elige negras
        
        self.tablero_logico = tablero
        
        self.seleccionada = None
        self.turno = "blancas"

        self.crear_tablero()
        self.dibujar_piezas()
        
        self.ia = MotorIA(dificultad) # se crea una instancia del motor de IA con la dificultad seleccionada por el jugador

# ---------------------------------------------------------------------------------------------------------------------------------------

    def crear_tablero(self):
        for fila in range(8):
            fila_botones = []
            
            for columna in range(8):
                boton = QPushButton()
                boton.setFixedSize(75, 75)
                boton.setFocusPolicy(Qt.NoFocus)

                # se sabe que las casillas blancas son las pares y las negras las impares 
                if (fila + columna) % 2 == 0: 
                    boton.setStyleSheet("""
                        QPushButton {
                        background-color: #f0d9b5;
                        border: none;
                        padding: 0px;
                        }
                    """)
                    
                else:
                    boton.setStyleSheet("""
                        QPushButton {
                        background-color: #b58863;
                        border: none;
                        padding: 0px;
                    }
                """)
                    
                boton.clicked.connect(lambda _, f = fila, c = columna: self.click_casilla(f, c))  # conectar el click de cada botón a la funcion con su fila y columna correspondientes
                self.grid.addWidget(boton, fila, columna)
                fila_botones.append(boton)

            self.botones.append(fila_botones)
            
# ------------------------------------------------------------------------------------------------------------------------------------------            
            
    def dibujar_piezas(self):
        for fila in range(8):
            for columna in range(8):
                pieza = self.tablero_logico[fila][columna]
                self.botones[fila][columna].setIcon(QIcon())

                if pieza != "":
                    ruta = f"piezas/{pieza}.png"
                    icono = QIcon(ruta)
                    self.botones[fila][columna].setIcon(icono)
                    self.botones[fila][columna].setIconSize(QSize(60, 60))
    
# ------------------------------------------------------------------------------------------------------------------------------------------    
    
    def click_casilla(self, fila, columna):
        pieza = self.tablero_logico[fila][columna]

        # si ya hay una pieza seleccionada, intentar moverla
        if self.seleccionada is not None:
            fila_origen, columna_origen = self.seleccionada
            movimientos = self.movimientos_legales(fila_origen, columna_origen)
            movimientos = self.filtrar_movimientos(fila_origen, columna_origen, movimientos)


            # si el movimiento es valido, mover la pieza
            if (fila, columna) in movimientos:
                self.turno = "negras" if self.turno == "blancas" else "blancas"
                self.mover_pieza(fila_origen, columna_origen, fila, columna)
                self.seleccionada = None
                self.limpiar_marcas()
                self.mover_ia() 
                return

            # si el movimiento no es valido, deseleccionar la pieza
            self.limpiar_marcas()
            self.seleccionada = None

        #verificar si la pieza pertenece al jugador actual
        turno_actual = "blanco" if self.turno == "blancas" else "negro"
        if pieza != "" and turno_actual in pieza:
            self.seleccionada = (fila, columna)
            movimientos = self.movimientos_legales(fila, columna)
            movimientos = self.filtrar_movimientos(fila, columna, movimientos)
            self.mostrar_marcas(movimientos)

# ------------------------------------------------------------------------------------------------------------------------------------------
    def tablero_FEN(self):
        piezas = {
            "rey blanco": "K", "reina blanco": "Q", "torre blanco": "R",
            "alfil blanco": "B", "caballo blanco": "N", "peon blanco": "P",
            "rey negro": "k", "reina negro": "q", "torre negro": "r",
            "alfil negro": "b", "caballo negro": "n", "peon negro": "p"
        }

        filas = []
        for fila in range(8):
            fila_FEN = ""
            vacias = 0
            
            for columna in range(8):
                pieza = self.tablero_logico[fila][columna]
                
                if pieza == "":
                    vacias += 1
                    
                else:
                    if vacias > 0:
                        fila_FEN += str(vacias) 
                        vacias = 0
                        
                    fila_FEN += piezas.get(pieza, "?") # este get lo que hace es obtener el valor del diccionario piezas correspondiente a la clave pieza, y si no existe esa clave devuelve "?"
                    
            if vacias > 0:
                fila_FEN += str(vacias)
                
            filas.append(fila_FEN)

        turno = "w" if self.turno == "blancas" else "b"

        enroque = ""
        if self.enroque_rey_blanco:
            if self.enroque_torre_blanca_corta: 
                enroque += "K"
                
            if self.enroque_torre_blanca_larga: 
                enroque += "Q"
                
        if self.enroque_rey_negro:
            if self.enroque_torre_negra_corta: 
                enroque += "k"
                
            if self.enroque_torre_negra_larga: 
                enroque += "q"
                
        if enroque == "": enroque = "-"
    
        return "/".join(filas) + f" {turno} {enroque} - 0 1" #devolvemos el tablero en formato FEN, el - - es para indicar que no hay posibilidad de enroque ni de captura al paso, y el 0 1 es para indicar que no ha habido movimientos y que es el primer turno
# ------------------------------------------------------------------------------------------------------------------------------------------------
    def mover_pieza(self, f_origen, c_origen, f_destino, c_destino):
        pieza = self.tablero_logico[f_origen][c_origen]
    
        self.tablero_logico[f_destino][c_destino] = pieza
        self.tablero_logico[f_origen][c_origen] = ""

        # enroque corto
        if "rey" in pieza and c_destino == 6:
            self.tablero_logico[f_destino][5] = self.tablero_logico[f_destino][7]
            self.tablero_logico[f_destino][7] = ""

        # enroque largo
        if "rey" in pieza and c_destino == 2:
            self.tablero_logico[f_destino][3] = self.tablero_logico[f_destino][0]
            self.tablero_logico[f_destino][0] = ""

        # captura en passant
        if "peon" in pieza and c_destino != c_origen and self.passant is not None:
            if (f_origen, c_destino) == self.passant:
                self.tablero_logico[f_origen][c_destino] = ""

        # actualizar en passant
        if "peon" in pieza and abs(f_destino - f_origen) == 2: # el abs es una funcion que devuelve el valor absoluto, es decir, siempre positivo, para detectar si el peon avanzo dos casillas sin importar la direccion
            self.passant = (f_destino, c_destino)
        else:
            self.passant = None
        
        self.dibujar_piezas()
    
        # coronación
        if "peon blanco" in pieza and f_destino == (0 if self.color == "blancas" else 7):
            if self.turno == "blancas":  # es turno de blancas, o sea la IA acaba de mover
                self.coronar(f_destino, c_destino, "reina", "blanco")
            else:
                self.ventana_coronacion = VentanaCoronacion("blanco", lambda p: self.coronar(f_destino, c_destino, p, "blanco"))
                self.ventana_coronacion.show()

        elif "peon negro" in pieza and f_destino == (7 if self.color == "blancas" else 0):
            if self.turno == "negras":  # es turno de negras, o sea la IA acaba de mover
                self.coronar(f_destino, c_destino, "reina", "negro")
            else:
                self.ventana_coronacion = VentanaCoronacion("negro", lambda p: self.coronar(f_destino, c_destino, p, "negro"))
                self.ventana_coronacion.show()

        if "rey blanco" in pieza:
            self.enroque_rey_blanco = False
            
        elif "rey negro" in pieza:
            self.enroque_rey_negro = False
            
        elif "torre blanco" in pieza:
            if c_origen == 7: 
                self.enroque_torre_blanca_corta = False
                
            elif c_origen == 0: 
                self.enroque_torre_blanca_larga = False
                
        elif "torre negro" in pieza:
            if c_origen == 7: 
                self.enroque_torre_negra_corta = False
                
            elif c_origen == 0: 
                self.enroque_torre_negra_larga = False
        
        self.marcar_jaque() 
        self.verificar_fin_juego()
# ------------------------------------------------------------------------------------------------------------------------------------------
    def mover_ia(self):
        FEN = self.tablero_FEN()
        movimiento = self.ia.obtener_movimiento(FEN)

        #la funcion ord lo que hace es convetir el caracter en codigo ascii
        #la funcion uci lo que hace es convertir el movimineto a texto 
        columna_origen = ord(movimiento.uci()[0]) - ord('a') # para convertir la letra de la columna en un numero
        fila_origen = 8 - int(movimiento.uci()[1]) # para convertir el numero de la fila en un indice de lista (0-7)
        columna_destino = ord(movimiento.uci()[2]) - ord('a') # para convertir la letra de la columna en un numero
        fila_destino = 8 - int(movimiento.uci()[3]) # para convertir el numero de la fila en un indice de lista (0-7)

        self.mover_pieza(fila_origen, columna_origen, fila_destino, columna_destino)
        self.turno = "negras" if self.turno == "blancas" else "blancas"
        self.limpiar_marcas()
        self.verificar_fin_juego()
        
        # marcar el movimiento de la IA con un fondo amarillo
        for f, c in [(fila_origen, columna_origen), (fila_destino, columna_destino)]:
            if (f + c) % 2 == 0:
                fondo = "#cdd16e"
                
            else:
                fondo = "#aaa23a"
                
            self.botones[f][c].setStyleSheet(f"""
                QPushButton {{
                    background-color: {fondo};
                    border: none;
                    padding: 0px;
                }}
            """)
            
        self.dibujar_piezas()

# ------------------------------------------------------------------------------------------------------------------------------------------------------
    def mostrar_marcas(self, movimientos):
        for (fila, columna) in movimientos:
            destino = self.tablero_logico[fila][columna]
            
            if destino == "":
                self.botones[fila][columna].setText("●")
                self.botones[fila][columna].setStyleSheet(f"""
                    QPushButton {{
                        background-color: {'#f0d9b5' if (fila + columna) % 2 == 0 else '#b58863'};
                        border: none;
                        padding: 0px;
                        color: #00c800;
                        font-size: 32px;
                        font-weight: bold;
                        qproperty-alignment: AlignCenter;
                    }}
                """)
                
            else:
            # si la pieza es enemiga la casilla se pone roja
                if (fila + columna) % 2 == 0:
                    fondo = "#e8a090"
                    
                else:
                    fondo = "#c46a50"
                    
                self.botones[fila][columna].setStyleSheet(f"""
                    QPushButton {{
                        background-color: {fondo};
                        border: none;
                        padding: 0px;
                    }}
                """)

# ------------------------------------------------------------------------------------------------------------------------------------------

    def limpiar_marcas(self):
        for fila in range(8):
            for columna in range(8):
                self.botones[fila][columna].setText("")
                
                if (fila + columna) % 2 == 0:
                    color = "#f0d9b5"
                    
                else:
                    color = "#b58863"
                    
                self.botones[fila][columna].setStyleSheet(f"""
                    QPushButton {{
                        background-color: {color};
                        border: none;
                        padding: 0px;
                    }}
                """)
                
        # redibujar piezas porque el cambio de estilo borra los iconos
        self.dibujar_piezas()
        self.marcar_jaque() 
        
# ------------------------------------------------------------------------------------------------------------------------------------------
        
    def coronar(self, fila, col, pieza_elegida, color_pieza):
        self.tablero_logico[fila][col] = f"{pieza_elegida} {color_pieza}"
        self.dibujar_piezas()
    
#--------------------------------------------------------------------------------------------------------------------------------------------
    def rey_en_jaque(self, tablero, turno):
        turno_actual = "blanco" if turno == "blancas" else "negro"
        enemigo = "negro" if turno_actual == "blanco" else "blanco"

        rey_posicion = None
        
        for fila in range(8):
            for columna in range(8):
                if tablero[fila][columna] == f"rey {turno_actual}":
                    rey_posicion = (fila, columna)

        if rey_posicion is None:
            return False

        # revisar si alguna pieza enemiga amenaza al rey
        for fila in range(8):
            for columna in range(8):
                pieza = tablero[fila][columna]
                if enemigo in pieza:
                    amenazas = self.movimientos_sin_filtrar(fila, columna, tablero, turno)
                    if rey_posicion in amenazas:
                        return True
        return False
    
# ------------------------------------------------------------------------------------------------------------------------------------------

    def movimientos_sin_filtrar(self, fila, columna, tablero, turno):
        pieza = tablero[fila][columna]
        movimientos = []
        
        turno_actual = "blanco" if turno == "blancas" else "negro"
        enemigo = "negro" if turno_actual == "blanco" else "blanco"
        
    #------ peon ---------------------------------------------------------------------------------------------------------
        if "peon" in pieza:
            if "blanco" in pieza:
                direccion = -1 if self.color == "blancas" else 1
                
            else:
                direccion = 1 if self.color == "blancas" else -1
                
            for diagonal in [-1, 1]:
                nueva_columna = columna + diagonal
                
                if 0 <= nueva_columna <= 7 and 0 <= fila + direccion <= 7:
                    movimientos.append((fila + direccion, nueva_columna))
                    
    # ------torre------------------------------------------------------------------------------------------------------------------------------------
        if "torre" in pieza or "reina" in pieza:
            for dgFila, dgColumna in [(-1,0),(1,0),(0,-1),(0,1)]:
                f, c = fila + dgFila, columna + dgColumna
                
                while 0 <= f <= 7 and 0 <= c <= 7:
                    destino = tablero[f][c]
                    
                    if destino == "":
                        movimientos.append((f, c))
                        
                    else:
                        movimientos.append((f, c))
                        break
                    
                    f += dgFila
                    c += dgColumna
                    
    #-----alfil--------------------------------------------------------------------------------------------------------------------------------------
        if "alfil" in pieza or "reina" in pieza:
            for dgFila, dgColumna in [(-1,-1),(-1,1),(1,-1),(1,1)]:
                f, c = fila + dgFila, columna + dgColumna
                
                while 0 <= f <= 7 and 0 <= c <= 7:
                    destino = tablero[f][c]
                    
                    if destino == "":
                        movimientos.append((f, c))
                        
                    else:
                        movimientos.append((f, c))
                        break
                    
                    f += dgFila
                    c += dgColumna
                    
    #-----caballo--------------------------------------------------------------------------------------------------------------------------------------
        if "caballo" in pieza:
            for dgFila, dgColumna in [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]:
                f, c = fila + dgFila, columna + dgColumna
                
                if 0 <= f <= 7 and 0 <= c <= 7:
                    movimientos.append((f, c))
                    
    #-----rey--------------------------------------------------------------------------------------------------------------------------------------
        if "rey" in pieza:
            for dgFila, dgColumna in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]:
                f, c = fila + dgFila, columna + dgColumna
                
                if 0 <= f <= 7 and 0 <= c <= 7:
                    movimientos.append((f, c))

        return movimientos

#--------------------------------------------------------------------------------------------------------------------------------------------
    
    def filtrar_movimientos(self, fila, columna, movimientos):
        movimientos_validos = []
        
        for (f, c) in movimientos:
            # simular el movimiento en una copia del tablero
            tablero_copia = [fila_[:] for fila_ in self.tablero_logico] # se hace una copia del tablero logico para no modificar el original al simular el movimiento
            tablero_copia[f][c] = tablero_copia[fila][columna]
            tablero_copia[fila][columna] = ""

            if not self.rey_en_jaque(tablero_copia, self.turno):
                movimientos_validos.append((f, c))
                
        return movimientos_validos

#--------------------------------------------------------------------------------------------------------------------------------------------
    def verificar_fin_juego(self):
        turno_corto = "blanco" if self.turno == "blancas" else "negro"
        
        # buscar si el jugador actual tiene algún movimiento legal
        for f in range(8):
            for c in range(8):
                if turno_corto in self.tablero_logico[f][c]:
                    movimientos = self.movimientos_legales(f, c)
                    movimientos = self.filtrar_movimientos(f, c, movimientos)
                    
                    if len(movimientos) > 0:
                        return  # tiene movimientos, el juego sigue
    
        # no tiene movimientos
        if self.rey_en_jaque(self.tablero_logico, self.turno):
            ganador = "Negras" if self.turno == "blancas" else "Blancas"
            QMessageBox.information(self, "Jaque mate", f"Jaque mate. Ganaron las {ganador}")
            
        else:
            QMessageBox.information(self, "Ahogado", "Ahogado. Es un empate")
            
#--------------------------------------------------------------------------
    def marcar_jaque(self):
        turno_corto = "blanco" if self.turno == "blancas" else "negro"
        
        if self.rey_en_jaque(self.tablero_logico, self.turno):
            for f in range(8):
                for c in range(8):
                    if self.tablero_logico[f][c] == f"rey {turno_corto}":
                        self.botones[f][c].setStyleSheet("""
                            QPushButton {
                                background-color: #e53e3e;
                                border: none;
                                padding: 0px;
                            }
                        """)

# ------------------------------------------------------------------------------------------------------------------------------------------

    def movimientos_legales(self, fila, columna):
        pieza = self.tablero_logico[fila][columna]
        movimientos = []
        
    #------ peon ---------------------------------------------------------------------------------------------------------
        if "peon" in pieza:
            if "blanco" in pieza:
                direccion = -1 if self.color == "blancas" else 1
                fila_inicio = 6 if self.color == "blancas" else 1
                
            else:
                direccion = 1 if self.color == "blancas" else -1
                fila_inicio = 1 if self.color == "blancas" else 6

            siguiente = fila + direccion
            
            if not (0 <= siguiente <= 7):
                return movimientos
            
            # avanzar una casilla
            if self.tablero_logico[fila + direccion][columna] == "":
                movimientos.append((fila + direccion, columna))

                # avanzar dos casillas desde posición inicial
                if fila == fila_inicio and self.tablero_logico[fila + direccion * 2][columna] == "":
                    movimientos.append((fila + direccion * 2, columna))

            # comer en diagonal
            for diagonal in [-1, 1]:
                nueva_columna = columna + diagonal
                if 0 <= nueva_columna <= 7:
                    destino = self.tablero_logico[fila + direccion][nueva_columna]
                    turno_actual = "blanco" if self.turno == "blancas" else "negro"
                    
                    if destino != "" and turno_actual not in destino:
                        movimientos.append((fila + direccion, nueva_columna))
                        
            # en passant
            if self.passant is not None:
                Pfila, Pcolumna = self.passant
                
                if Pfila == fila and abs(Pcolumna - columna) == 1:
                    movimientos.append((fila + direccion, Pcolumna))
            
    # ------- torre ---------------------------------------------------------------------------------------------------------
        if "torre" in pieza:
            turno_actual = "blanco" if self.turno == "blancas" else "negro"
            direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1)]

            for dgFila, dgColumna in direcciones:
                f, c = fila + dgFila, columna + dgColumna
                
                while 0 <= f <= 7 and 0 <= c <= 7:
                    destino = self.tablero_logico[f][c]
                    
                    if destino == "":
                        movimientos.append((f, c))
                        
                    elif turno_actual not in destino:
                        movimientos.append((f, c))
                        break
                    
                    else:
                        break
                    
                    f += dgFila
                    c += dgColumna
                
    # ------- caballo ---------------------------------------------------------------------------------------------------------
        if "caballo" in pieza:
            turno_actual = "blanco" if self.turno == "blancas" else "negro"
            saltos = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]

            for dgFila, dgColumna in saltos:
                f, c = fila + dgFila, columna + dgColumna
                
                if 0 <= f <= 7 and 0 <= c <= 7:
                    destino = self.tablero_logico[f][c]
                    
                    if destino == "" or turno_actual not in destino:
                        movimientos.append((f, c))
                        
    # ------- alfil ---------------------------------------------------------------------------------------------------------
        if "alfil" in pieza:
            turno_actual = "blanco" if self.turno == "blancas" else "negro"
            direcciones = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

            for dgFila, dgColumna in direcciones:
                f, c = fila + dgFila, columna + dgColumna
                
                while 0 <= f <= 7 and 0 <= c <= 7:
                    destino = self.tablero_logico[f][c]
                    
                    if destino == "":
                        movimientos.append((f, c))
                        
                    elif turno_actual not in destino:
                        movimientos.append((f, c))
                        break
                    
                    else:
                        break
                    
                    f += dgFila
                    c += dgColumna
    # ------- reina ---------------------------------------------------------------------------------------------------------
        if "reina" in pieza:
            turno_actual = "blanco" if self.turno == "blancas" else "negro"
            direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
            
            for dgFila, dgColumna in direcciones:
                f, c = fila + dgFila, columna + dgColumna
                
                while 0 <= f <= 7 and 0 <= c <= 7:
                    destino = self.tablero_logico[f][c]
                    
                    if destino == "":
                        movimientos.append((f, c))
                        
                    elif turno_actual not in destino:
                        movimientos.append((f, c))
                        break
                    
                    else:
                        break
                    
                    f += dgFila
                    c += dgColumna
    # ------- rey ---------------------------------------------------------------------------------------------------------
        if "rey" in pieza:
            turno_actual = "blanco" if self.turno == "blancas" else "negro"
            direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
            
            for dgFila, dgColumna in direcciones:
                f, c = fila + dgFila, columna + dgColumna
                
                if 0 <= f <= 7 and 0 <= c <= 7:
                    destino = self.tablero_logico[f][c]
                    
                    if destino == "" or turno_actual not in destino:
                        movimientos.append((f, c))
                    
                    
            # enroque
            if "blanco" in pieza and self.enroque_rey_blanco:
                
                # corto
                if self.enroque_torre_blanca_corta:
                    if self.tablero_logico[fila][5] == "" and self.tablero_logico[fila][6] == "":
                        if not self.rey_en_jaque(self.tablero_logico, self.turno):
                            tablero_paso = [f[:] for f in self.tablero_logico]
                            tablero_paso[fila][5] = tablero_paso[fila][4]
                            tablero_paso[fila][4] = ""
                            
                            if not self.rey_en_jaque(tablero_paso, self.turno):
                                movimientos.append((fila, 6))

                # largo
                if self.enroque_torre_blanca_larga:
                    if self.tablero_logico[fila][3] == "" and self.tablero_logico[fila][2] == "" and self.tablero_logico[fila][1] == "":
                        if not self.rey_en_jaque(self.tablero_logico, self.turno):
                            tablero_paso = [f[:] for f in self.tablero_logico]
                            tablero_paso[fila][3] = tablero_paso[fila][4]
                            tablero_paso[fila][4] = ""
                            
                            if not self.rey_en_jaque(tablero_paso, self.turno):
                                movimientos.append((fila, 2))

            if "negro" in pieza and self.enroque_rey_negro:
                # corto
                if self.enroque_torre_negra_corta:
                    if self.tablero_logico[fila][5] == "" and self.tablero_logico[fila][6] == "":
                        if not self.rey_en_jaque(self.tablero_logico, self.turno):
                            tablero_paso = [f[:] for f in self.tablero_logico]
                            tablero_paso[fila][5] = tablero_paso[fila][4]
                            tablero_paso[fila][4] = ""
                            
                            if not self.rey_en_jaque(tablero_paso, self.turno):
                                movimientos.append((fila, 6))

                # largo
                if self.enroque_torre_negra_larga:
                    if self.tablero_logico[fila][3] == "" and self.tablero_logico[fila][2] == "" and self.tablero_logico[fila][1] == "":
                        if not self.rey_en_jaque(self.tablero_logico, self.turno):
                            tablero_paso = [f[:] for f in self.tablero_logico]
                            tablero_paso[fila][3] = tablero_paso[fila][4]
                            tablero_paso[fila][4] = ""
                            
                            if not self.rey_en_jaque(tablero_paso, self.turno):
                                movimientos.append((fila, 2))
        return movimientos
    # ------------------------------------------------------------------------------------------------------------------------------------------
    def cerrar_ia(self,event):
        self.ia.cerrar()
        event.accept()
    
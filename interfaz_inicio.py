import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QButtonGroup, QMessageBox  )

from PySide6.QtCore import Qt
from interfaz_juego import Juego
app = QApplication(sys.argv)

# -- Ventana de selección ------------------------------
W_Seleccion = QWidget()
W_Seleccion.setWindowTitle("Seleccion de nivel y color")
W_Seleccion.setFixedSize(400, 220)
W_Seleccion.setStyleSheet("background-color: #1a1a2e;")

# -- Labels --------------------------------------------
L_dificultad = QLabel("Dificultad")
L_dificultad.setAlignment(Qt.AlignCenter)
L_dificultad.setStyleSheet("color: #a0aec0; font-size: 15px; letter-spacing: 2px;")

L_color = QLabel("Color")
L_color.setAlignment(Qt.AlignCenter)
L_color.setStyleSheet("color: #a0aec0; font-size: 15px; letter-spacing: 2px;")

estilo_label = "color: #e2e8f0; font-size: 13px;"
L_Principiante = QLabel("Principiante (800):   ")
L_Principiante.setStyleSheet(estilo_label)
L_Casual = QLabel("Casual (1200):         ")
L_Casual.setStyleSheet(estilo_label)
L_Intermedio = QLabel("Intermedio (1600):  ")
L_Intermedio.setStyleSheet(estilo_label)
L_dificil = QLabel("Dificil (2000):           ")
L_dificil.setStyleSheet(estilo_label)

# -- Botones -------------------------------------------
estilo_check = """
    QPushButton {
        background-color: #2d3748;
        border: 1px solid #4a5568;
        border-radius: 4px;
    }
    QPushButton:checked {
        background-color: #4299e1;
        border: 1px solid #4299e1;
    }
"""
B_principiante = QPushButton()
B_principiante.setCheckable(True)
B_principiante.setFixedSize(20, 20)
B_principiante.setStyleSheet(estilo_check)

B_casual = QPushButton()
B_casual.setCheckable(True)
B_casual.setFixedSize(20, 20)
B_casual.setStyleSheet(estilo_check)

B_intermedio = QPushButton()
B_intermedio.setCheckable(True)
B_intermedio.setFixedSize(20, 20)
B_intermedio.setStyleSheet(estilo_check)

B_dificil = QPushButton()
B_dificil.setCheckable(True)
B_dificil.setFixedSize(20, 20)
B_dificil.setStyleSheet(estilo_check)

estilo_boton_color = """
    QPushButton {
        background-color: #2d3748;
        color: #e2e8f0;
        border: 1px solid #4a5568;
        border-radius: 6px;
        padding: 5px 16px;
        font-size: 13px;
    }
    QPushButton:checked {
        background-color: #4299e1;
        border: 1px solid #4299e1;
        color: white;
        font-weight: bold;
    }

"""

B_Blanco = QPushButton("Blancas")
B_Blanco.setCheckable(True)
B_Blanco.setStyleSheet(estilo_boton_color)

B_Negro = QPushButton("Negras")
B_Negro.setCheckable(True)
B_Negro.setStyleSheet(estilo_boton_color)

B_jugar = QPushButton("JUGAR")
B_jugar.setFixedSize(380, 30)
B_jugar.setStyleSheet("""
    QPushButton {
        background-color: #4299e1;
        color: white;
        border: 1px solid #4299e1;
        border-radius: 6px;
        font-size: 14px;
        font-weight: bold;
        letter-spacing: 1px;
    }
    QPushButton:hover {
        background-color: #3182ce;
        border: 1px solid #3182ce;
    }
    QPushButton:pressed {
        background-color: #2c5aa0;
        border: 1px solid #2c5aa0;
    }
""")

# -- GRUPOS DE BOTONES ----------------------------------

grupo_dificultad = QButtonGroup()
grupo_dificultad.setExclusive(True)

grupo_dificultad.addButton(B_principiante)
grupo_dificultad.addButton(B_casual)
grupo_dificultad.addButton(B_intermedio)
grupo_dificultad.addButton(B_dificil)

grupo_color = QButtonGroup()
grupo_color.setExclusive(True)

grupo_color.addButton(B_Blanco)
grupo_color.addButton(B_Negro)

dificultad = None
color = None

# -- FUNCIONES -------------------------------------------

def seleccionar_dificultad(texto):
    global dificultad
    dificultad = texto

def seleccionar_color(texto):
    global color
    color = texto

def jugar():
    if dificultad is None or color is None:
        QMessageBox.warning(W_Seleccion, "Advertencia", "Por favor, selecciona una dificultad y un color.")
        return
    
    global ventana_juego
    ventana_juego = Juego(dificultad, color)
    ventana_juego.show()
    W_Seleccion.close()

# -- CONEXIONES ----------------------------------------

B_principiante.clicked.connect(lambda: seleccionar_dificultad("principiante"))
B_casual.clicked.connect(lambda: seleccionar_dificultad("casual"))
B_intermedio.clicked.connect(lambda: seleccionar_dificultad("intermedio"))
B_dificil.clicked.connect(lambda: seleccionar_dificultad("dificil"))

B_Blanco.clicked.connect(lambda: seleccionar_color("blancas"))
B_Negro.clicked.connect(lambda: seleccionar_color("negras"))

B_jugar.clicked.connect(jugar)

# -- Layouts -------------------------------------------
l1 = QHBoxLayout()
l2 = QVBoxLayout()
l3 = QVBoxLayout()
l4 = QHBoxLayout()
l5 = QHBoxLayout()
l6 = QHBoxLayout()
l7 = QHBoxLayout()
l8 = QHBoxLayout()
lAux = QVBoxLayout()

l1.setContentsMargins(20, 14, 20, 14)
l1.setSpacing(20)
l2.setSpacing(10)
l3.setSpacing(10)

l2.setAlignment(Qt.AlignTop)
l3.setAlignment(Qt.AlignTop)

l4.addWidget(L_Principiante)
l4.addWidget(B_principiante)
l4.addStretch()

l5.addWidget(L_Casual)
l5.addWidget(B_casual)
l5.addStretch()

l6.addWidget(L_Intermedio)
l6.addWidget(B_intermedio)
l6.addStretch()

l7.addWidget(L_dificil)
l7.addWidget(B_dificil)
l7.addStretch()

l2.addWidget(L_dificultad)
l2.addSpacing(6)
l2.addLayout(l4)
l2.addLayout(l5)
l2.addLayout(l6)
l2.addLayout(l7)

l8.addWidget(B_Blanco)
l8.addWidget(B_Negro)

l3.addWidget(L_color)
l3.addSpacing(6)
l3.addLayout(l8)

l1.addLayout(l2)
l1.addLayout(l3)

lAux.addLayout(l1)
lAux.addWidget(B_jugar)

W_Seleccion.setLayout(lAux)
W_Seleccion.show()
app.exec()
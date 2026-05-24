import chess # importamos la biblioteca chess para manejar el tablero y las piezas
import chess.engine # importamos la biblioteca chess.engine para conectar con el motor de ajedrez

class MotorIA:
    def __init__(self, dificultad):
        
        self.motor = chess.engine.SimpleEngine.popen_uci(r"C:\Users\ASUS\Desktop\todo\Aplicaciones\Programacion\Stockfish\stockfish.exe") # aca conectamos el self.motor con el motor
        
        niveles = {
            "principiante": 1,
            "casual": 5,
            "intermedio": 10,
            "dificil": 15
        }
        
        nivel = niveles.get(dificultad, 5)
        self.motor.configure({"Skill Level": nivel}) # aca configuramos el nivel de dificultad del motor
    
    def obtener_movimiento(self, fen):
        tablero = chess.Board(fen) # creamos un objeto tablero a partir de la cadena FEN
        resultado = self.motor.play(tablero, chess.engine.Limit(time=0.5)) # obtenemos el movimiento recomendado por el motor para la posición actual del tablero, con un tiempo de búsqueda de 0.5 segundos
        return resultado.move # devolvemos el movimiento recomendado por el motor
    
    def cerrar(self):
        self.motor.quit() # cerramos el motor cuando ya no lo necesitemos